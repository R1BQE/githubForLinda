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

The add-on stores the token in the desktop Secret Service (GNOME Keyring, KWallet, or another compatible provider). It does not write the token to a plaintext file.

Linda runs in an isolated Nix Python environment. It may therefore be unable to load Debian's `Secret` GI typelib even when the system package is installed. The add-on also searches standard Debian executable locations for `secret-tool`, not only Linda's restricted `PATH`.

Check whether the CLI backend is installed:

```sh
command -v secret-tool
```

If it is missing, install the Debian client and a Secret Service provider:

```sh
sudo apt install libsecret-tools gnome-keyring
```

A Secret Service provider must also be running in the logged-in desktop session and its keyring must be unlocked. Installing `libsecret-tools` alone does not start a provider. After installing, restart Linda so the add-on can detect `secret-tool`.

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
