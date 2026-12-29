# slopsualizer

A minimalist, customizable live music visualizer for music videos, written in Python (pygame-ce + numpy). It renders visualization modules into a configurable grid inside a borderless window — no HUD — so the output can be screen-recorded directly. Everything runs fully offline.

![Default preset](docs/demo/default_preset.png)

The default preset: a centered **Slopsualizer** echo text surrounded by a waveform scope, EQ bars, the file-name display (shows `demo.wav`), VU meter, spectrogram, BPM display (**112 BPM** by default) and a beat pulse. Default audio source is **file playback of the bundled `assets/audio/demo.wav`**.

## Themes

20 color themes, each with its own panel opacity and — where fitting — a bundled font and shape preset (squircle, circle, sharp, hexagon, triangle, diamond, star): neon-dark, paper-light, mono-sharp, soft-circle, sunset, ocean, amber-retro, forest, rose, **terminal-green** (VT323, sharp, 32x18), **candy-pop** (Bangers, circles), **blueprint** (hexagons), **ember**, **grape-soda** (hexagons), **paper-mono** (DejaVu Sans Mono, sharp), **cyber-yellow** (Press Start 2P, sharp), **mint-paper** (circles), **nord** (DotGothic16), **mono-invert** (Major Mono Display, diamonds), **ultraviolet** (Silkscreen, sharp). All themes are contrast-checked for readable text; the settings/module dialogues derive their surfaces from the active theme. Every theme also ships its own **default module preset** (reset via settings > Reset modules; layouts are adapted to the fixed 16:9 grid); the neon-dark preset is the classic Slopsualizer layout. The grid is fixed at 16:9 (adjustable 16x9-48x27 in settings).

Demo renders (generated with `scripts/render_demos.py` from the bundled demo track):

![default neon-dark preset](docs/demo/default_preset.png)
![terminal-green](docs/demo/terminal-green.png)
![candy-pop](docs/demo/candy-pop.png)
![blueprint](docs/demo/blueprint.png)
![paper-mono](docs/demo/paper-mono.png)
![ultraviolet](docs/demo/ultraviolet.png)

## Running

The visualizer starts **paused** — press play (or space) to start the music. The title module shows the current input live: file name in file mode, "system output" / "microphone" for the live inputs.

- Double-click **`scripts/run.bat`** (Windows) or **`scripts/run.sh`** — the launcher starts the visualizer **without a console window** (`pythonw`); all terminal output of the last session is kept in **`logs/last_session.log`** for troubleshooting.

## Quick start (no terminal needed)

