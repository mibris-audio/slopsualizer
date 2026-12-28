# slopsualizer

Little visualizer tool experiment for music videos. *at the very least AI-assisted! :(*

A minimalist, customizable live music visualizer written in Python (pygame + numpy). It renders visualization modules into a configurable grid inside a borderless window — no HUD — so the output can be screen-recorded directly into a music video.

## Install

```bash
pip install -r requirements.txt
```

`sounddevice` also needs the system PortAudio library (e.g. `sudo apt-get install libportaudio2` on Debian/Ubuntu, or `brew install portaudio` on macOS). Everything runs fully offline once installed.

## Run

```bash
python -m slopsualizer --audio path/to/song.mp3
python -m slopsualizer --input mic
python -m slopsualizer --audio song.wav --config myconfig.json --title "My Song"
python -m slopsualizer --audio song.mp3 --loop          # loop the file
python -m slopsualizer --list-devices                  # show audio devices
python -m slopsualizer --input mic --device 2          # pick a specific device
python -m slopsualizer --configure                     # open the config GUI
```

Press `ESC` or `Q` to quit.

## Config GUI

`python -m slopsualizer --configure` opens an editor window with a live animated preview of your layout. Edit the window/grid, theme and corner style, all theme colors, background image, fonts, and each module (position, colors, options, enable/disable, add/remove). `Save` writes the JSON config, `Run` saves and launches the visualizer immediately with the audio arguments you passed on the command line.

## Layout

Modules are placed on a grid (`grid.cols` x `grid.rows`) via each module's `cell` entry (`col`, `row`, `col_span`, `row_span`). The default layout:

- **Oscilloscope** — left half, full height
- **Title** (song name) — top right, custom font from `assets/fonts`
- **Spectrogram** — bottom right

## Customization

Copy `config.default.json` to `config.json` and edit:

- `theme`: one of `neon-dark`, `paper-light`, `mono-sharp`, `soft-circle` — controls colors and the corner language (`squircle`, `circle`, `sharp`). Override any theme field via `theme_overrides`.
- `background_image`: path to an image drawn behind the modules (empty = solid theme background).
- Per-module `color` / `color2`: any hex color, or the theme tokens `accent`, `accent2`, `text`, `panel`.
- `fonts_dir`: drop `.ttf`/`.otf` files here; the first one is used for the title module (or set `theme_overrides.font` to a file name).
- Add more modules by appending entries to `modules` and giving them a free grid cell.
