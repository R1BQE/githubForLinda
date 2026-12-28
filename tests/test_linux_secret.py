import importlib.util
from pathlib import Path
import sys
import types
from unittest.mock import patch
import unittest


class FakeLoop:
    def __init__(self):
        self.quit_called = False

    @classmethod
    def new(cls, _context, _running):
        return cls()

    def run(self):
        if not self.quit_called:
            raise AssertionError("Fake async callback did not complete")

    def quit(self):
        self.quit_called = True


class FakeSecret:
    COLLECTION_DEFAULT = "default"
    SchemaFlags = types.SimpleNamespace(NONE=0)
    SchemaAttributeType = types.SimpleNamespace(STRING="string")

    class Schema:
        @staticmethod
        def new(name, flags, attributes):
            return (name, flags, attributes)

    def __init__(self):
        self.value = None

    def password_lookup(self, schema, attributes, cancellable, callback):
        callback(None, self.value, None)

    def password_lookup_finish(self, result):
        return result

    def password_lookup_sync(self, schema, attributes, cancellable):
        return self.value

    def password_store(self, schema, attributes, collection, label, password, cancellable, callback):
        self.value = password
        callback(None, True, None)

    def password_store_finish(self, result):
        return result

    def password_store_sync(self, schema, attributes, collection, label, password, cancellable):
        self.value = password
        return True

    def password_clear(self, schema, attributes, cancellable, callback):
        self.value = None
        callback(None, True)

    def password_clear_finish(self, result):
        return result

    def password_clear_sync(self, schema, attributes, cancellable):
        self.value = None
        return True


class LinuxSecretStoreTests(unittest.TestCase):
    def setUp(self):
        self.secret = FakeSecret()
        gi = types.ModuleType("gi")
        gi.require_version = lambda *_args: None
        repository = types.ModuleType("gi.repository")
        repository.Secret = self.secret
        repository.GLib = types.SimpleNamespace(MainLoop=FakeLoop)
        gi.repository = repository
        self.modules = patch.dict(sys.modules, {"gi": gi, "gi.repository": repository})
        self.modules.start()
        module_path = Path(__file__).resolve().parents[1] / "globalPlugins" / "githubForLinda" / "linux_secret.py"
        spec = importlib.util.spec_from_file_location("github_for_linda_linux_secret_test", module_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.module = module
        self.store = module.LinuxSecretStore()

    def tearDown(self):
        self.modules.stop()

    def test_lookup_returns_empty_when_missing(self):
        self.assertEqual(self.store.load(), "")

    def test_store_and_lookup(self):
        self.assertEqual(self.store._schema[0], "org.freedesktop.Secret.Generic")
        self.assertTrue(self.store.save("ghp_example_token"))
        self.assertEqual(self.store.load(), "ghp_example_token")

    def test_delete_removes_secret(self):
        self.store.save("ghp_example_token")
        self.assertTrue(self.store.delete())
        self.assertEqual(self.store.load(), "")

    def test_cli_fallback_passes_token_over_stdin(self):
        def no_secret_typelib(*_args):
            raise ValueError("Secret typelib is unavailable")

        self.modules.stop()
        gi = types.ModuleType("gi")
        gi.require_version = no_secret_typelib
        repository = types.ModuleType("gi.repository")
        gi.repository = repository
        self.modules = patch.dict(sys.modules, {"gi": gi, "gi.repository": repository})
        self.modules.start()

        with patch.object(self.module, "_find_secret_tool", return_value="/usr/bin/secret-tool"), patch.object(
            self.module.subprocess, "run", return_value=types.SimpleNamespace(returncode=0, stdout="", stderr="")
        ) as run:
            store = self.module.LinuxSecretStore()
            self.assertTrue(store.save("ghp_private_token"))
            args, kwargs = run.call_args
            self.assertNotIn("ghp_private_token", args[0])
            self.assertEqual(kwargs["input"], "ghp_private_token")

    def test_secret_tool_is_found_outside_path(self):
        with patch.object(self.module.shutil, "which", return_value=None), patch.object(
            self.module.os.path, "isfile", side_effect=lambda path: path == "/usr/bin/secret-tool"
        ), patch.object(self.module.os, "access", return_value=True):
            self.assertEqual(self.module._find_secret_tool(), "/usr/bin/secret-tool")


if __name__ == "__main__":
    unittest.main()
