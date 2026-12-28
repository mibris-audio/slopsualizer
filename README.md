# slopsualizer

Little visualizer tool experiment for music videos. *at the very least AI-assisted! :(*

A minimalist, customizable live music visualizer written in Python (pygame + numpy). It renders visualization modules into a configurable grid inside a borderless window — no HUD — so the output can be screen-recorded directly into a music video.

## Install

### For experienced users

```bash
pip install -r requirements.txt
```

The project uses **pygame-ce** (community edition) instead of classic `pygame`: it is a drop-in replacement (`import pygame` unchanged) but publishes prebuilt wheels for the latest Python versions, so `pip install` never tries to compile from source. If you previously installed classic `pygame`, remove it first to avoid conflicts: `pip uninstall pygame`.

PortAudio ships inside the `sounddevice` wheel on **Windows and macOS**, so nothing else is needed there. On **Linux** install the system package first: `sudo apt-get install libportaudio2` (Debian/Ubuntu), `sudo dnf install portaudio` (Fedora), `sudo pacman -S portaudio` (Arch), or `brew install portaudio` (macOS with Homebrew). Everything runs fully offline once installed.

### Step-by-step for beginners

The only system requirement is **Python 3.10 or newer**. PortAudio itself is **fully compatible with Windows** — on Windows and macOS it is bundled automatically with the `sounddevice` package, so you do not need to install anything else. On Linux you need one extra system package (see below).

**1. Install Python**

- **Windows:** Download the latest Python 3 installer from [python.org/downloads](https://www.python.org/downloads/) and run it. **Important:** tick the checkbox *"Add Python to PATH"* on the first screen of the installer, then click *"Install Now"*. To check it worked, open *Command Prompt* (press `Win`, type `cmd`, press Enter) and run:
  ```
  python --version
  ```
  It should print something like `Python 3.12.x`.
- **macOS:** Download the installer from [python.org/downloads/macos](https://www.python.org/downloads/macos/) and run it. To check, open *Terminal* and run `python3 --version`.
- **Linux (Debian/Ubuntu):** Python 3 is usually preinstalled; check with `python3 --version`. If missing: `sudo apt-get install python3 python3-pip`.

**2. Download the project**

Click the green **<> Code** button on the GitHub page and choose **Download ZIP**, then unzip it. Or, if you have git installed, run:

```
git clone https://github.com/mibris-audio/slopsualizer.git
```

Open a terminal/command prompt **inside the unzipped `slopsualizer` folder** (on Windows: right-click the folder while holding `Shift` and choose *"Open in Terminal"*; on macOS: right-click the folder and choose *"Services > New Terminal at Folder"*).

**3. Install the Python libraries**

In that folder, run:

- Windows: `pip install -r requirements.txt`
- macOS/Linux: `python3 -m pip install -r requirements.txt`

This installs `pygame-ce` (the maintained fork of pygame) — no compilation needed on any current Python version. If an old classic `pygame` is already installed on your machine, remove it first (`pip uninstall pygame`) so the two don't conflict.

**4. Linux only: install PortAudio**

```
sudo apt-get install libportaudio2      # Debian/Ubuntu
sudo dnf install portaudio               # Fedora
sudo pacman -S portaudio                 # Arch
```

(On Windows and macOS this step is **not needed** — the library is already included.)

**5. Install & run — no terminal needed**

All launcher scripts live in the **`scripts/`** folder:

- **Windows:** double-click `scripts\install.bat` once, then `scripts\run.bat` (or `configure.bat` for the config GUI)
- **macOS/Linux:** run `scripts/install.sh` once (or `chmod +x scripts/*.sh` if needed), then double-click `scripts/run.sh` (or `configure.sh`)

Or from a terminal, if you prefer:

```
python -m slopsualizer                 # Windows
python3 -m slopsualizer                # macOS/Linux
```

Everything runs fully offline once installed.

## Run

```bash
python -m slopsualizer                 # run with the audio source from your config
python -m slopsualizer --config myconfig.json
python -m slopsualizer --configure     # open the config GUI instead
```

That's all — the audio source is no longer a command-line option. Pick it in the running program: hover the top-right **gear** → settings popup → **audio source** (`system` / `mic` / `file`), with a *Browse files...* submenu that lists audio files in a folder, plus loop and device pickers. Switching applies **live at runtime** (the current source is stopped and the new one starts immediately). The same Audio section exists in `--configure`. Press `ESC` or `Q` to quit.

### Desktop audio (system sound)

`system` is the default source and captures what your computer plays:

- **Windows:** automatic via the `soundcard` package's WASAPI loopback support (installed with `requirements.txt`) — no extra software needed. It follows your default playback device, so if you use an audio interface, make sure it is the Windows default output; you can also pick a specific loopback device in the device dropdown.
- **macOS:** install [BlackHole](https://existential.audio/blackhole/) (free) once, then pick it in the device dropdown.
- **Linux:** use the PulseAudio/PipeWire monitor source (e.g. the "Monitor of …" input) as the device.

If no loopback device is available, the program prints instructions and falls back to the microphone.

**Troubleshooting:** on Windows you may see `SoundcardRuntimeWarning: data discontinuity in recording` in the terminal. It is harmless (a dropped audio block) and does not affect the visuals; reading in larger chunks (done by default) makes it rare. If it persists, it usually means the machine is under heavy load — close other audio apps.

## Config GUI

`python -m slopsualizer --configure` opens an editor window with a live animated preview of your layout. Edit the window/grid, theme and corner style, all theme colors, background image, fonts, and each module (position, colors, options, enable/disable, add/remove). `Save` writes the JSON config, `Run` saves and launches the visualizer immediately with the audio arguments you passed on the command line.

## Layout

Modules are placed on a grid (`grid.cols` x `grid.rows`) via each module's `cell` entry (`col`, `row`, `col_span`, `row_span`). The default layout:

- **Oscilloscope** — left half, full height
- **Title** (song name) — top right, custom font from `assets/fonts`
- **Spectrogram** — bottom right

## Fonts

Drop `.ttf`/`.otf` files into **`assets/fonts/`** (that path is editable in the config and in the in-app settings). The first font found there is used for text modules. A free monospace font (DejaVu Sans Mono, permissive Bitstream Vera license — see `assets/fonts/DejaVu-FONT-LICENSE.txt`) is bundled and used for all UI text. Title and BPM modules have `bold` and `italic` options.

## Modules

Available module types (shelf names): **Waveform scope**, **Spectrogram history**, **Song title**, **Custom text** (BPM-bound effects: pulse / gradient / blink), **EQ bars**, **Spectrum curve**, **Spectrum markers** (invisible spectrum line with theme-shaped markers riding it), **Waveform markers**, **Mirrored scope**, **Radial EQ**, **Dot matrix EQ**, **VU meter**, **BPM display**, **BPM tapper** (hover it and click TAP in rhythm to set the BPM), **Beat blink**, **Beat pulse**, **Beat spinner**, **Beat ring**, **Orbiting dot** — the beat-flavored ones are driven by the BPM. The dot matrix normalizes each column against its own recent peak, so it stays lively even with quiet audio.

Every module popup has a **panel alpha** slider (background box transparency). Shape modules (bars, dots, blink, pulse, spin, VU, orbit, matrix) have a **shape** dropdown — `theme` (default, follows the active theme), `squircle`, `circle`, or `sharp`.

## Live editing in the running visualizer

The display stays completely clean (no HUD) until you hover:

- **Bottom shelf** — hover the bottom edge to reveal the `+ modules` tab; click it to unfold a scrollable shelf with every module type (mouse wheel scrolls it; an `x` button or the tab closes it). Drag a module from the shelf onto a grid cell to place it there. Drag existing modules between cells to rearrange.
- **Pause/play** — hover the top-left corner for a pause button that freezes the beat clock for all BPM-bound modules (BPM display, tapper, beat blink/pulse/spinner/ring, orbit, text effects).
- **Moving the window** — in borderless mode, drag the top strip of the window to move it; drag the bottom-right corner to resize it.
- **Per-module edit** — hover a module to reveal a small button at its top-right; click it for that module's colors, options, bold/italic, remove.
- **Resizing & moving** — hover a module's bottom-right corner for a triangle indicator (like the window-resize corner), then drag for a live size preview (ghost outline with the target `cols x rows`); drag the module body to move it. Moves that would overlap another module are **refused** — the module stays put and pulses red once ("refuse overlapping moves" toggle in settings; new modules dropped on an occupied cell go to the nearest free cell). Grid columns/rows are adjustable in the settings popup. The default window is 1920×1080 on a 16×9 grid, so grid cells (and the default modules) come out square; pick another resolution in the settings popup (1280×720 … 3840×2160). Dragging shows a live preview of the target cell, and dropped/moved modules settle with a small gravity-style animation.
- **Shelf** — module buttons size themselves to their labels and wrap into rows.
- **Settings (gear)** — hover the top-right corner for the gear button. Popup includes audio source + file browser, **sensitivity** slider (scales all spectrum-based modules — raise it if bars/spectrogram look flat), **window mode** (borderless / fullscreen / movable windowed, applied live), fonts folder, background image path, theme, grid size, and color overrides. Override precedence: **Main (whole program) > All Modules > module-specific > theme** — Main and All Modules overwrite any per-module color picks.
- **BPM module** — shows `123BPM`; hover it to reveal `+`/`-` buttons (20–300 BPM), live at runtime.

`ESC` closes popups, then quits. Hover the top-right corner for the gear (settings) and an **X button** that terminates the program. In borderless mode the window itself can be resized by dragging its bottom-right corner; in `windowed` mode the OS window is freely resizable. Settings has a **Save config** button that writes the JSON config.

## Customization

Copy `config.default.json` to `config.json` and edit:

- `theme`: one of `neon-dark` (default accent is purple), `paper-light`, `mono-sharp`, `soft-circle` — controls colors and the corner language (`squircle`, `circle`, `sharp`). Override any theme field via `theme_overrides`.
- `window_mode`: `borderless` (default, best for screen recording), `fullscreen`, or `windowed` (movable/resizable OS window). Also switchable live in the settings popup.
- `sensitivity`: gain applied to all spectrum-based modules (default 4.0).
- `background_image`: path to an image drawn behind the modules (empty = solid theme background).
- Per-module `color` / `color2`: any hex color, or the theme tokens `accent`, `accent2`, `text`, `panel`.
- `fonts_dir`: drop `.ttf`/`.otf` files here; the first one is used for the title module (or set `theme_overrides.font` to a file name).
- Add more modules by appending entries to `modules` and giving them a free grid cell.
