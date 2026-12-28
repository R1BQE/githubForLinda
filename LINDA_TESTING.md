# Testing GitHub for Linda on Linux

This is a controlled test build, not a stable release. The manifest declares Linux so Linda can load the add-on; that declaration does not certify every feature.

## Install

1. Open the latest successful **Port checks and Linda test package** run in the repository's Actions tab.
2. Download the artifact named `githubForLinda-linux-test-<commit>`.
3. Extract the downloaded artifact ZIP. Inside it is the actual `.nvda-addon` file.
4. Install that file through Linda's add-on manager and restart Linda when prompted.

Do not install the source ZIP from the repository's Code menu; it is not the add-on bundle.

## First startup checks

The current test build writes startup checkpoints to the Linda log. Search for `GitHub for Linda: startup stage` and `GitHub for Linda: delayed startup`. The last checkpoint identifies how far initialization got; an exception traceback immediately after it identifies the failing operation. If the add-on fails to load before its constructor starts, there may be no checkpoint, but Linda should still record the Python import traceback.

1. After restart, check that Linda starts normally and that the log has no import or plugin-initialization error for `githubForLinda`.
2. Open Linda's Preferences menu and check for **GitHub for Linda**.
3. Open Input Gestures and verify that the add-on category and its scripts are listed.
4. Open Linda Settings and verify that **GitHub for Linda** appears as a settings category.
5. Open the add-on's main menu. Navigate with the keyboard only: Up/Down, Enter, and Escape. Check that focus is announced and returns to a sensible place when the dialog closes.

## Token storage

A running desktop Secret Service provider is required. The add-on prefers libsecret GI bindings and falls back to `secret-tool`. On Debian, the command-line fallback is provided by:

```sh
command -v secret-tool
```

If the command is missing, install `libsecret-tools`. This alone does not provide a keyring service; a Secret Service provider must also be running and unlocked.

In the settings panel, enter a test GitHub personal access token with only the permissions needed for the features being tested. Save, close Linda Settings, reopen it, and verify that the token is still present without enabling the option that speaks it aloud. Remove the token through the settings panel after testing. Do not paste the token into logs or issue reports.

## Functional checks

After saving the token:

- Open a public repository and verify that repository details load.
- Open the user's repositories and verify list navigation and item announcements.
- Open notifications and verify loading, filtering, and opening an item.
- Open a repository issue or pull request and test its controls using the keyboard.
- Test opening an external link; confirm that the system browser is launched.
- Test notification settings with background polling disabled first. Enable polling only after the basic UI works.

Not every upstream feature has been validated on Linda yet. Record the exact screen, control, key sequence, spoken output, and any error rather than assuming a failure is a screen-reader issue.

## Shutdown and rollback

1. Restart Linda once after using the add-on and check that no background worker or timer produces an error during shutdown.
2. If startup fails, open the add-on manager, disable or remove **GitHub for Linda**, and restart Linda.
3. Report the relevant Linda log excerpt with tokens and other secrets removed.

A successful CI build only proves Python compilation, the unit tests, manifest checks, and package structure. The checks above are the real runtime and accessibility validation.
