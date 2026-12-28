import base64
import importlib.util
import logging
from pathlib import Path
import tempfile
import unittest


MODULE_PATH = Path(__file__).resolve().parents[1] / "globalPlugins" / "githubForLinda" / "credentials.py"
SPEC = importlib.util.spec_from_file_location("github_for_linda_credentials_test", MODULE_PATH)
CREDENTIALS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CREDENTIALS)


class FakeBackend:
	def __init__(self, value=None, save_ok=True):
		self.value = value
		self.save_ok = save_ok
		self.deleted = False

	def load(self):
		return self.value or ""

	def save(self, token):
		if self.save_ok:
			self.value = token
			return True
		return False

	def delete(self):
		self.deleted = True
		self.value = None
		return True


class TokenStoreTests(unittest.TestCase):
	def setUp(self):
		self.temp = tempfile.TemporaryDirectory()
		self.addCleanup(self.temp.cleanup)
		self.backend = FakeBackend()
		self.store = CREDENTIALS.TokenStore(
			self.temp.name,
			logger=logging.getLogger("test.credentials"),
			platform="linux",
			linux_backend_factory=lambda: self.backend,
		)

	def test_linux_save_uses_backend_without_creating_plaintext_or_dpapi_files(self):
		self.assertTrue(self.store.save("ghp_private_token"))
		self.assertEqual(self.backend.value, "ghp_private_token")
		self.assertFalse(Path(self.store.path).exists())
		self.assertFalse(Path(self.store.legacy_path).exists())

	def test_legacy_plaintext_is_removed_only_after_secure_migration(self):
		Path(self.store.legacy_path).write_text("ghp_legacy_token", encoding="utf-8")
		self.assertEqual(self.store.load(), "ghp_legacy_token")
		self.assertEqual(self.backend.value, "ghp_legacy_token")
		self.assertFalse(Path(self.store.legacy_path).exists())

	def test_failed_legacy_migration_keeps_file_and_does_not_cache_failure(self):
		Path(self.store.legacy_path).write_text("ghp_legacy_token", encoding="utf-8")
		self.backend.save_ok = False
		self.assertEqual(self.store.load(), "")
		self.assertTrue(Path(self.store.legacy_path).exists())
		self.backend.save_ok = True
		self.assertEqual(self.store.load(), "ghp_legacy_token")
		self.assertFalse(Path(self.store.legacy_path).exists())

	def test_linux_delete_preserves_unreadable_windows_dpapi_file(self):
		Path(self.store.path).write_bytes(b"old-windows-dpapi-data")
		Path(self.store.legacy_path).write_text("old-plaintext", encoding="utf-8")
		self.assertTrue(self.store.delete())
		self.assertTrue(self.backend.deleted)
		self.assertTrue(Path(self.store.path).exists())
		self.assertFalse(Path(self.store.legacy_path).exists())

	def test_windows_dpapi_path_keeps_encrypted_file_behavior(self):
		protect = lambda data: b"encrypted:" + data
		unprotect = lambda data: data.removeprefix(b"encrypted:")
		store = CREDENTIALS.TokenStore(
			self.temp.name,
			protect=protect,
			unprotect=unprotect,
			logger=logging.getLogger("test.credentials"),
			platform="win32",
		)
		self.assertTrue(store.save("ghp_windows_token"))
		raw = base64.b64decode(Path(store.path).read_text(encoding="ascii"))
		self.assertEqual(raw, b"encrypted:ghp_windows_token")
		reloaded = CREDENTIALS.TokenStore(
			self.temp.name,
			protect=protect,
			unprotect=unprotect,
			logger=logging.getLogger("test.credentials"),
			platform="win32",
		)
		self.assertEqual(reloaded.load(), "ghp_windows_token")


if __name__ == "__main__":
	unittest.main()
