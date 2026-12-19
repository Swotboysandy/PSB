# PSB · Portable Status Bar

<img src="icons/psb-app.png" alt="PSB icon" width="64" height="64">

Portable Status Bar (PSB) is an always-on-top Windows desktop widget for monitoring Codex, Claude, and Google Antigravity usage limits. It shows your remaining AI coding quota, countdowns to rate-limit resets, and free disk space anywhere on your screen.

**If PSB is useful to you, please [star the repo](https://github.com/Swotboysandy/PSB).**

![Windows desktop illustration showing PSB tucked above the taskbar in the bottom-right corner](docs/desktop.svg)

*Fictional desktop with example drives and AI agents. PSB can be dragged anywhere or dodge to another corner.*

<details>
<summary>See the controls up close or view the text preview</summary>

![Close-up of PSB with drive space, quota clock rings, and a reset tooltip](docs/preview.svg)

```text
                                      +-----------------------------+
                                      | C: 128 GiB  D: 256 GiB    |
                                      | Agent A     5h 68%   7d  12% |
                                      | Agent C     5h 36%          |
                                      | Agent B     5h 91%   7d 54% |
                                      | Drag       Layout    -   +  |
                                      +-----------------------------+
----------------------------------------------------------------------
 [Start] [Search]                                           10:24
```

</details>

## What PSB shows

| Feature | Details |
| --- | --- |
| Drive space | Free storage in GiB. The current Windows build reads `C:` and `F:`. |
| Codex quota | Remaining allowance and reset times from the signed-in Codex CLI. |
| Claude quota | Remaining 5h and 7d allowance from Claude Code's status line (`claude_status.py`), with a fallback to Claude Desktop's local `plan-usage-history.json` when no live CLI cache is available. |
| Antigravity quota | Remaining allowance and reset times from the signed-in Antigravity CLI (`agy`). |
| Reset clocks | Hover over a quota percentage or its clock ring to see the time until that window resets. |
| Layout & placement | Choose a single row, a stacked layout, or a vertical column. Drag PSB anywhere on screen, use **−** or **+** to resize, or shake the mouse over it rapidly to send it fleeing to another corner. PSB remembers these preferences. |

The quota percentage is the **allowance remaining**. Labels such as `5h` and `7d` identify the window. The hover countdown shows the **time remaining until reset**.

## Quick start

**Windows** · Download `PSB-Setup.exe` from [GitHub Releases](https://github.com/Swotboysandy/PSB/releases/latest), run the installer, then open **Portable Status Bar** from Start. The installer includes Python and Tkinter.

**Run from source** · Download or clone the repository and run this command with Python 3 and Tkinter.

```sh
python status_bar.py
```

On macOS, use `python3` if that’s how Python is installed. PSB has been tested on Windows. The macOS version has yet to be tested on a Mac.

For live quotas, install and sign in to the CLI for each provider you want to track. Open the agent itself to chat or run coding tasks.

## How it works

PSB uses Python and Tkinter for the overlay. It checks free space through the operating system and reads quota data through your existing CLI sessions (plus Claude Desktop's local usage history fallback on Windows). No separate PSB account is required. Appearance and position settings are stored locally in `~/.config/portable-status-bar.json`.

- [`status_bar.py`](status_bar.py) contains the overlay, quota readers, and reset clocks.
- [`claude_status.py`](claude_status.py) saves Claude Code CLI `statusLine` quota snapshots for PSB.
- [`packaging/PSB.iss`](packaging/PSB.iss) defines the Windows installer and Start menu shortcut.

## FAQ

### How do I track Claude, Codex, and Antigravity 5h/7d limits on Windows?
Install `PSB-Setup.exe` from [Releases](https://github.com/Swotboysandy/PSB/releases/latest) (or run `python status_bar.py`). PSB automatically reads your existing signed-in **Codex CLI**, **Antigravity CLI (`agy`)**, and **Claude Code / Claude Desktop** local usage data and displays remaining quota percentages with reset countdown rings.

### Does PSB require API keys, cookies, or a separate account?
No. PSB runs locally with Python and Tkinter, reads only your existing local CLI outputs or cache files, and stores only layout/position preferences in `~/.config/portable-status-bar.json`.

### How does Claude usage tracking work with Claude Desktop vs Claude Code CLI?
- **Claude Code CLI**: Configure `claude_status.py` as your `statusLine` command in `~/.claude/settings.json` for live `5h` and `7d` windows with reset countdowns.
- **Claude Desktop (Windows)**: Because Claude Desktop does not run the CLI `statusLine` hook, PSB automatically falls back to the latest snapshot in `%LOCALAPPDATA%\Claude-Data\claude_*\plan-usage-history.json` (showing `5h` if less than 5 hours old and `7d` if less than 7 days old).

### Can I move PSB anywhere on my screen?
Yes. Drag PSB to drop it anywhere — it remembers your exact coordinates. If it ever gets in your way, shake your mouse rapidly over it and it will dodge to another corner automatically.

## Contribute

- [Open an issue](https://github.com/Swotboysandy/PSB/issues/new) to report a bug or suggest a feature. For bugs, include your OS, Python version, steps to reproduce, and what you expected. Remove credentials from any logs or screenshots.
- [Fork the repo](https://github.com/Swotboysandy/PSB/fork), create a branch, and commit your changes. Run the check below, then [open a pull request](https://github.com/Swotboysandy/PSB/compare) against `main` with a summary and test results.

```sh
python status_bar.py --verify
```

### Build the Windows installer

With PyInstaller and Inno Setup installed, run these commands from the repo root in PowerShell. The installer is written to `dist/PSB-Setup.exe`.

```powershell
python -m PyInstaller --noconfirm --onefile --windowed --name PSB --icon icons/psb-app.ico --add-data 'icons;icons' status_bar.py
ISCC.exe packaging/PSB.iss
```
