# PSB · Portable Status Bar

<img src="icons/psb-app.png" alt="PSB icon" width="64" height="64">

A compact desktop overlay for free disk space and your Codex and Antigravity quotas.

**If PSB is useful to you, please [star the repo](https://github.com/Swotboysandy/PSB).**

![Windows desktop illustration showing PSB tucked above the taskbar in the bottom-right corner](docs/desktop.svg)

*Fictional desktop with example drives and AI agents. PSB can snap to any screen corner.*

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

## Quick start

**Windows** · Download `PSB-Setup.exe` from [GitHub Releases](https://github.com/Swotboysandy/PSB/releases/latest), run the installer, then open **Portable Status Bar** from Start. The installer includes Python and Tkinter.

**Run from source** · Download or clone the repository and run this command with Python 3 and Tkinter.

```sh
python status_bar.py
```

On macOS, use `python3` if that’s how Python is installed. PSB has been tested on Windows. The macOS version has yet to be tested on a Mac.

## Use the bar

| Control | What it does |
| --- | --- |
| Drive labels | Show free space in GiB. |
| Quota labels | Show the quota window and percentage remaining. |
| Clock rings | Hover over a ring or percentage for the live reset countdown. |
| Drag to move | Drag the bar to the nearest screen corner. |
| Layout · − · + | Switch between horizontal, stacked, and vertical layouts or adjust the size. |

Quota readings use your existing Codex CLI and Antigravity CLI (`agy`) sign-ins.

PSB monitors agent usage. Open the agent itself to chat or run coding tasks.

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
