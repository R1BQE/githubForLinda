# GitHub for Linda
# Copyright (C) 2025-2026 Mahadeesh and contributors
# This file is covered by the GNU General Public License, version 2.
# See the file LICENSE for more details.

"""Linux credential storage backed by the desktop Secret Service."""

import os
import shutil
import subprocess
import threading


_SCHEMA_NAME = "org.freedesktop.Secret.Generic"
_ATTRIBUTES = {"application": "githubForLinda", "purpose": "github-personal-access-token"}
_LABEL = "GitHub for Linda personal access token"
_SECRET_TOOL_CANDIDATES = (
    "/usr/bin/secret-tool",
    "/bin/secret-tool",
    "/usr/local/bin/secret-tool",
    "/run/current-system/sw/bin/secret-tool",
)


class SecretServiceUnavailable(RuntimeError):
    """Raised when the desktop Secret Service cannot be used safely."""


def _find_secret_tool():
    """Find secret-tool even when Linda's isolated PATH omits Debian system paths."""
    executable = shutil.which("secret-tool")
    if executable:
        return executable
    for candidate in _SECRET_TOOL_CANDIDATES:
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate
    return None


class LinuxSecretStore:
    """Store one GitHub token in libsecret (GNOME Keyring, KWallet, etc.).

    The synchronous public interface matches the add-on's existing TokenStore.
    On the GUI thread, libsecret's asynchronous API is driven by a nested GLib
    main loop so desktop unlock prompts remain interactive. Worker threads use
    the synchronous libsecret API.
    """

    def __init__(self):
        self._mode = None
        self._secret_tool = _find_secret_tool()
        try:
            import gi
            gi.require_version("Secret", "1")
            from gi.repository import GLib, Secret
            self._GLib = GLib
            self._Secret = Secret
            self._schema = Secret.Schema.new(
                _SCHEMA_NAME,
                Secret.SchemaFlags.NONE,
                {"application": Secret.SchemaAttributeType.STRING,
                 "purpose": Secret.SchemaAttributeType.STRING},
            )
            self._mode = "gi"
        except Exception as error:
            if self._secret_tool:
                self._mode = "cli"
            else:
                raise SecretServiceUnavailable(
                    "The Secret Service backend is unavailable: Linda cannot load "
                    "the libsecret GI typelib and secret-tool was not found. On Debian, "
                    "install libsecret-tools (and a Secret Service provider such as "
                    "gnome-keyring), then restart Linda. Checked PATH and standard "
                    "system locations for secret-tool."
                ) from error

    def _run_secret_tool(self, operation, token_input=None):
        command = [self._secret_tool, operation]
        if operation == "store":
            command.append("--label=" + _LABEL)
        command.extend((
            "application", _ATTRIBUTES["application"],
            "purpose", _ATTRIBUTES["purpose"],
        ))
        try:
            result = subprocess.run(
                command,
                input=token_input,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=30,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            raise SecretServiceUnavailable(
                "secret-tool could not complete the Secret Service request."
            ) from error
        if operation == "lookup" and result.returncode == 1:
            return ""
        if result.returncode != 0:
            raise SecretServiceUnavailable(
                "Secret Service rejected the secret-tool request "
                "(exit status %d)." % result.returncode
            )
        return result.stdout.strip() if operation == "lookup" else True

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
        if self._mode == "cli":
            return self._run_secret_tool("lookup") or ""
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
        if self._mode == "cli":
            return bool(self._run_secret_tool("store", token))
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
        if self._mode == "cli":
            return bool(self._run_secret_tool("clear"))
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