1. Install Python 3.10+ from [python.org](https://www.python.org/downloads/) (on Windows, tick **"Add Python to PATH"** during install).
2. Download this project (green **Code** button → **Download ZIP**, or `git clone https://github.com/mibris-audio/slopsualizer.git`).
3. Double-click `scripts/install.bat` (Windows) or run `scripts/install.sh` (macOS/Linux) once.
4. Double-click `scripts/run.bat` / `scripts/run.sh` to start. `configure.bat` / `configure.sh` open the config GUI instead.

## Install (terminal)

```bash
pip install -r requirements.txt        # Windows
python3 -m pip install -r requirements.txt   # macOS/Linux
```

Linux additionally needs the system PortAudio package: `sudo apt-get install libportaudio2` (Debian/Ubuntu), `sudo dnf install portaudio` (Fedora), `sudo pacman -S portaudio` (Arch). On Windows and macOS it is bundled with the `sounddevice` wheel — nothing extra needed.

## Run

```bash
python -m slopsualizer                  # uses the audio source saved in your config
python -m slopsualizer --config my.json  # custom config file
python -m slopsualizer --configure      # config GUI instead of the visualizer
```

Press `ESC` or `Q` to quit.

## Audio sources

Chosen live in the settings popup (top-right **gear** → audio source) or in `--configure`; switching applies at runtime:

- **`system`** (default) — captures what your computer plays. Windows: automatic via WASAPI loopback (uses your default playback device, so set your audio interface as the Windows default output, or pick its loopback in the device dropdown). macOS: install [BlackHole](https://existential.audio/blackhole/) once and select it. Linux: select the PulseAudio/PipeWire "Monitor" source. Falls back to the mic with printed instructions if none is found.
- **`mic`** — live microphone input.
- **`file`** (the default — the bundled **`assets/audio/demo.wav`** demo track is selected out of the box) — plays an audio file; pick it from the **audio folder dropdown** in settings (defaults to **`assets/audio/`** — drop your files there), with a loop toggle and a **countdown** option (right-click the pause button for a 0/5/10/15 s picker; a big 3-2-1 overlay counts down before a file starts playing).

## Modules

Right-click a module to open its settings; hover shows a **+** duplicate button (copies the module with all its settings onto the nearest free cell) and a red **x** delete button. Drag modules from the bottom shelf onto the grid (the shelf (max 25% of the window height, with a clearly outlined **search bar**) scrolls, and groups modules into **categories** — Scopes, Spectrum & EQ, 3D, Beat & BPM, Text, Song & Clock, Utility; the shelf and its items fade out while you drag a module). Hovering a module outlines it in the accent color. 45 modules: **Waveform scope**, **Spectrogram history**, **Song title (file name)**, **Custom text** (BPM-bound effects: pulse / gradient / blink), **EQ bars**, **Spectrum curve**, **Spectrum markers**, **Waveform markers**, **Mirrored scope**, **Radial EQ**, **Dot matrix EQ**, **VU meter**, **Filled scope**, **Spectrum area**, **Waterfall**, **Peak-hold bars**, **Wave history**, **Bass orb**, **BPM (tap / +/-)** (hover for TAP-in-rhythm plus manual −/+ buttons), **Beat blink**, **Beat pulse**, **Beat spinner**, **Beat ring**, **Double ring**, **Orbiting dot**, **Beat flash**, **Metronome**, **Beat dots**, **Bar progress**, **Spinning cross**, **Bouncing shape**, **Strobe flash**, **Scrolling text**, **Wave text**, **Echo text**, **3D EQ bars** (extruded shaded spectrum bars), **3D spectrum ring** (spectrum dots on a slowly rotating ring), **Spinning 3D shape** (rotating wireframe cube/pyramid/octahedron, BPM-synced), **Reactive 3D shape** (a 3D shape — sphere point-cloud or wireframe — whose vertices bulge with the spectrum and pulse on every beat), **Image** (user image; path in popup or drag-and-drop onto it; cover/contain/stretch), **Song progress** (playback bar), **Song timer** (`m:ss/m:ss` text), **Song timer (dots)** (dot-matrix, elapsed only), **Clock (text)** and **Clock (dots)** (wall clock, text / dot-matrix), **Separator line** (static gradient line, horizontal/vertical, transparent panel by default), **Empty panel** (panel only, 100% opacity). All beat-flavored modules follow the global BPM and freeze when paused. Every module has a **panel shape** option (theme default, or any shape incl. cube) independent of the global shape theme; non-text modules (except the separator, which is sized by the grid alone) have a **scale slider** (0.4-1.0, snaps to 0.05) and automatically inset their content so it stays inside the panel shape. Text modules have **alignment** options (left/center/right, default center) and **auto-scale their font** to fit the module box (manual font size stays as the maximum). Reset modules in settings restores the **current theme's** preset layout.

Per-module popup (hover a module → small button at its top-right): colors, all type-specific options, bold/italic and font size on text modules, **panel alpha** (box transparency), **shape** (theme / squircle / circle / sharp) on shape modules, remove.

## Live editing

The display stays clean until you hover:

- **Bottom shelf** — `+ modules` tab, scrollable with the mouse wheel, drag onto grid cells; drag modules between cells; dragging any of the four corners (larger 24 px grab area, triangle markers on all four corners) resizes with a live `cols × rows` preview; overlapping moves are refused with a red pulse.
- **Top-right cluster** (hover-revealed, grouped as *playback* | *edit* | *window*) — stop (rewinds a file to 0:00; keeps everything **paused** if paused, restarts the beat clock at 0 and resets all module state so play starts fresh and in sync), pause/play (freezes **everything**: beat clock for all BPM modules *and* the audio stream itself; **right-click it for the 0/5/10/15 s countdown picker**), loop toggle for audio files (off by default), **C** (clear all modules), gear (settings — including a **Reset modules** button that restores the default preset), minimize, X (quit). Moving the mouse over the canvas glows the grid cell under the cursor. Files can be **drag-and-dropped** onto the window (a status line confirms what was imported): audio files become the file source, images become the background (or the hovered Image module), fonts are copied into `assets/fonts/`. In settings, **Open in explorer** opens the chosen audio folder in your OS file manager and **Refresh** re-scans it after you added files (assets live in **`assets/audio/`** and **`assets/images/`**); the config GUI accepts drops too (audio / background).
- **Top-right** — gear (settings) and X (quit).
- **Window** — borderless (default): drag the top strip to move, the bottom-right corner to resize. Settings also allow fullscreen, a movable windowed mode, and a resolution picker (1920×1080 default on a 16×9 grid, so cells are square).
- **Settings popup** — audio source + file browser + device + loop, **sensitivity** slider for spectrum modules (log-spaced frequency bins, so mids/highs react as much as the low end), window mode, resolution, grid size, theme, theme colors, fonts folder, background image, and color overrides with precedence **Main > All Modules > module-specific > theme**. **Save config** writes the JSON.

## Config GUI

`python -m slopsualizer --configure` opens an editor with a live animated preview: window/grid, audio, color theme and shape theme, colors, background image, fonts, and full module editing. `Save` writes the config, `Run` launches the visualizer.

## Fonts

Drop `.ttf`/`.otf` files into **`assets/fonts/`** (path editable in config and settings); pick the module font in settings via the **module font** dropdown (default: DejaVu Sans Mono; VT323 / Press Start 2P / Bangers included) or pin it via `theme_overrides.font`. Bundled free fonts (SIL OFL, see the `*-OFL.txt` files): **DejaVu Sans Mono** (UI text, 4 styles), **VT323**, **Press Start 2P**, **Bangers**, **Silkscreen**, **DotGothic16**, **Major Mono Display** — usable per theme or per text module.

## Config file reference

Copy `config.default.json` to `config.json` and edit:

- `theme`: color preset — `neon-dark` (default, purple accent), `paper-light`, `mono-sharp`, `soft-circle`, `sunset`, `ocean`, `amber-retro`, `forest`, `rose`; override single fields via `theme_overrides`.
- `shape_theme`: the shape language, independent of colors — `squircle` (default), `circle`, `sharp`, `hexagon`, `triangle`.
- `window` (fps defaults to 120, capped at 120) / `window_mode` / `grid` (cols, rows, gap, margin) / `sensitivity` / `auto_fit`.
- `audio`: `mode` (`system` / `mic` / `file`), `path`, `loop`, `device` / `device_name`.
- `background_image`, `fonts_dir`, `overrides` (`main`, `all_modules`).
- `modules`: list of `{ "type", "cell": {col, row, col_span, row_span}, ...options }`.

## Troubleshooting

- `SoundcardRuntimeWarning: data discontinuity in recording` (Windows): harmless dropped audio block; rare, usually means heavy system load.
- No desktop audio detected: see the per-OS notes under **Audio sources**.
