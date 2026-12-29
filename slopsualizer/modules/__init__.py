from .audio_extra import (AreaScopeModule, BassOrbModule, PeakBarsModule,
                          SpectrumAreaModule, WaterfallModule, WaveHistoryModule)
from .bars import BarsModule
from .beat_extra import (BarProgressModule, BeatDotsModule, BeatFlashModule,
                         BounceModule, DoubleRingModule, MetronomeModule,
                         SpinCrossModule, StrobeModule)
from .blink import BlinkModule
from .image import ImageModule
from .eq3d import EQ3DModule, SpectrumRing3DModule
from .bpm import BpmModule
from .label import LabelModule
from .matrix import MatrixDotsModule
from .react3d import React3DModule
from .spin3d import Spin3DModule
from .mirror import MirrorScopeModule
from .orbit import OrbitModule
from .oscilloscope import OscilloscopeModule
from .pulse import PulseModule
from .radial import RadialBarsModule
from .ring import RingModule
from .song import ClockDotsModule, ClockTextModule, SongDotsModule, SongProgressModule, SongTimerModule
from .spectrogram import SpectrogramModule
from .spin import SpinModule
from .spectrum_dots import SpectrumDotsModule
from .spectrum_line import SpectrumLineModule
from .text_extra import EchoTextModule, MarqueeModule, WaveTextModule
from .input import InputModule
from .separator import SeparatorModule
from .panel import PanelModule
from .transparency import TransparencyModule
from .vu import VuModule
from .wave_dots import WaveDotsModule

REGISTRY = {
    "oscilloscope": OscilloscopeModule,
    "spectrogram": SpectrogramModule,
    "song_progress": SongProgressModule,
    "song_timer": SongTimerModule,
    "clock_text": ClockTextModule,
    "clock_dots": ClockDotsModule,
    "song_dots": SongDotsModule,
    "input": InputModule,
    "separator": SeparatorModule,
    "panel": PanelModule,
    "transparency": TransparencyModule,
    "label": LabelModule,
    "bars": BarsModule,
    "spectrum_line": SpectrumLineModule,
    "spectrum_dots": SpectrumDotsModule,
    "wave_dots": WaveDotsModule,
    "mirror_scope": MirrorScopeModule,
    "radial_bars": RadialBarsModule,
    "matrix_dots": MatrixDotsModule,
    "vu": VuModule,
    "bpm": BpmModule,
    "blink": BlinkModule,
    "pulse": PulseModule,
    "spin": SpinModule,
    "ring": RingModule,
    "orbit": OrbitModule,
    "area_scope": AreaScopeModule,
    "spectrum_area": SpectrumAreaModule,
    "waterfall": WaterfallModule,
    "peak_bars": PeakBarsModule,
    "wave_history": WaveHistoryModule,
    "bass_orb": BassOrbModule,
    "beat_flash": BeatFlashModule,
    "metronome": MetronomeModule,
    "beat_dots": BeatDotsModule,
    "bar_progress": BarProgressModule,
    "double_ring": DoubleRingModule,
    "spin_cross": SpinCrossModule,
    "bounce": BounceModule,
    "strobe": StrobeModule,
    "marquee": MarqueeModule,
    "wave_text": WaveTextModule,
    "echo_text": EchoTextModule,
    "react3d": React3DModule,
    "spin3d": Spin3DModule,
    "image": ImageModule,
    "eq_3d": EQ3DModule,
    "spectrum_ring": SpectrumRing3DModule,
}

