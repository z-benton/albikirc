# albikirc

A minimal, accessible IRC client using wxPython. Focused on VoiceOver (macOS) and cross‑platform compatibility.

## Features
- wxPython app with menu bar and keyboard shortcuts
- Accessible control names for screen readers
- Chat panel with transcript, input box, user list
- Timestamps and minimal theme (system/light/dark)
- IRC client with basic IRCv3 tag parsing, CTCP handling, JOIN/PART/NICK/QUIT events, and user list updates
- Connect dialog with labeled fields (host, port, nick, TLS, optional SASL and client cert)
- Slash commands: /join, /list, /part, /nick, /me, /msg, /query, /quit, /notice, /topic, /whois, /raw
- Channel list browser with search
- Event bus for decoupling UI and IRC client

## Requirements
- Python 3.12 or newer
- Recommended for source installs: `uv`
- Fallback: `pip` and a working C/C++ toolchain as required by wxPython (>=4.2.1) on your OS
  - macOS: Xcode Command Line Tools installed (`xcode-select --install`)
  - Linux: GTK3 and development headers installed (see your distro docs)
  - Windows: Recent CPython + pip; wheels are usually available

## Quickstart (uv, recommended)
`uv` creates and manages the project environment automatically from `pyproject.toml`
and `uv.lock`, so you do not need to activate a virtualenv by hand.

1) Install `uv` if needed: https://docs.astral.sh/uv/getting-started/installation/

2) Install dependencies

   - `uv sync`

3) Run the app from source

   - `uv run albikirc`

4) Developer commands

   - `uv sync --group dev`
   - `uv run ruff check albikirc`
   - `uv run python -m albikirc.app`

## Quickstart (manual virtual environment fallback)
The following creates an isolated virtual environment, installs dependencies, and runs the app from source.

1) Create a virtual environment

   - macOS/Linux:
     - `python3 -m venv .venv`
     - `source .venv/bin/activate`

   - Windows (PowerShell):
     - `py -3 -m venv .venv`
     - `.venv\Scripts\Activate.ps1`

2) Upgrade tooling and install dependencies

   - `python -m pip install --upgrade pip wheel`
   - macOS/Linux: `pip install -r requirements.txt`
   - Windows (PowerShell): `pip install -r requirements.txt`

   Notes:
   - If installation fails, try `pip install wxPython` directly and review platform notes. Prebuilt wheels vary by OS and Python release.

3) Run the app

   - `python -m albikirc.app`

4) Deactivate the environment when finished

   - `deactivate`

## Build macOS App (.app)
- Script: `./build-macos.sh` builds a double‑clickable `dist/Albikirc.app` and a zip.
- Cleanup: the script removes duplicates so only the `.app` remains (the extra `dist/Albikirc` folder is deleted). Use `--clean` to remove all build artifacts.
- If `uv` is installed, the script uses `uv sync --group build` automatically.
- Without `uv`, it falls back to an active/local virtualenv or creates `.venv-build/`.

### Basic Usage
- Build: `./build-macos.sh`
- Run: `open dist/Albikirc.app`
- Zip output: `dist/Albikirc-macOS-<arch>.zip`

### Options
- `--clean`: remove `build/`, `dist/`, and the generated spec; then exit.
- `--no-zip`: skip creating the zip; only produce the `.app`.
- `--icon path.icns`: include a custom `.icns` as the app icon.
- `--python /path/to/python3`: use a specific Python 3 interpreter.

### Environment Behavior
- If `uv` is installed, the script uses the locked project environment.
- Otherwise, if an active virtualenv is detected, the script reuses it.
- Otherwise, it looks for `.venv/` or `.venv312/` and reuses them if present.
- If none are found, it creates and uses `.venv-build/` automatically.

### Architecture Notes
- The app architecture follows the Python interpreter used (arm64 vs x86_64).
  - Apple Silicon (arm64): run normally with an arm64 Python 3.x (default).
  - Intel (x86_64): either build on an Intel Mac, or on Apple Silicon using Rosetta with an x86_64 Python 3.x.
    - Example on Apple Silicon (Rosetta): `arch -x86_64 ./build-macos.sh --python /usr/local/bin/python3`
    - Ensure the specified Python is x86_64 and has compatible `wxPython`/`PyInstaller` wheels.

### Gatekeeper
- Since the app is not code‑signed, macOS may warn on first launch. Bypass by right‑click → Open → Open, or remove quarantine: `xattr -dr com.apple.quarantine dist/Albikirc.app`.

