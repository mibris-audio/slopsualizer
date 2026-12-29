import copy

from .theme import THEMES


def _m(mtype, col, row, cw, rh, **kw):
    spec = {"type": mtype, "cell": {"col": col, "row": row, "col_span": cw, "row_span": rh}}
    spec.update(kw)
    return spec


NEON_DARK = [
    _m("echo_text", 5, 3, 6, 3, text="Slopsualizer", color="text", color2="accent",
       font_size=72, echoes=5, bold=False, italic=False),
    _m("oscilloscope", 0, 0, 5, 5, color="accent", line_width=3),
    _m("bars", 0, 5, 5, 4, color="accent2", color2="accent", bars=24, shape="theme"),
    _m("input", 5, 0, 6, 3, color="text", font_size=44, align="center", bold=False, italic=False),
    _m("vu", 5, 6, 6, 3, color="accent", color2="accent2", shape="theme"),
    _m("spectrogram", 11, 0, 5, 5, color="accent2", color2="accent", bins=48),
    _m("bpm", 11, 5, 2, 4, color="text", font_size=40, bold=False, italic=False),
    _m("pulse", 13, 5, 3, 4, color="accent2", size=0.35, amount=0.6, decay=4.0, shape="theme"),
]

THEME_PRESETS = {
    "neon-dark": NEON_DARK,
    "paper-light": [
        _m("spectrum_line", 0, 0, 6, 4, color="accent", line_width=2, length=1.0),
        _m("bars", 0, 4, 6, 5, color="accent2", bars=32, shape="theme"),
        _m("input", 6, 0, 4, 2, color="text", font_size=30, align="center"),
        _m("separator", 6, 2, 4, 1, color="accent", color2="accent2", orientation="horizontal"),
        _m("vu", 6, 3, 4, 3, color="accent", color2="accent2", shape="theme"),
        _m("bpm", 10, 0, 6, 3, color="text", font_size=44),
        _m("spin", 10, 3, 3, 3, color="accent", size=0.4, turns_per_beat=1.0, shape="theme"),
        _m("blink", 13, 3, 3, 3, color="accent2", size=0.4, duty=0.2, shape="theme"),
        _m("label", 6, 6, 10, 3, text="slopsualizer", color="text", color2="accent",
           font_size=56, effect="gradient", bold=False)
    ],
    "mono-sharp": [
        _m("oscilloscope", 0, 0, 8, 5, color="accent", line_width=2),
        _m("mirror_scope", 8, 0, 8, 5, color="accent2", line_width=2),
        _m("input", 0, 5, 16, 2, color="text", font_size=48, align="center"),
        _m("matrix_dots", 10, 7, 6, 2, color="accent2", cols=24, rows=4, dot_size=7, shape="theme"),
        _m("bpm", 0, 7, 5, 2, color="text", font_size=32),
        _m("bars", 5, 7, 5, 2, color="accent", bars=32, shape="theme")
    ],
    "soft-circle": [
        _m("radial_bars", 5, 1, 6, 6, color="accent", bars=48, inner=0.28, outer=0.48, line_width=3),
        _m("bass_orb", 0, 0, 4, 4, color="accent2", size=0.4, shape="theme"),
        _m("orbit", 12, 0, 4, 4, color="accent", radius=0.35, turns_per_beat=1.0, trail=0.6,
           dot_size=12, shape="theme"),
        _m("input", 5, 0, 6, 1, color="text", font_size=36, align="center"),
        _m("echo_text", 4, 7, 8, 2, text="slopsualizer", color="text", color2="accent2",
           font_size=40, echoes=4),
        _m("bpm", 0, 5, 4, 4, color="text", font_size=40),
        _m("pulse", 12, 5, 4, 4, color="accent2", size=0.4, amount=0.7, decay=5.0, shape="theme"),
    ],
    "sunset": [
        _m("spectrum_area", 0, 0, 8, 4, color="accent", color2="accent2", line_width=2),
        _m("waterfall", 8, 0, 8, 5, color="accent2", color2="accent", bins=56),
        _m("label", 0, 4, 8, 2, text="sunset drive", color="text", color2="accent",
           font_size=48, effect="pulse"),
        _m("vu", 0, 6, 8, 3, color="accent2", color2="accent", shape="theme"),
        _m("input", 8, 5, 4, 2, color="text", font_size=26, align="center"),
        _m("bar_progress", 12, 5, 4, 2, color="accent", beats=4),
        _m("bpm", 8, 7, 4, 2, color="text", font_size=36),
        _m("double_ring", 12, 7, 4, 2, color="accent", spread=0.45, line_width=4)
    ],
    "ocean": [
        _m("wave_history", 0, 0, 16, 3, color="accent", line_width=2),
        _m("oscilloscope", 0, 3, 8, 4, color="accent2", line_width=3),
        _m("spectrum_dots", 8, 3, 8, 3, color="accent", dots=28, dot_size=10, shape="theme"),
        _m("input", 8, 6, 8, 2, color="text", font_size=40, align="center"),
        _m("wave_dots", 8, 8, 8, 1, color="accent2", dots=32, dot_size=8, shape="theme"),
        _m("bpm", 0, 7, 8, 2, color="text", font_size=36)
    ],
    "amber-retro": [
        _m("eq_3d", 0, 0, 10, 5, color="accent", bars=24),
        _m("marquee", 0, 5, 10, 2, text="AMBER RADIO 88.8 FM", color="text", font_size=36,
           speed=120.0),
        _m("input", 10, 0, 6, 2, color="text", font_size=30, align="center"),
        _m("vu", 10, 2, 6, 3, color="accent2", color2="accent", shape="theme"),
        _m("bpm", 10, 5, 3, 2, color="text", font_size=36),
        _m("metronome", 13, 5, 3, 2, color="accent", beats=4, swing=0.0),
        _m("bars", 0, 7, 16, 2, color="accent", color2="accent2", bars=40, shape="theme"),
    ],
    "forest": [
        _m("matrix_dots", 0, 0, 8, 5, color="accent2", cols=20, rows=10, dot_size=8, shape="theme"),
        _m("spectrogram", 8, 0, 8, 5, color="accent", color2="accent2", bins=48),
        _m("echo_text", 0, 5, 8, 4, text="forest floor", color="text", color2="accent",
           font_size=52, echoes=6),
        _m("bpm", 8, 5, 4, 4, color="text", font_size=36),
        _m("bounce", 12, 5, 4, 4, color="accent", size=0.4, lift=0.6, shape="theme")
    ],
    "rose": [
        _m("label", 4, 1, 8, 2, text="rose garden", color="text", color2="accent2",
           font_size=54, effect="gradient"),
        _m("spectrum_line", 0, 3, 7, 6, color="accent", line_width=3, length=1.0),
        _m("bars", 7, 3, 5, 6, color="accent2", color2="accent", bars=20, shape="theme"),
        _m("input", 12, 3, 4, 2, color="text", font_size=24, align="center"),
        _m("separator", 12, 5, 4, 1, color="accent", color2="accent2"),
        _m("pulse", 12, 6, 4, 3, color="accent", size=0.35, amount=0.6,
           decay=4.0, shape="theme"),
        _m("bpm", 0, 0, 4, 3, color="text", font_size=40),
    ],
    "terminal-green": [
        _m("input", 8, 1, 16, 4, color="text", font_size=90, align="center", bold=False),
        _m("oscilloscope", 0, 0, 8, 8, color="accent", line_width=2),
        _m("spectrogram", 24, 0, 8, 8, color="accent2", color2="accent", bins=64),
        _m("bars", 8, 5, 16, 4, color="accent", bars=48, shape="theme"),
        _m("bpm", 0, 8, 8, 1, color="text", font_size=36),
        _m("marquee", 8, 9, 24, 8, text="> now playing: demo.wav _", color="accent2", font_size=30, speed=200.0),
    ],
    "candy-pop": [
        _m("echo_text", 10, 2, 12, 5, text="candy", color="text", color2="accent",
           font_size=110, echoes=6),
        _m("radial_bars", 0, 0, 10, 9, color="accent", bars=36, inner=0.3, outer=0.48, line_width=4),
        _m("spin3d", 22, 0, 10, 6, color="accent2", shape3d="octahedron", size=0.4, turns_per_beat=1.0),
        _m("input", 10, 7, 12, 2, color="text", font_size=34, align="center"),
        _m("beat_dots", 0, 9, 32, 9, color="accent", beats=4, dot_size=14, shape="theme"),
        _m("bpm", 22, 6, 10, 3, color="text", font_size=48),
    ],
    "blueprint": [
        _m("oscilloscope", 0, 0, 16, 6, color="accent", line_width=2),
        _m("spectrum_dots", 16, 0, 16, 5, color="accent2", dots=32, dot_size=9, shape="theme"),
        _m("separator", 0, 6, 32, 1, color="accent", color2="accent2"),
        _m("bars", 0, 7, 16, 11, color="accent", bars=28, shape="theme"),
        _m("input", 16, 7, 16, 3, color="text", font_size=32, align="center"),
        _m("vu", 16, 10, 8, 8, color="accent2", color2="accent", shape="theme"),
        _m("bpm", 24, 10, 8, 4, color="text", font_size=34),
        _m("song_timer", 24, 14, 8, 4, color="text", font_size=34)
    ],
    "ember": [
        _m("waterfall", 0, 0, 10, 18, color="accent", color2="accent2", bins=48),
        _m("eq_3d", 10, 0, 12, 6, color="accent2", bars=20),
        _m("input", 22, 0, 10, 2, color="text", font_size=28, align="center"),
        _m("pulse", 22, 2, 10, 4, color="accent", size=0.4, amount=0.7, decay=3.0, shape="theme"),
        _m("label", 10, 6, 12, 3, text="ember", color="text", color2="accent", font_size=52,
           effect="pulse"),
        _m("bpm", 22, 6, 10, 3, color="text", font_size=36),
        _m("bars", 10, 9, 22, 3, color="accent2", bars=40, shape="theme"),
        _m("vu", 10, 12, 11, 6, color="accent", color2="accent2", shape="theme"),
        _m("song_dots", 21, 12, 11, 6, color="accent", color2="accent2", dot_size=0.8)
    ],
    "grape-soda": [
        _m("spectrum_ring", 0, 0, 8, 9, color="accent", color2="accent2", dots=36, dot_size=8),
        _m("react3d", 8, 0, 8, 6, color="accent2", shape3d="sphere", size=0.4, react=0.8),
        _m("echo_text", 16, 1, 16, 4, text="grape soda", color="text", color2="accent2",
           font_size=64, echoes=5),
        _m("input", 16, 5, 8, 2, color="text", font_size=28, align="center"),
        _m("bpm", 24, 5, 8, 2, color="text", font_size=40),
        _m("matrix_dots", 16, 7, 16, 2, color="accent", cols=32, rows=4, dot_size=6, shape="theme"),
    ],
    "paper-mono": [
        _m("song_progress", 0, 0, 16, 1, color="accent"),
        _m("input", 0, 1, 8, 2, color="text", font_size=40, align="center"),
        _m("bpm", 8, 1, 4, 2, color="text", font_size=32),
        _m("clock_text", 12, 1, 4, 2, color="text", font_size=30),
        _m("separator", 0, 3, 16, 1, color="accent", color2="accent2"),
        _m("oscilloscope", 0, 4, 8, 5, color="accent", line_width=2),
        _m("bars", 8, 4, 8, 5, color="text", bars=32, shape="theme")
    ],
    "cyber-yellow": [
        _m("spectrogram", 0, 0, 10, 18, color="accent", color2="accent2", bins=96),
        _m("oscilloscope", 10, 0, 12, 6, color="accent", line_width=2),
        _m("input", 10, 6, 12, 3, color="text", font_size=70, align="center"),
        _m("bpm", 10, 9, 6, 4, color="text", font_size=44),
        _m("strobe", 16, 9, 6, 4, color="accent2", duty=0.06, shape="theme"),
        _m("bars", 22, 6, 10, 12, color="accent2", bars=24, shape="theme"),
        _m("marquee", 0, 16, 32, 2, text="CYBER // 2077 // demo.wav", color="accent", font_size=28, speed=300.0)
    ],
    "mint-paper": [
        _m("spectrum_line", 0, 0, 16, 9, color="accent", line_width=3, length=1.0),
        _m("bars", 16, 0, 16, 9, color="accent2", bars=40, shape="theme"),
        _m("label", 0, 9, 32, 3, text="mint", color="text", color2="accent", font_size=80,
           effect="gradient"),
        _m("input", 0, 12, 16, 3, color="text", font_size=40, align="center"),
        _m("bpm", 16, 12, 8, 6, color="text", font_size=40),
        _m("pulse", 24, 12, 8, 6, color="accent", size=0.35, amount=0.6, decay=4.0, shape="theme")
    ],
    "nord": [
        _m("oscilloscope", 0, 0, 6, 5, color="accent", line_width=3),
        _m("spectrogram", 10, 0, 6, 5, color="accent2", color2="accent", bins=40),
        _m("input", 6, 0, 4, 2, color="text", font_size=26, align="center"),
        _m("echo_text", 6, 2, 4, 3, text="nord", color="text", color2="accent", font_size=44, echoes=4),
        _m("bars", 0, 5, 6, 4, color="accent2", bars=24, shape="theme"),
        _m("vu", 10, 5, 6, 4, color="accent", color2="accent2", shape="theme"),
        _m("bpm", 6, 5, 4, 4, color="text", font_size=36)
    ],
    "mono-invert": [
        _m("input", 12, 6, 24, 6, color="text", font_size=80, align="center"),
        _m("separator", 0, 12, 48, 1, color="accent", color2="accent2"),
        _m("bars", 0, 13, 24, 14, color="accent", bars=64, shape="theme"),
        _m("oscilloscope", 24, 13, 24, 8, color="accent2", line_width=2),
        _m("bpm", 24, 21, 12, 6, color="text", font_size=60),
        _m("spectrum_dots", 36, 21, 12, 6, color="accent", dots=16, dot_size=10, shape="theme"),
        _m("song_timer", 0, 0, 12, 6, color="text", font_size=48),
        _m("clock_dots", 36, 0, 12, 6, color="accent", color2="accent2", dot_size=0.8),
    ],
    "ultraviolet": [
        _m("react3d", 0, 0, 12, 12, color="accent", shape3d="cube", size=0.45, react=1.0),
        _m("spectrum_ring", 12, 0, 10, 9, color="accent2", color2="accent", dots=32, dot_size=8),
        _m("echo_text", 22, 2, 10, 5, text="UV", color="text", color2="accent2", font_size=90, echoes=5),
        _m("input", 12, 9, 20, 3, color="text", font_size=36, align="center"),
        _m("bars", 0, 12, 16, 6, color="accent", bars=28, shape="theme"),
        _m("bpm", 16, 12, 8, 6, color="text", font_size=48),
        _m("orbit", 24, 12, 8, 6, color="accent2", radius=0.35, turns_per_beat=2.0, trail=0.7,
           dot_size=10, shape="theme"),
    ],
}


def preset_for(theme_name, grid=(16, 9)):
    mods = copy.deepcopy(THEME_PRESETS.get(theme_name, NEON_DARK))
    src = THEMES[theme_name].grid if theme_name in THEMES else (16, 9)
    if tuple(grid) == tuple(src):
        return mods
    sx = grid[0] / src[0]
    sy = grid[1] / src[1]
    for m in mods:
        c = m["cell"]
        c["col"] = min(grid[0] - 1, max(0, round(c["col"] * sx)))
        c["row"] = min(grid[1] - 1, max(0, round(c["row"] * sy)))
        c["col_span"] = max(1, min(grid[0] - c["col"], round(c["col_span"] * sx)))
        c["row_span"] = max(1, min(grid[1] - c["row"], round(c["row_span"] * sy)))
    return mods