LABELS = {
    "oscilloscope": "Waveform scope",
    "spectrogram": "Spectrogram history",
    "song_progress": "Song progress",
    "song_timer": "Song timer",
    "clock_text": "Clock (text)",
    "clock_dots": "Clock (dots)",
    "song_dots": "Song timer (dots)",
    "input": "Song title (file name)",
    "separator": "Separator line",
    "panel": "Empty panel",
    "transparency": "Transparency window",
    "label": "Custom text",
    "bars": "EQ bars",
    "spectrum_line": "Spectrum curve",
    "spectrum_dots": "Spectrum markers",
    "wave_dots": "Waveform markers",
    "mirror_scope": "Mirrored scope",
    "radial_bars": "Radial EQ",
    "matrix_dots": "Dot matrix EQ",
    "vu": "VU meter",
    "bpm": "BPM (tap / +/-)",
    "blink": "Beat blink",
    "pulse": "Beat pulse",
    "spin": "Beat spinner",
    "ring": "Beat ring",
    "orbit": "Orbiting dot",
    "area_scope": "Filled scope",
    "spectrum_area": "Spectrum area",
    "waterfall": "Waterfall",
    "peak_bars": "Peak-hold bars",
    "wave_history": "Wave history",
    "bass_orb": "Bass orb",
    "beat_flash": "Beat flash",
    "metronome": "Metronome",
    "beat_dots": "Beat dots",
    "bar_progress": "Bar progress",
    "double_ring": "Double ring",
    "spin_cross": "Spinning cross",
    "bounce": "Bouncing shape",
    "strobe": "Strobe flash",
    "marquee": "Scrolling text",
    "wave_text": "Wave text",
    "echo_text": "Echo text",
    "react3d": "Reactive 3D shape",
    "spin3d": "Spinning 3D shape",
    "image": "Image",
    "eq_3d": "3D EQ bars",
    "spectrum_ring": "3D spectrum ring",
}

TEXT_MODULE_TYPES = {"bpm", "input", "label", "song_timer", "clock_text",
                     "marquee", "wave_text", "echo_text", "tapper"}

CATEGORY_ORDER = ["Scopes", "Spectrum & EQ", "3D", "Beat & BPM", "Text", "Song & Clock", "Utility"]

CATEGORIES = {
    "oscilloscope": "Scopes", "mirror_scope": "Scopes", "area_scope": "Scopes",
    "wave_history": "Scopes",
    "bars": "Spectrum & EQ", "spectrum_line": "Spectrum & EQ", "spectrum_dots": "Spectrum & EQ",
    "wave_dots": "Spectrum & EQ", "radial_bars": "Spectrum & EQ", "matrix_dots": "Spectrum & EQ",
    "vu": "Spectrum & EQ", "spectrogram": "Spectrum & EQ", "waterfall": "Spectrum & EQ",
    "peak_bars": "Spectrum & EQ", "bass_orb": "Spectrum & EQ", "spectrum_area": "Spectrum & EQ",
    "eq_3d": "3D", "spectrum_ring": "3D", "spin3d": "3D", "react3d": "3D",
    "bpm": "Beat & BPM", "blink": "Beat & BPM", "pulse": "Beat & BPM", "spin": "Beat & BPM",
    "ring": "Beat & BPM", "double_ring": "Beat & BPM", "orbit": "Beat & BPM",
    "beat_flash": "Beat & BPM", "metronome": "Beat & BPM", "beat_dots": "Beat & BPM",
    "bar_progress": "Beat & BPM", "spin_cross": "Beat & BPM", "bounce": "Beat & BPM",
    "strobe": "Beat & BPM",
    "input": "Text", "label": "Text", "marquee": "Text", "wave_text": "Text", "echo_text": "Text",
    "song_progress": "Song & Clock", "song_timer": "Song & Clock", "song_dots": "Song & Clock",
    "clock_text": "Song & Clock", "clock_dots": "Song & Clock",
    "image": "Utility", "separator": "Utility", "panel": "Utility", "transparency": "Utility",
}


