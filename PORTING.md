# Porting githubForNVDA to Linda

## Current state

This repository is a newly created fork of `Mahadeesh18/githubForNVDA`. The code is a work-in-progress Linux/Linda port. A CI-built Linux test bundle is available for controlled installation, but the add-on is **not production-ready** and has not yet been validated in a live Linda session.

The upstream implementation is substantial and should be adapted incrementally rather than rewritten. Preserve its GitHub REST/API behavior and feature coverage wherever possible, while replacing the NVDA/Windows integration.

## Audit findings

### Platform coupling

The current package imports NVDA-only modules throughout its entry point and feature modules:

- `addonHandler`, `globalPluginHandler`, `globalVars`, `scriptHandler`, `gui`, `queueHandler`, `ui`, `tones`, `nvwave`, and `logHandler`.
- wxPython is used directly for dialogs, controls, settings panels, file/folder choosers, timers, event dispatch, and modal windows. This is **not automatically a blocker**: Linda ships wxGTK and a Linux-specific `linuxPlatform.ownGui` compatibility layer that repairs important NVDA wx dialog, focus, menu and AT-SPI behavior. We should initially retain wx and validate the add-on against Linda's actual wxGTK runtime instead of prematurely rewriting every dialog.
- `__init__.py` registers a global plugin, NVDA settings panel, system-tray Preferences menu item, input gestures, startup timers, and background watchers. Linda retains much of the NVDA add-on API, but each of these integration points still needs a runtime test.
- `notify.py` subclasses NVDA's `SettingsPanel` and uses `guiHelper`, `nvwave`, and NVDA UI speech.
- `updater.py` installs NVDA add-on bundles through `addonHandler` and uses NVDA restart/message-box APIs.
- `os.startfile` is used for opening the local user guide and is unavailable on Linux.

Many feature modules construct wx dialogs and call NVDA speech or event APIs. Linda is based on NVDA and retains a significant part of that add-on API; it also has Linux-specific wxGTK accessibility repairs. Therefore the right first step is a real compatibility test under Linda, not a blanket replacement of wx. Merely changing the add-on manifest or renaming the package will still not make the project compatible.

### Credential storage

The original Windows implementation uses DPAPI through `ctypes.WinDLL("crypt32")`. That path remains for Windows, but Linux now selects `linux_secret.py`, which uses libsecret/Secret Service.

Linux token operations fail closed when libsecret bindings or a Secret Service provider are unavailable. The legacy plaintext `gh_token.txt` is removed only after a successful Secret Service write. The Windows DPAPI file `gh_token.dat` is never deleted or overwritten by the Linux path because Linux cannot decrypt it.

### Portable code worth preserving

The repository already contains useful platform-independent behavior:

- GitHub REST requests, response/error normalization, pagination and repository/link parsing.
- Data formatting, text encoding, branch-name validation, filename/path utilities.
- Repository, issue, pull request, release, gist, profile, workflow and notification business logic.
- Background task coordination, which will need a Linda-compatible dispatcher and lifecycle.

Some helpers currently live in `core.py` beside Windows token storage and NVDA/wx integration. Extracting these into a platform-neutral layer is safer than importing `core.py` from new Linux modules.

### Accessibility requirements

The port must be tested with Linda's actual accessibility stack and a screen reader, not assumed accessible because wx controls have labels. Every dialog and control must have a meaningful accessible name, predictable focus on open/close, keyboard-only operation, spoken status/error feedback, and no mouse-only actions.

Linda's source includes `linuxPlatform.ownGui`, which adapts NVDA's wx-based dialogs to wxGTK and fixes label relationships, initial focus, keyboard menus, and other accessibility behavior. Retain the existing wx UI as the leading option, but test every dialog and control used by this add-on with Linda's shipped wxGTK and AT-SPI stack. Only replace individual controls or dialogs where those tests reveal a concrete failure. Keep the GitHub service layer independent of the UI either way.

## Recommended implementation sequence

1. **Runtime contract:** verify the add-on against Linda's retained NVDA plugin API, add-on loading, lifecycle, settings, speech, wxGTK event loop and packaging. Use Linda's Linux add-on portability checks as an early diagnostic, not as proof that the add-on works.
2. **Portable service layer:** isolate GitHub HTTP/API logic, models, parsing, formatting, and background jobs from Windows-only dependencies. Add tests that run under ordinary Linux Python.
3. **Linux integration:** implement secure token storage, config/data/cache paths, URL opening, file dialogs, notifications, sound, and logging using supported Linux/Linda APIs.
4. **Accessible UI:** initially retain wx dialogs and test them against Linda's wxGTK/AT-SPI compatibility layer. Port the main menu and common dialog primitives first, then repository browsing/search, then the remaining feature dialogs. Test with keyboard and screen reader after each stage.
5. **Packaging and lifecycle:** verify the add-on manifest and package with Linda's actual mechanism. Replace only the NVDA-specific update/install behavior that does not work on Linda; do not ship an NVDA add-on package under a Linda label.
6. **Feature parity:** port background notifications, activity/download watchers, profile/settings, issues/PRs, releases, gists and Actions; record any feature gaps explicitly.

