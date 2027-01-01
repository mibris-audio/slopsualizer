# slopsualizer

A minimalist, customizable **live music visualizer** for music videos, written in Python (pygame-ce + numpy). It renders visualization modules into a grid inside a clean, HUD-free window, so you can screen-record the output directly. Everything runs **fully offline**.

![Default preset](docs/demo/default_preset.png)

## Contents

- [Quick start](#quick-start)
- [Running from a terminal](#running-from-a-terminal)
- [Controls](#controls)
- [Audio sources](#audio-sources)
- [Modules](#modules)
- [Themes, fonts & shapes](#themes-fonts--shapes)
- [Settings popup](#settings-popup)
- [Config file](#config-file)
- [Troubleshooting](#troubleshooting)

## Quick start

1. Install **Python 3.10+** from [python.org](https://www.python.org/downloads/) (on Windows tick **"Add Python to PATH"**).
2. Download this project: green **Code** button → **Download ZIP**, or `git clone https://github.com/mibris-audio/slopsualizer.git`.
3. Double-click **`scripts/install.bat`** (Windows) or run **`scripts/install.sh`** (macOS/Linux) once to install dependencies.
4. Double-click **`scripts/run.bat`** / **`scripts/run.sh`** to start the visualizer.

The program starts playing right away with **system audio** (what your computer plays) as the default input. Everything is configurable live in the program itself (no separate configurator needed).

## Running from a terminal

```bash
pip install -r requirements.txt            # Windows
python3 -m pip install -r requirements.txt # macOS/Linux

python -m slopsualizer                      # visualizer, default config
python -m slopsualizer --config my.json      # custom config file
```

Linux also needs PortAudio: `sudo apt-get install libportaudio2` (Debian/Ubuntu), `sudo dnf install portaudio` (Fedora), `sudo pacman -S portaudio` (Arch). Windows/macOS bundle it with the `sounddevice` wheel.

On Windows the launcher starts the program **without a console window** (`pythonw`); the last session's terminal output is kept in **`logs/last_session.log`** for troubleshooting. Press `ESC` or `Q` to quit.

## Controls

Everything appears only on hover, keeping the recording clean:

| Where | What |
| --- | --- |
| Top-right buttons | **stop** (rewind to 0:00, resets all module state), **pause/play** (freezes audio *and* all beat modules; **right-click** for the 0/5/10/15 s countdown — a big center-screen number counts down and **all modules stay frozen** until it ends; the countdown also **delays play** after pause/stop in file mode), **loop** toggle, **C** (clear all modules), **gear** (settings), **minimize**, **X** (quit) |
| Bottom shelf tab | **+ modules** — click to open the module shelf (max 25% of the window, searchable, categorized, scrollable); drag a module onto the grid |
| Module hover | accent **outline**, **+** duplicate button (copies the module with all settings onto the nearest free cell), red **x** delete button; **right-click** opens the module's settings |
| Module drag | drag to move (ghost previews the full module size); drag a corner triangle to resize; overlapping moves are refused with a red pulse (disable "refuse overlapping moves" in settings to allow overlap) |
| Grid | the cell under the cursor glows |
| Window | borderless by default: drag the top strip to move, the bottom-right corner to resize |
| Drag & drop | drop audio files (becomes the file source), images (background or an Image module), or `.ttf`/`.otf` fonts (copied into `assets/fonts/`) onto the window |

## Audio sources

Switch live in settings (**gear** → Audio source): **`file`** (plays an audio file — pick it from the audio-folder dropdown, drop files into `assets/audio/`), **`system`** (captures what your computer plays: Windows via WASAPI loopback, macOS via [BlackHole](https://existential.audio/blackhole/), Linux via the PulseAudio/PipeWire monitor), **`mic`** (microphone). The title module always shows the current input: the file name in file mode, **live input** for system/mic.

## Modules

45 modules in the shelf, grouped into **Scopes, Spectrum & EQ, 3D, Beat & BPM, Text, Song & Clock, Utility** — e.g. waveform scope, spectrogram, waterfall, EQ bars, spectrum curve/markers, VU meter, radial EQ, dot-matrix EQ, BPM display (tap or −/+ on hover), beat pulse/ring/spinner, scrolling/echo/wave text, 3D shapes, song progress/timer, clocks, image, separator line, empty panel, and more.

Every module's settings (right-click) include colors, type-specific options (beat modules have a **per-beat** action-count slider; the spinning 3D shape's turns-per-beat slider accepts **negative values** to spin backwards), **panel shape** (theme default or any shape), **panel alpha**, and a **scale** slider (non-text modules) that keeps content inside the panel shape. Text modules have **alignment** (left/center/right) and a per-module **font**, and auto-scale their font to fit the box. All beat modules follow the global BPM and freeze when paused.

## Themes, fonts & shapes

20 color themes (neon-dark, paper-light, rose, ocean, sunset, forest, terminal-green, candy-pop, blueprint, cyber-yellow, and more), each with its own panel opacity, optional bundled font and shape preset. Every theme also ships its own default module layout — **Reset modules** in settings restores the current theme's preset. The grid stays 16:9 (16x9 up to 48x27 in settings).

Drop `.ttf`/`.otf` files into **`assets/fonts/`**; pick a global font in settings (**module font**) or per text module. Bundled OFL fonts: DejaVu Sans Mono, VT323, Press Start 2P, Bangers, Silkscreen, DotGothic16, Major Mono Display. Shape themes: squircle, circle, sharp, hexagon, triangle, diamond, star (+ cube per module).

## Settings popup

Gear button → the menu is a single **scrollable column** (mouse wheel over it) with every section as a **collapsible submenu** (click its header; it opens with only **Audio** unfolded): **Audio** (source, file, folder + Open in explorer/Refresh, device, loop, countdown), **Playback & device** (sensitivity), **Window, grid & panels** (window mode, resolution, overlap refusal, panel alpha override), **Saved configurations** (name + Save; Load / Set default / Delete — saved states include the full module layout, theme, grid and the current BPM, but *not* the selected input method; a default one loads automatically at startup), **Theme** (color theme, shape theme, font, fonts folder, background image), **Color overrides** (main > all modules > per-theme colors).

Saved configurations live as JSON files in **`saves/`** and the default marker is `default_save` in `config.json`.

## Config file

Copy `config.default.json` to `config.json` and edit: `theme`, `shape_theme`, `window`, `window_mode`, `grid`, `audio` (mode/path/loop/device/countdown), `background_image`, `fonts_dir`, `sensitivity`, `auto_fit`, `overrides`, and `modules` (list of `{type, cell: {col,row,col_span,row_span}, ...options}`).

## Troubleshooting

- `SoundcardRuntimeWarning: data discontinuity` (Windows): harmless dropped audio block under heavy load.
- No desktop audio: see the per-OS notes under [Audio sources](#audio-sources).
- `run.bat` exits instantly: check `logs/launch_error.txt` (startup tracebacks and dependency errors are written there) and `logs/last_session.log` (session output). Run `scripts/install.bat` once first.
