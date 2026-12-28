# GitHub for Linda

This repository is a **Linux/Linda port in early public testing** of [githubForNVDA](https://github.com/Mahadeesh18/githubForNVDA).

The maintainer has verified that the add-on starts in Linda, saves and retrieves a GitHub token through Secret Service, and successfully retrieves repository details and Issues from the GitHub API. This is an initial runtime check, not full feature validation. The project is **not yet production-ready**: dialogs, background workers, updater behavior, and the complete feature set still need broader testing. Please install for testing, report problems, and avoid relying on it for critical operations.

The goal is to preserve the upstream GitHub functionality while replacing its platform integration with Linda/Linux-native APIs and ensuring full keyboard and screen-reader accessibility.

See [PORTING.md](PORTING.md) for the initial technical audit, known blockers, and implementation plan.

## Compatibility

- Linda compatibility: **initial runtime validation completed on Debian 13 with Linda 2026.3.1; broader compatibility testing is ongoing**.
- Upstream compatibility: NVDA 2026.1–2026.3.3 (inherited from the source project; not a Linda compatibility claim).
- License: GPL-2.0.

## Table of Contents

- [Installation](#installation)
- [Getting Started](#getting-started)
- [Moving Around and Core Shortcuts](#moving-around-and-core-shortcuts)
- [Main Menu](#main-menu)
- [Key Features](#key-features)
- [Download Counts](#download-counts)
- [Updates](#updates)
- [Settings and Configuration](#settings-and-configuration)
- [Privacy and Safety](#privacy-and-safety)
- [Troubleshooting](#troubleshooting)
- [Developer Information](#developer-information)

## Installation

For a keyboard- and screen-reader-first test procedure, see [LINDA_TESTING.md](LINDA_TESTING.md).

A versioned `.nvda-addon` test bundle is produced by GitHub Actions. Open the [latest successful package build](https://github.com/R1BQE/githubForLinda/actions/workflows/port-checks.yml), open its Artifacts section, and download `githubForLinda-<version>.nvda-addon`. The artifact is already the installable `.nvda-addon` file: do not extract it. Open it with Linda's add-on manager and restart Linda when prompted. Until a tagged GitHub pre-release is published, Actions is the download source. Before testing, make sure a Secret Service provider is running; on Debian, `libsecret-tools` provides the `secret-tool` fallback if Linda cannot load the libsecret GI bindings. If startup fails, disable/remove the add-on from the add-on manager or restore Linda's previous state.

## Getting Started

### 1. Open the add-on

Open the Linda menu > **Preferences** > **GitHub for Linda**.

The add-on does not assign any shortcut keys. To add your own, open Linda menu > **Preferences** > **Input gestures** > _GitHub for Linda_. You can assign keys to these commands:

- Opens the GitHub for Linda main menu
- Announces how many unread GitHub notifications you have
- Opens the What's New page

### 2. Set up your Personal Access Token

- Open Linda menu > **Preferences** > **Settings** > **GitHub for Linda**.
- Press **Create new personal access token**. GitHub opens in your browser with the needed permissions already ticked.
- Copy the token and paste it into **Paste your personal access token**.
- Press **Test personal access token**, then press **OK** to save.

If you create the token yourself, choose a classic token. `repo`, `notifications`, `gist` and `workflow` cover the main features. Some features need extra permissions, such as `delete_repo` or `user`.

## Moving Around and Core Shortcuts

| Key | What it does |
| --- | --- |
| Escape | Closes the current window |
| Alt+B | Back |
| Alt+E | Exit, from the main menu |
| Tab | Moves between controls |
| Enter | Opens the selected item |
| Delete | Deletes or removes the selected item, where supported |
| Backspace | Goes up one folder in the repository browser |
| Applications key | Opens the menu of actions for the selected item |
| Control+Enter | Submits forms with multi-line boxes |
| Control+F | Jumps to the search box, or finds text in a file |
| F3 | Finds the next match in a file |
| Control+G | Goes to a line in a file |
| Control+S | Commits your changes to a file |
| F5 | Refreshes a list |

## Main Menu

- My Profile
- My Work
- My Repositories
- GitHub Settings
- Search Public Repositories
- Open Link or Repository
- Notifications
- Gists
- Bookmarked Repositories
- GitHub Status
- Download Counts
- User Guide in Browser

## Key Features

### My Work

Items assigned to you, pull requests waiting for your review, your open pull requests and issues, mentions, and what you recently finished.

### My Repositories

- Search and sort your repositories.
- Create, open, rename and delete repositories.
- Edit the description, topics and website address.
- Star, fork, bookmark, archive, download, make public or private, and change the default branch.
- View or edit the README, and copy the clone, repository or ZIP link.

The actions you can use depend on your access to the repository.

### Repository Browser

- Search files and folders in the current folder.
- Create files and folders, and upload files or whole folders with a progress bar and beep.
- Rename, move, duplicate, delete and download files and folders.
- Switch, create and delete branches, and view commit and file history.
- See who starred the repository.

### Editing Files

Edit UTF-8 text files directly. If you press Escape with unsaved changes, the add-on asks whether you want to save them:

- **Yes, save and go back**
- **No, discard and go back**

Press Escape in that dialog to return to the file.

### Issues and Pull Requests

- Read descriptions, comments, reviews and changed files.
- Add comments, close or reopen, review and merge.
- Edit titles, labels and assignees, and lock conversations.
- Create issues using the repository's templates and forms.
- Attach files to a new issue. Saving files other than small text files needs write access.
- If a template adds a label and you do not have write access, the add-on offers to open the form on GitHub so that the label is added.

### Releases

- Read release notes, download files and copy download links.
- Create a normal release, draft or pre-release, and attach files.
- Delete a release together with its tag. The tag of a draft release is left alone.

### GitHub Actions

View workflow runs, jobs, steps and logs. Re-run or cancel runs.

### Notifications, Gists and Search

- Read and manage notifications, with optional background checks and sounds.
- Create, view, edit and delete gists.
- Search repositories, users, organizations, issues, pull requests and code.
- Open any GitHub link, and bookmark repositories.

### Profile and GitHub Settings

- View and edit your profile, email visibility, status and social media links.
- View pinned repositories, the contribution graph, organizations, achievements and starred repositories.
- View other users' profiles, and follow or unfollow them.
- Manage email addresses, SSH and GPG keys, blocked users, invitations, interaction limits, watched repositories and Codespaces secrets.

## Download Counts

See how often the release files of any repository you add have been downloaded.

- Add a repository as `owner/repo` or paste its link.
- Press Enter to see details of the latest and older releases, and use **Copy Details** to copy them.
- Press **Check Now** to look for new releases and downloads.
- Press Delete or **Remove Repository** to remove it from the list.

GitHub provides only the number of downloads, not who downloaded the files.

## Updates

Automatic update checks are being redirected to this fork. Installing updates remains disabled as a supported workflow until a Linda-compatible `.nvda-addon` package and restart path have been tested.

## Settings and Configuration

Open Linda menu > **Preferences** > **Settings** > **GitHub for Linda**. You can configure:

- Your personal access token.
- Background notification checks, filters and sounds, including your own `.wav` file.
- Whether notifications are marked as read when you open them.
- Word wrapping when viewing files.
- Whether you are asked for a commit message.
- The upload progress beep.
- The download folder.
- How download counts are sorted, and how often they are checked in the background.
- **Automatically check for updates on Linda startup**, and the **Check for updates** button.

## Privacy and Safety

- On Linux, the token is stored in the desktop Secret Service (for example GNOME Keyring); there is no plaintext fallback. The Windows build continues to use DPAPI.
- Your token is sent only to GitHub's API and upload servers.
- Searches are not saved.
- Deleting a repository, release or branch asks you to confirm first.

## Troubleshooting

- **Permission denied:** your token is missing a permission. Create a new token from the add-on settings.
- **Single sign-on required:** on GitHub's token page, choose **Configure SSO** and authorize the token.
- **Rate limit reached:** wait, or set a token. **GitHub Status** shows when the limit resets.

## Developer Information

If you find a bug or have a suggestion, please contact me.

- **Author:** Mahadeesh
- **Email:** Mahadeesh18@gmail.com
- **GitHub Profile:** https://github.com/Mahadeesh18
- **Source Code and Contributions:** https://github.com/Mahadeesh18/githubForNVDA