## Rules for this fork

- Work on `main` unless the maintainer explicitly requests otherwise.
- Keep upstream copyright and GPL-2.0 notices. Mark modified source files with a clear change notice and date as required by GPL-2.0.
- Do not claim production compatibility or publish a stable release until it has been tested on Linda.
- Keep this document and the user-facing README current as the port progresses.

## CI and Linux test builds

The workflow `.github/workflows/port-checks.yml` is intentionally opt-in on pushes to `main`.
Use one of these exact markers in the commit subject:

- `[test]` — Python syntax compilation and manifest sanity checks.
- `[build]` — create and upload a `.nvda-addon` Linux test bundle; also runs syntax compilation.
- `[all]` — run both jobs.

A normal commit without one of these markers does not consume a runner beyond GitHub's skipped workflow event. The workflow can also be started manually from the Actions tab; choose `check`, `build`, or `all`.

The build job creates a `.nvda-addon` test bundle containing `manifest.ini`, `globalPlugins`, and `doc`. CI validates the archive structure and Linux platform declaration. Install it through Linda's add-on manager for runtime testing; this is not a production release.

## Linda manifest platform gate

Linda's add-on loader treats a manifest without a `platforms` entry as Windows-only. The manifest now declares `platforms = linux` so the add-on manager can install it in Linda for controlled runtime testing. This declaration is necessary to test the port, but it is not evidence that all features work. Do not publish a stable release until the add-on has been loaded, exercised with the screen reader, and cleanly unloaded on Linda.

## Implemented Linux fixes

- The bundled User Guide menu entry now opens the local HTML file through Python's registered desktop browser instead of calling the Windows-only `os.startfile`. Failure is logged and announced.
- Linux token storage now uses libsecret/Secret Service, with no plaintext fallback. The backend and the platform token-store/migration logic have isolated unit tests; CI runs both suites. A real desktop keyring unlock/store/delete test in Linda is still required.
- The update checker now queries this fork rather than upstream githubForNVDA, verifies that a downloaded bundle declares support for the current platform, and uses the distinct `githubForLinda` add-on identity.
- The user-facing product label and manifest identity are now GitHub for Linda. The Python package now lives under `globalPlugins/githubForLinda`, avoiding module-name collisions with the upstream NVDA add-on if both are installed. The existing config section and data directory names remain unchanged to preserve user settings and data.
- Download filename sanitization now follows POSIX filename rules on Linux instead of unnecessarily applying Windows reserved-name and character restrictions.

## Linux credential backend implementation

The platform-neutral `TokenStore` is isolated in `globalPlugins/githubForLinda/credentials.py`. It delegates Linux operations to `linux_secret.py` (libsecret GI or `secret-tool`) and retains DPAPI on Windows.

Runtime requirements on Debian-family desktops:

- `python3-gi` / Linda's PyGObject runtime;
- either `gir1.2-secret-1` (libsecret GObject Introspection bindings) or `libsecret-tools` (the `secret-tool` command);
- `libsecret-1-0` and a running Secret Service provider, such as GNOME Keyring or KWallet's Secret Service compatibility.

The backend uses the standard `org.freedesktop.Secret.Generic` schema and Secret Service's default collection, so credentials written through libsecret and `secret-tool` are interoperable. It prefers libsecret GI bindings; if Linda's GI_TYPELIB_PATH does not expose the Secret typelib, it can use `secret-tool` without passing the token in process arguments. GUI-thread GI operations use libsecret asynchronous calls inside a GLib main loop so an unlock prompt can be handled; worker-thread GI operations use the synchronous API. CLI operations have a 30-second timeout. If neither interface or the service is available, token operations fail closed and log the reason. No plaintext fallback is created.

The old `gh_token.txt` legacy token is migrated only after Secret Service confirms a successful store, then the plaintext file is removed. The Windows DPAPI file `gh_token.dat` is deliberately left untouched on Linux because it cannot be decrypted there.

Unit tests live in `tests/test_linux_secret.py` and `tests/test_credentials.py`; the opt-in CI check runs them without requiring a real desktop keyring.



The Linux credential CI check now runs nine mocked unit tests and also installs the real Ubuntu libsecret bindings/tools to verify that the backend can initialize against the system runtime. This validates the Python/GI interface, not a live user keyring or Linda's exact Nix runtime.