def default_spec(mtype):
    base = {"type": mtype, "cell": {"col": 0, "row": 0, "col_span": 1, "row_span": 1},
            "panel_shape": "theme"}
    if mtype not in TEXT_MODULE_TYPES and mtype not in ("separator", "panel", "transparency"):
        base["scale"] = 1.0
    defaults = {
        "oscilloscope": {"color": "accent", "line_width": 3},
        "spectrogram": {"color": "accent2", "color2": "accent", "bins": 64},
        "song_progress": {"color": "accent"},
        "song_timer": {"color": "text", "font_size": 36, "bold": False, "italic": False, "align": "center"},
        "clock_text": {"color": "text", "font_size": 48, "bold": False, "italic": False, "align": "center"},
        "clock_dots": {"color": "accent", "color2": "accent2", "dot_size": 0.8},
        "song_dots": {"color": "accent", "color2": "accent2", "dot_size": 0.8},
        "input": {"color": "text", "font_size": 64, "align": "center", "bold": False, "italic": False},
        "separator": {"color": "accent", "color2": "accent2", "orientation": "horizontal", "line_width": 4, "panel_alpha": 0},
        "panel": {},
        "transparency": {"color": "text"},
        "label": {"text": "text", "color": "text", "color2": "accent", "font_size": 40,
                  "align": "center", "bold": False, "italic": False, "effect": "none"},
        "bars": {"color": "accent", "color2": "", "bars": 32, "shape": "theme"},
        "spectrum_line": {"color": "accent", "line_width": 3, "length": 1.0},
        "spectrum_dots": {"color": "accent2", "dots": 24, "dot_size": 12, "shape": "theme"},
        "wave_dots": {"color": "accent", "dots": 32, "dot_size": 10, "shape": "theme"},
        "mirror_scope": {"color": "accent2", "line_width": 2},
        "radial_bars": {"color": "accent", "bars": 48, "inner": 0.25, "outer": 0.48, "line_width": 3},
        "matrix_dots": {"color": "accent2", "cols": 16, "rows": 8, "dot_size": 8, "shape": "theme"},
        "vu": {"color": "accent", "color2": "accent2", "shape": "theme"},
        "bpm": {"color": "text", "font_size": 48, "bold": False, "italic": False, "align": "center"},
        "blink": {"color": "accent", "size": 0.5, "duty": 0.2, "shape": "theme"},
        "pulse": {"color": "accent2", "size": 0.35, "amount": 0.6, "decay": 4.0, "shape": "theme"},
        "spin": {"color": "accent", "size": 0.5, "turns_per_beat": 1.0, "shape": "theme"},
        "ring": {"color": "accent", "size": 0.3, "spread": 0.45, "decay": 4.0, "line_width": 4},
        "orbit": {"color": "accent", "radius": 0.35, "turns_per_beat": 1.0, "trail": 0.5,
                  "dot_size": 10, "shape": "theme"},
        "area_scope": {"color": "accent", "line_width": 2},
        "spectrum_area": {"color": "accent2", "color2": "accent", "line_width": 2},
        "waterfall": {"color": "accent", "color2": "accent2", "bins": 64},
        "peak_bars": {"color": "accent", "color2": "text", "bars": 32, "shape": "theme"},
        "wave_history": {"color": "accent", "line_width": 2},
        "bass_orb": {"color": "accent2", "size": 0.25, "shape": "theme"},
        "beat_flash": {"color": "accent", "decay": 5.0},
        "metronome": {"color": "accent", "swing": 0.6, "line_width": 3},
        "beat_dots": {"color": "accent", "color2": "text", "beats": 4, "shape": "theme"},
        "bar_progress": {"color": "accent", "beats": 4},
        "double_ring": {"color": "accent", "spread": 0.45, "line_width": 3},
        "spin_cross": {"color": "accent2", "size": 0.6, "turns_per_beat": 0.25, "line_width": 6},
        "bounce": {"color": "accent", "size": 0.4, "lift": 0.5, "shape": "theme"},
        "strobe": {"color": "text", "duty": 0.1},
        "marquee": {"text": "text", "color": "text", "font_size": 40, "speed": 60.0,
                    "bold": False, "italic": False},
        "wave_text": {"text": "text", "color": "text", "font_size": 40, "amplitude": 0.25,
                      "waves": 2.0, "bold": False, "italic": False},
        "echo_text": {"text": "text", "color": "text", "font_size": 40, "echoes": 4,
                      "bold": False, "italic": False},
        "react3d": {"color": "accent", "color2": "accent2", "shape3d": "sphere",
                    "turns_per_beat": 0.5, "dot_size": 5, "react": 0.6},
        "spin3d": {"color": "accent", "color2": "accent2", "shape3d": "cube",
                   "turns_per_beat": 0.5, "line_width": 2, "dot_size": 4},
        "image": {"path": "", "fit": "cover", "panel_alpha": 255},
        "eq_3d": {"color": "accent", "bars": 24, "depth": 0.04},
        "spectrum_ring": {"color": "accent", "color2": "accent2", "bars": 64, "inner": 0.22,
                          "outer": 0.47, "dot_size": 6, "turns_per_beat": 0.1, "shape": "theme"},
    }
    base.update(defaults.get(mtype, {}))
    return base
