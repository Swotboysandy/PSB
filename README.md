# PSB · Portable Status Bar

A compact desktop overlay for free disk space and your Codex and Antigravity quotas.

**If PSB is useful to you, please [star the repo](https://github.com/Swotboysandy/PSB).**

![Windows desktop illustration showing PSB tucked above the taskbar in the bottom-right corner](docs/desktop.svg)

*Illustrated desktop with sample values. PSB can snap to any screen corner.*

<details>
<summary>See the controls up close or view the text preview</summary>

![Close-up of PSB with drive space, quota clock rings, and a reset tooltip](docs/preview.svg)

```text
                                      +-----------------------------+
                                      | C: 21.4 GiB  F: 8.3 GiB    |
                                      | Codex       5h 82%   7d  9% |
                                      | Antigravity 5h 74%   7d 51% |
                                      | Drag       Layout    -   +  |
                                      +-----------------------------+
----------------------------------------------------------------------
 [Start] [Search]                                           17:38
```

</details>

## Quick start

Download or clone the repository. From its folder, run the app with Python 3 and Tkinter.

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

Quota readings use your existing Codex CLI and Antigravity CLI (`agy`) sign-ins. A provider can show **Unavailable** if PSB cannot get a reading. Claude is currently a placeholder.

## Contribute

- [Open an issue](https://github.com/Swotboysandy/PSB/issues/new) to report a bug or suggest a feature. For bugs, include your OS, Python version, steps to reproduce, and what you expected. Remove credentials from any logs or screenshots.
- [Fork the repo](https://github.com/Swotboysandy/PSB/fork), create a branch, and commit your changes. Run the check below, then [open a pull request](https://github.com/Swotboysandy/PSB/compare) against `main` with a summary and test results.

```sh
python status_bar.py --verify
```
