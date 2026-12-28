# GitHub for Linda
# Copyright (C) 2025-2026 Mahadeesh and contributors
# This file is covered by the GNU General Public License, version 2.
# See the file LICENSE for more details.

"""Platform-specific secure storage for the GitHub personal access token."""

import base64
import ctypes
import logging
import os
import sys
import threading


_CRYPTPROTECT_UI_FORBIDDEN = 0x1


class _DataBlob(ctypes.Structure):
	_fields_ = [("cbData", ctypes.c_uint32), ("pbData", ctypes.POINTER(ctypes.c_char))]


_dlls = {}


def _windll(name):
	"""Load a Windows DLL once. Declared argument types keep this safe on 64 bit Windows."""
	if name not in _dlls:
		_dlls[name] = ctypes.WinDLL(name, use_last_error=True)
	return _dlls[name]


def _dpapi(data, protect):
	crypt32 = _windll("crypt32")
	kernel32 = _windll("kernel32")
	kernel32.LocalFree.argtypes = [ctypes.c_void_p]
	kernel32.LocalFree.restype = ctypes.c_void_p
	blob_pointer = ctypes.POINTER(_DataBlob)
	if protect:
		function = crypt32.CryptProtectData
		function.argtypes = [
			blob_pointer, ctypes.c_wchar_p, blob_pointer, ctypes.c_void_p, ctypes.c_void_p,
			ctypes.c_uint32, blob_pointer,
		]
	else:
		function = crypt32.CryptUnprotectData
		function.argtypes = [
			blob_pointer, ctypes.c_void_p, blob_pointer, ctypes.c_void_p, ctypes.c_void_p,
			ctypes.c_uint32, blob_pointer,
		]
	function.restype = ctypes.c_int
	buffer = ctypes.create_string_buffer(data, len(data))
	source = _DataBlob(len(data), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_char)))
	target = _DataBlob()
	if not function(
		ctypes.byref(source), None, None, None, None, _CRYPTPROTECT_UI_FORBIDDEN, ctypes.byref(target)
	):
		raise OSError(ctypes.get_last_error(), "Windows data protection call failed")
	try:
		return ctypes.string_at(target.pbData, target.cbData)
	finally:
		kernel32.LocalFree(ctypes.cast(target.pbData, ctypes.c_void_p))


def dpapi_protect(data):
	return _dpapi(data, True)


def dpapi_unprotect(data):
	return _dpapi(data, False)


class TokenStore:
	"""Load, save and delete a token using the native platform credential store."""

	def __init__(
		self,
		directory,
		protect=dpapi_protect,
		unprotect=dpapi_unprotect,
		logger=None,
		platform=None,
		linux_backend_factory=None,
	):
		self.directory = directory
		self.path = os.path.join(directory, "gh_token.dat")
		self.legacy_path = os.path.join(directory, "gh_token.txt")
		self._protect = protect
		self._unprotect = unprotect
		self._linux = (platform or sys.platform).startswith("linux")
		self._linux_backend = None
		self._linux_backend_factory = linux_backend_factory
		self._logger = logger or logging.getLogger("githubForLinda.credentials")
		self._cache = None
		self._lock = threading.RLock()
		self._warned = False

	def _get_linux_backend(self):
		if self._linux_backend is None:
			if self._linux_backend_factory:
				self._linux_backend = self._linux_backend_factory()
			else:
				from .linux_secret import LinuxSecretStore
				self._linux_backend = LinuxSecretStore()
		return self._linux_backend

	def load(self):
		"""Return the saved token, or an empty string."""
		with self._lock:
			if self._cache is not None:
				return self._cache
			try:
				if self._linux:
					backend = self._get_linux_backend()
					token = backend.load()
					if os.path.exists(self.legacy_path):
						with open(self.legacy_path, "r", encoding="utf-8") as file:
							legacy_token = file.read().strip()
						if legacy_token and not token:
							if not backend.save(legacy_token):
								return ""
							self._remove(self.legacy_path)
							token = legacy_token
						elif legacy_token and legacy_token == token:
							self._remove(self.legacy_path)
				else:
					token = ""
					if os.path.exists(self.path):
						with open(self.path, "r", encoding="ascii") as file:
							raw = base64.b64decode(file.read().strip())
						token = self._unprotect(raw).decode("utf-8").strip()
					elif os.path.exists(self.legacy_path):
						with open(self.legacy_path, "r", encoding="utf-8") as file:
							token = file.read().strip()
						if token and self.save(token):
							self._remove(self.legacy_path)
			except Exception:
				if not self._warned:
					self._warned = True
					self._logger.error("GitHub for Linda: could not read the stored token", exc_info=True)
				return ""
			self._cache = token
			return token

	def save(self, token):
		token = str(token or "").strip()
		if not token:
			return False
		with self._lock:
			try:
				if self._linux:
					if not self._get_linux_backend().save(token):
						return False
					# Remove the old plaintext token only after Secret Service confirms storage.
					self._remove(self.legacy_path)
				else:
					os.makedirs(self.directory, exist_ok=True)
					encrypted = self._protect(token.encode("utf-8"))
					temporary = self.path + ".tmp"
					with open(temporary, "w", encoding="ascii") as file:
						file.write(base64.b64encode(encrypted).decode("ascii"))
					os.replace(temporary, self.path)
				self._cache = token
				self._warned = False
				return True
			except Exception:
				self._logger.error("GitHub for Linda: could not save the token", exc_info=True)
				return False

	def delete(self):
		with self._lock:
			if self._linux:
				try:
					# Do not delete gh_token.dat: it may contain a Windows DPAPI
					# credential which Linux cannot decrypt or safely migrate.
					# A missing Secret Service item is already a successful deletion.
					self._get_linux_backend().delete()
					removed = self._remove(self.legacy_path)
					self._cache = "" if removed else None
					return removed
				except Exception:
					self._logger.error(
						"GitHub for Linda: could not delete the token from Secret Service",
						exc_info=True,
					)
					self._cache = None
					return False
			removed_main = self._remove(self.path)
			removed_legacy = self._remove(self.legacy_path)
			ok = removed_main and removed_legacy
			self._cache = "" if ok else None
			return ok

	def _remove(self, path):
		try:
			if os.path.exists(path):
				os.remove(path)
			return True
		except OSError:
			self._logger.error("GitHub for Linda: could not remove %s", path, exc_info=True)
			return False
