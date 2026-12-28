# GitHub for Linda
# Copyright (C) 2025-2026 Mahadeesh and contributors
# This file is covered by the GNU General Public License, version 2.
# See the file LICENSE for more details.

"""Linux credential storage backed by the desktop Secret Service."""

import threading


_SCHEMA_NAME = "org.r1bqe.githubForLinda.Token"
_ATTRIBUTES = {"application": "githubForLinda", "purpose": "github-personal-access-token"}
_LABEL = "GitHub for Linda personal access token"


class SecretServiceUnavailable(RuntimeError):
	"""Raised when the desktop Secret Service cannot be used safely."""


class LinuxSecretStore:
	"""Store one GitHub token in libsecret (GNOME Keyring, KWallet, etc.).

	The synchronous public interface matches the add-on's existing TokenStore.
	On the GUI thread, libsecret's asynchronous API is driven by a nested GLib
	main loop so desktop unlock prompts remain interactive. Worker threads use
	the synchronous libsecret API.
	"""

	def __init__(self):
		try:
			import gi
			gi.require_version("Secret", "1")
			from gi.repository import GLib, Secret
		except Exception as error:
			raise SecretServiceUnavailable(
				"libsecret introspection is unavailable. Install the system "
				"libsecret GI bindings (gir1.2-secret-1) and ensure a Secret "
				"Service provider is running."
			) from error

		self._GLib = GLib
		self._Secret = Secret
		self._schema = Secret.Schema.new(
			_SCHEMA_NAME,
			Secret.SchemaFlags.NONE,
			{"application": Secret.SchemaAttributeType.STRING,
			 "purpose": Secret.SchemaAttributeType.STRING},
		)

	def _invoke(self, start_async, finish, sync, *sync_args):
		if threading.current_thread() is not threading.main_thread():
			return sync(*sync_args, None)

		loop = self._GLib.MainLoop.new(None, False)
		result = {}

		def completed(_source, async_result, _user_data=None):
			try:
				result["value"] = finish(async_result)
			except Exception as error:
				result["error"] = error
			finally:
				loop.quit()

		start_async(completed)
		loop.run()
		if "error" in result:
			raise result["error"]
		return result.get("value")

	def load(self):
		secret = self._Secret

		def start(callback):
			secret.password_lookup(self._schema, _ATTRIBUTES, None, callback)

		return self._invoke(
			start,
			secret.password_lookup_finish,
			secret.password_lookup_sync,
			self._schema,
			_ATTRIBUTES,
		) or ""

	def save(self, token):
		secret = self._Secret

		def start(callback):
			secret.password_store(
				self._schema,
				_ATTRIBUTES,
				secret.COLLECTION_DEFAULT,
				_LABEL,
				token,
				None,
				callback,
			)

		return bool(self._invoke(
			start,
			secret.password_store_finish,
			secret.password_store_sync,
			self._schema,
			_ATTRIBUTES,
			secret.COLLECTION_DEFAULT,
			_LABEL,
			token,
		))

	def delete(self):
		secret = self._Secret

		def start(callback):
			secret.password_clear(self._schema, _ATTRIBUTES, None, callback)

		return bool(self._invoke(
			start,
			secret.password_clear_finish,
			secret.password_clear_sync,
			self._schema,
			_ATTRIBUTES,
		))
