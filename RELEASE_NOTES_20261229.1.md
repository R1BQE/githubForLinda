# GitHub for Linda 20261229.1 — Public testing (pre-release)

This is the first public testing build of the Linux/Linda port of GitHub for NVDA.

## Verified in the maintainer's environment

- Add-on starts in Linda 2026.3.1 on Debian 13.
- GitHub personal access token can be saved and retrieved through the desktop Secret Service.
- The add-on successfully retrieves repository information and the Issues list from the GitHub API.
- The installable `.nvda-addon` package is built by GitHub Actions and validated by CI.

## Included Linux adaptations

- Linux add-on identity and platform declaration.
- Secret Service credential storage, with a `secret-tool` fallback for Linda's isolated Nix environment.
- Linux desktop browser launching.
- Linux filename handling.
- Versioned, directly installable `.nvda-addon` build artifact.

## Important limitations

This is a testing pre-release, not a stable production release. The full feature set has not yet been validated on Linda. In particular, broader testing is still needed for dialogs and focus behavior, background workers and shutdown, notifications, pull requests, GitHub Actions, releases, gists, and updater behavior.

There is also a known Linda add-on update failure under investigation: [getlinda/linda#275](https://github.com/getlinda/linda/issues/275). Installing this build manually is currently the safer testing path; do not rely on automatic in-place updates until that issue is resolved and verified.

## Installation

Download the installable `.nvda-addon` file from the GitHub Actions artifact named `githubForLinda-20261229.1.nvda-addon` in the successful [package build](https://github.com/R1BQE/githubForLinda/actions/runs/52393583807). The artifact itself is the add-on file; no extra ZIP extraction is required. Install it through Linda's add-on manager and restart Linda when prompted.

## Feedback

Please report the exact Linda version, Linux distribution, steps to reproduce, expected behavior, actual behavior, and relevant log excerpt. Remove personal access tokens and other secrets from logs before sharing them.