## Build Linux Bundle
- Script: `./build-linux.sh` builds a PyInstaller bundle at `dist/Albikirc` and a tarball at `dist/Albikirc-linux-<arch>.tar.gz` (skip the tarball with `--no-tar`).
- Cleanup: use `--clean` to remove `build/`, `dist/`, and the generated spec file.
- If `uv` is installed, the script uses `uv sync --group build` automatically.
- Without `uv`, it falls back to an active/local virtualenv or creates `.venv-build/`.

### Basic Usage
- Build: `./build-linux.sh`
- Run: `dist/Albikirc/Albikirc` (onedir default) or `dist/Albikirc` when using `--onefile`
- Tar output: `dist/Albikirc-linux-<arch>.tar.gz`

### Options
- `--onefile`: produce a single-file binary instead of the onedir layout
- `--icon path`: include a custom icon (`.png` or `.ico`)
- `--python /path/to/python3`: use a specific Python 3 interpreter
- `--no-tar`: skip creating the tarball

Linux notes: ensure GTK3 runtime and development headers are installed so wxPython can run or build wheels.

## Shortcuts
- Connect: Cmd/Ctrl+N
- Connect to Saved: Cmd/Ctrl+Shift+N
- Join Channel: Cmd/Ctrl+J
- Channel List: Cmd/Ctrl+L
- Close Tab: Cmd/Ctrl+W (closing a channel tab leaves the channel)
- Preferences: Cmd/Ctrl+,
- Focus Message Input: Cmd/Ctrl+Shift+M
- Send Message: Enter (with input focused)
- Read Last Activity Summary: Cmd/Ctrl+Shift+A
- Help: F1
- Start a private message: Double‑click a user in the user list

## Accessibility Notes
- Controls use `SetName(...)` to expose readable names to screen readers.
- Standard wx controls and labeled layouts aid VoiceOver.
- Tab order is arranged to move logically across chat transcript → input → send → users.

## Configuration
- Config is stored at `~/.albikirc/config.json` and is written automatically when preferences change.
- Saved server entries (if any) are kept alongside other settings in this file.

## Next Steps
- Add per‑server and identity preferences
- Theming and message formatting

See `things-to-be-done.md` for the full list. Window size and position are restored between sessions; open tabs are not yet restored.

<!-- SwiftUI prototype not included in this repo; section removed to avoid confusion. -->

## Notes
- The client implements a threaded IRC engine with optional TLS. Connection setup
  runs in a background worker; starting another connection or closing the app
  invalidates the pending attempt.
  - Use the Connect dialog to specify host, port, nick, TLS, optional SASL credentials, and optional TLS client certificate.

## License
This project is licensed under the Apache License, Version 2.0. See the `LICENSE` file for details.

## Preferences Overview
- CTCP: Toggle auto‑reply to `CTCP VERSION`, ignore CTCP entirely, and customize the version string.
- Notifications:
  - `Show join/part notices in channels`: when enabled, a short message appears in the channel when users join or part. When disabled, these notices are suppressed. The user list still refreshes.
  - `Show quit/nick notices in Console`: when enabled, QUIT and nickname change events display in the Console tab; disable to hide them.
  - `Compact activity summaries`: batch join/part/kick into a single summary line per interval instead of many lines.
  - `Summary window (seconds)`: how long to batch activity before summarizing (default 10s).
  - `Show NOTICEs inline in tabs`: when enabled, NOTICEs targeting a channel or you (PM) appear inline in that conversation with a `[notice]` label; when disabled, they appear only as Console status lines.
  - `Show raw server lines in Console`: off by default; when enabled, every line received from the server is shown as is, for troubleshooting.
- Connection:
  - `Reconnect automatically`: reconnect after an unexpected socket loss using bounded exponential backoff (2–60 seconds).
  - `Rejoin channels after reconnecting`: after the server welcome completes, rejoin channels that were active before the connection was lost. Channels you part or are kicked from are not rejoined.
  - Intentional disconnects, `/quit`, app shutdown, and choosing another server never trigger reconnect.
- Sounds: A bundled sound pack is enabled by default with event-specific sounds for messages, mentions, notices, channel messages, and private/query messages. You can point each event to a custom file.
  - Playback interrupts in-flight clips so new alerts are heard immediately.
  - Experimental: Optional synthesized beep tones (ascending on send, descending on receive) remain opt-in.
