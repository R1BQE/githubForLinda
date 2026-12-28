# Porting githubForNVDA to Linda

## Current state

This repository is a newly created fork of `Mahadeesh18/githubForNVDA`. At the initial porting audit, the Python package is still the upstream NVDA implementation. It is **not yet a working Linda add-on** and must not be installed as one.

The upstream implementation is substantial and should be adapted incrementally rather than rewritten. Preserve its GitHub REST/API behavior and feature coverage wherever possible, while replacing the NVDA/Windows integration.

## Audit findings

### Platform coupling

The current package imports NVDA-only modules throughout its entry point and feature modules:

- `addonHandler`, `globalPluginHandler`, `globalVars`, `scriptHandler`, `gui`, `queueHandler`, `ui`, `tones`, `nvwave`, and `logHandler`.
- wxPython is used directly for dialogs, controls, settings panels, file/folder choosers, timers, event dispatch, and modal windows.
- `__init__.py` registers a global plugin, NVDA settings panel, system-tray Preferences menu item, input gestures, startup timers, and background watchers.
- `notify.py` subclasses NVDA's `SettingsPanel` and uses `guiHelper`, `nvwave`, and NVDA UI speech.
- `updater.py` installs NVDA add-on bundles through `addonHandler` and uses NVDA restart/message-box APIs.
- `os.startfile` is used for opening the local user guide and is unavailable on Linux.

These are not isolated imports: many feature modules construct wx dialogs and call NVDA speech or event APIs. Merely changing the add-on manifest or renaming the package will not make the project compatible.

### Credential storage

`core.py` implements token encryption with Windows DPAPI through `ctypes.WinDLL("crypt32")` and `kernel32`. This cannot run on Linux.

The Linux implementation must use an available desktop secret store (prefer Secret Service/libsecret when supported by the Linda runtime). If no secure backend is available, token saving must fail clearly and explain the requirement; never silently fall back to plaintext. Preserve the existing encrypted token data on disk during migration and do not overwrite or delete it until the new backend has successfully stored and verified the token.

### Portable code worth preserving

The repository already contains useful platform-independent behavior:

- GitHub REST requests, response/error normalization, pagination and repository/link parsing.
- Data formatting, text encoding, branch-name validation, filename/path utilities.
- Repository, issue, pull request, release, gist, profile, workflow and notification business logic.
- Background task coordination, which will need a Linda-compatible dispatcher and lifecycle.

Some helpers currently live in `core.py` beside Windows token storage and NVDA/wx integration. Extracting these into a platform-neutral layer is safer than importing `core.py` from new Linux modules.

### Accessibility requirements

The port must be tested with Linda's actual accessibility stack and a screen reader, not assumed accessible because wx controls have labels. Every dialog and control must have a meaningful accessible name, predictable focus on open/close, keyboard-only operation, spoken status/error feedback, and no mouse-only actions.

Verify wxPython availability and its AT-SPI behavior in the supported Linda environment before choosing whether to retain wx for the UI. If wx does not expose a reliable accessible tree, use Linda's supported native UI toolkit and keep the GitHub service layer independent of it.

## Recommended implementation sequence

1. **Runtime contract:** document Linda's add-on/plugin entry point, lifecycle, settings, speech, UI dispatch, logging, and packaging APIs. Verify which NVDA compatibility modules Linda intentionally supports.
2. **Portable service layer:** isolate GitHub HTTP/API logic, models, parsing, formatting, and background jobs from NVDA, wx, and Windows dependencies. Add tests that run under ordinary Linux Python.
3. **Linux integration:** implement secure token storage, config/data/cache paths, URL opening, file dialogs, notifications, sound, and logging using supported Linux/Linda APIs.
4. **Accessible UI:** port the main menu and common dialog primitives first, then repository browsing/search, then the remaining feature dialogs. Test with keyboard and screen reader after each stage.
5. **Packaging and lifecycle:** replace NVDA-specific registration/update/install behavior with Linda's actual mechanism. Do not ship an NVDA add-on package under a Linda label.
6. **Feature parity:** port background notifications, activity/download watchers, profile/settings, issues/PRs, releases, gists and Actions; record any feature gaps explicitly.

## Rules for this fork

- Work on `main` unless the maintainer explicitly requests otherwise.
- Keep upstream copyright and GPL-2.0 notices. Mark modified source files with a clear change notice and date as required by GPL-2.0.
- Do not claim compatibility or publish an installable release until it has been tested on Linda.
- Keep this document and the user-facing README current as the port progresses.
