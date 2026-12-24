# PSB · Portable Status Bar

<img src="icons/psb-app.png" alt="PSB icon" width="64" height="64">

Portable Status Bar (PSB) is an always-on-top Windows desktop widget for monitoring Codex, Claude, and Google Antigravity usage limits. It shows your remaining AI coding quota, countdowns to rate-limit resets, and free disk space anywhere on your screen.

**If PSB is useful to you, please [star the repo](https://github.com/Swotboysandy/PSB).**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/hero-dark.png">
  <img src="docs/screenshots/hero-light.png" alt="PSB above Claude token totals, Antigravity quota forecasts and a low-quota alert" width="100%">
</picture><br>
These screenshots use sample data.

## Screenshots

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/bar-dark.png">
  <img src="docs/screenshots/bar-light.png" alt="Single row showing free space on C: and D:, Codex quota, Claude tokens, Antigravity limits and Copilot quota" width="100%">
</picture><br>
Disk space and AI usage in one row.

<table>
<tr>
<td width="50%" valign="top">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/claude-tokens-dark.png">
  <img src="docs/screenshots/claude-tokens-light.png" alt="Claude Code used 3.6M tokens in five hours and 43.6M in seven days, with input, output and cache counts" width="440">
</picture><br>
Claude token usage by category.
</td>
<td width="50%" valign="top">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/usage-forecast-dark.png">
  <img src="docs/screenshots/usage-forecast-light.png" alt="Antigravity charts predict the five-hour quota will run out before reset and the seven-day quota will last" width="409">
</picture><br>
Antigravity forecasts for both quota windows.
</td>
</tr>
</table>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/alert-dark.png">
  <img src="docs/screenshots/alert-light.png" alt="Antigravity alert showing 19% of the five-hour quota left and 1 hour 12 minutes until reset" width="320">
</picture><br>
A warning when quota drops below 20%.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/layout-stacked-dark.png">
  <img src="docs/screenshots/layout-stacked-light.png" alt="Stacked PSB layout with four AI providers above the drives and controls" width="858">
</picture><br>
Stacked layout with separate rows for usage, drives and controls.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/layout-vertical-dark.png">
  <img src="docs/screenshots/layout-vertical-light.png" alt="Vertical PSB layout with C: and D: above Codex, Claude, Antigravity and Copilot, followed by controls" width="269">
</picture><br>
Vertical layout for narrow spaces.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/settings-dark.png">
  <img src="docs/screenshots/settings-light.png" alt="PSB Pro settings with quota and reset alerts enabled, sound off, Copilot visible and Windows startup off" width="870">
</picture><br>
Settings for Claude, alerts, Copilot and startup.

## What PSB shows

| Feature | Details |
| --- | --- |
| Drive space | Free storage in GiB on each of your PC’s fixed drives. USB sticks and network drives aren’t shown. |
| Codex quota | Remaining allowance and reset times from the signed-in Codex CLI. |
| Claude quota | Live 5h and 7d allowance with reset times from your claude.ai session key (**Pro**, set in ⚙ Settings) or a signed-in Claude Code CLI. Without either, PSB shows Claude Desktop's saved reading while it is under 15 minutes old, then the tokens you used in the last 5 hours and 7 days, counted from Claude Code's logs on this PC. That needs no key or sign-in, and doesn't include chats on claude.ai. |
| GitHub Copilot | Monthly premium-request allowance from the signed-in GitHub CLI (`gh`). **Pro** |
| Antigravity quota | Remaining allowance and reset times from the signed-in Antigravity CLI (`agy`). |
| Reset clocks | Hover over a quota percentage or its clock ring to see the time until that window resets. |
| Alerts | A popup (with an optional sound) when any quota drops below 20% and 10%, and when a limit resets. **Pro** |
| Usage graph & forecast | Click any AI tile to see usage over the current window and when you'll run out at your current pace. **Pro** |
| Light & dark | Follows your Windows light/dark mode, or pick one under **Layout → Theme**. |
| Layout & placement | Choose a single row (ideal along the top of the screen), a stacked layout, or a vertical column. Drag PSB anywhere on screen, use **−** or **+** to resize, or shake the mouse over it rapidly to send it fleeing to another corner. PSB remembers these preferences. |

The quota percentage is the **allowance remaining**. Labels such as `5h` and `7d` identify the window. The hover countdown shows the **time remaining until reset**.

## PSB Pro

PSB is free to use for drive space and Codex, Claude and Antigravity quotas. **PSB Pro** adds live Claude usage, alerts, usage graphs with run-out forecasts, and Copilot tracking. Every install starts with a **14-day free trial** of Pro. To keep Pro, buy a license at [psb-license.vercel.app](https://psb-license.vercel.app) and paste the key into **⚙ Settings → PSB Pro → Activate**. Keys are checked offline.

## Quick start

**Windows** · Download `PSB-Setup.exe` from [GitHub Releases](https://github.com/Swotboysandy/PSB/releases/latest), run the installer, then open **Portable Status Bar** from Start. The installer includes Python and Tkinter.

**Run from source** · The source here is still version 0.1.0, without the new design or Pro features. Download or clone the repository and run this command with Python 3 and Tkinter.

```sh
python status_bar.py
```

On macOS, use `python3` if that’s how Python is installed. PSB has been tested on Windows. The macOS version has yet to be tested on a Mac.

For live quotas, install and sign in to the CLI for each provider you want to track. Open the agent itself to chat or run coding tasks.

## How it works

PSB uses Python, Tkinter and Pillow for the overlay. It checks free space through the operating system and reads quota data through your existing CLI sessions (plus Claude Desktop's local usage history fallback on Windows). No separate PSB account is required. Appearance and position settings are stored locally in `~/.config/portable-status-bar.json`.

- [`status_bar.py`](status_bar.py) contains the overlay, quota readers, and reset clocks.
- [`claude_status.py`](claude_status.py) saves Claude Code CLI `statusLine` quota snapshots for PSB.
- [`packaging/PSB.iss`](packaging/PSB.iss) defines the Windows installer and Start menu shortcut.

## FAQ

### How do I track Claude, Codex, and Antigravity 5h/7d limits on Windows?
Install `PSB-Setup.exe` from [Releases](https://github.com/Swotboysandy/PSB/releases/latest) (or run `python status_bar.py`). PSB automatically reads your existing signed-in **Codex CLI**, **Antigravity CLI (`agy`)**, and **Claude Code / Claude Desktop** local usage data and displays remaining quota percentages with reset countdown rings.

### Does PSB require API keys, cookies, or a separate account?
No account is needed. PSB reads your existing signed-in CLIs and local files. The only secret it can hold is the optional claude.ai session key for live Claude usage: PSB encrypts it for your Windows user (DPAPI), stores it in `~/.config/psb-claude-session.bin`, and sends it only to claude.ai. Layout, alert and license settings live in `~/.config/portable-status-bar.json`; usage history for the graphs is in `~/.config/psb-history.json`.

### How does Claude usage tracking work with Claude Desktop vs Claude Code CLI?
- **claude.ai session key (Pro, recommended)**: In ⚙ Settings, paste the `sessionKey` cookie from claude.ai (F12 → Application → Cookies). PSB then shows your live 5h and 7d limits with reset times. Click **Save & test** to check it.
- **Claude Code CLI**: Configure `claude_status.py` as your `statusLine` command in `~/.claude/settings.json` for live `5h` and `7d` windows with reset countdowns.
- **Claude Desktop (Windows)**: Because Claude Desktop does not run the CLI `statusLine` hook, PSB falls back to the latest snapshot in `%LOCALAPPDATA%\Claude-Data\claude_*\plan-usage-history.json` while it is under 15 minutes old. Claude Desktop only saves these now and then, so older ones are hidden instead of being shown as your current quota.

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