- Text to Speech: On macOS, the app speaks through Apple’s `AVSpeechSynthesizer`, falling back to the `say` command if that framework is unavailable. An experimental option can try routing announcements through VoiceOver when VoiceOver is enabled and allowed to be controlled with AppleScript.

## Behavior Details
- Console: Server errors and replies are shown in readable form. Turn on `Show raw server lines in Console` in Preferences (Notifications) to see every line as received.
- Saved servers: Removing one asks for confirmation. Import keeps connection settings but not passwords.
- Sound errors: A sound that cannot be played is reported once in the Console; sounds stay on.
- TLS: New connections use TLS on port 6697 by default. Uncheck `Use TLS` to connect without encryption.
- Login: Saved servers using SASL ask for the password each time. If your nickname is taken during login, alternatives are tried automatically.
- Mentions: Your current nickname must appear as a whole nickname, ignoring case.
- Tabs: Tabs created by server activity open in the background.
- Message tags: The client strips IRCv3 message tags (lines starting with `@`) for robust parsing, so messages from servers with tags display correctly.
- User list tracking: The client maintains in‑memory channel membership and updates the sidebar immediately on JOIN/PART/KICK/QUIT/NICK without issuing extra `NAMES` calls. Initial membership accumulates across `RPL_NAMREPLY` (353) chunks until
  `RPL_ENDOFNAMES` (366), preserving membership changes received in between.
  Leaving a channel, being kicked, or disconnecting clears its user list.
- Activity summaries: When enabled, the client emits a single line like `[activity] 3 joined (alice, bob, cara); 1 left (dave)` per channel after the configured summary window. A copy is shown in the status bar for quick review.
- PM/Query routing: If the message target equals your nick, the message is routed to a private tab with the sender’s name. Preferences include a distinct sound for private/query messages.
- ACTION (`/me`): Incoming CTCP ACTION shows as `* nick action`. Outgoing `/me` is echoed as `* <your-nick> action` for consistency.
- Experimental beeps: When enabled in Preferences, the app plays short synthesized tones for send/receive events in addition to any configured sounds.
 - Notices: When “Show NOTICEs inline in tabs” is enabled (default), NOTICEs to a channel or to you (PM) appear inline in that conversation with a `[notice]` label and use the “notice” sound and optional TTS; otherwise they appear only as Console status lines.
 - WHOIS/TOPIC replies: Common numerics are summarized in Console (topic info and whois details) when you use `/whois` or `/topic`.

## Slash Commands

- `/join <#channel> [key]` — Join a channel, optionally with a key. Alias: `/j`
- `/list [mask]` — Browse channels on the server.
- `/part [#channel] [reason]` — Leave the current or given channel. Alias: `/p`
- `/nick <newnick>` — Change your nickname.
- `/me <action>` — Send an action to the current tab (echoed as `* <your-nick> action`).
- `/msg <nick> <text>` — Send a private message. Aliases: `/query`, `/pm`
- `/quit [reason]` — Disconnect and close the app.
- `/notice <target> <text>` — Send a NOTICE to a user or channel.
- `/topic [#chan] [text]` — Show or set the topic for a channel.
- `/whois <nick>` — Query WHOIS information.
- `/raw <line>` — Send a raw IRC command.

## Changelog
- See `CHANGES.md` for a detailed list of updates.

## Troubleshooting
- wxPython install issues: Ensure you are using a Python version with available wheels for your OS. If compilation is required, install platform build tools and GTK3 dev packages (Linux) or Xcode CLT (macOS). Consult https://wxpython.org/pages/downloads/ for guidance.
- GUI backend errors on Linux: Verify the necessary GTK libraries are present and try running from an X11 session if Wayland causes issues.

## Regression checks

Run `uv run python -m unittest discover -s tests -v` (or use your virtualenv's Python).
The tests use local socket pairs and simulated connection delays; no external IRC
server or saved configuration is needed. Scenarios cover slow connection/TLS
cancellation, reconnect races, registration order, multi-chunk NAMES replies,
interleaved membership events, and disconnect cleanup.
They also cover tab selection, slash commands, login, mentions, server import and
removal, sound errors, and Console output.

For manual verification, run `uv run albikirc`, connect to a slow or unreachable
host, and check that menus, message input, and window closing remain responsive.
On a working server, join a populated channel, check the complete user list, then
verify JOIN/PART/NICK/QUIT updates and a clean list after leaving and rejoining.
