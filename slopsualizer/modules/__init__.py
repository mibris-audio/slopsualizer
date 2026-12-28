from .bars import BarsModule
from .blink import BlinkModule
from .bpm import BpmModule
from .label import LabelModule
from .matrix import MatrixDotsModule
from .mirror import MirrorScopeModule
from .orbit import OrbitModule
from .oscilloscope import OscilloscopeModule
from .pulse import PulseModule
from .radial import RadialBarsModule
from .ring import RingModule
from .spectrogram import SpectrogramModule
from .spin import SpinModule
from .spectrum_dots import SpectrumDotsModule
from .spectrum_line import SpectrumLineModule
from .title import TitleModule
from .vu import VuModule
from .wave_dots import WaveDotsModule

REGISTRY = {
    "oscilloscope": OscilloscopeModule,
    "spectrogram": SpectrogramModule,
    "input": TitleModule,
    "title": TitleModule,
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
}

LABELS = {
    "oscilloscope": "Oscilloscope",
    "spectrogram": "Spectrogram",
    "input": "Input (song name)",
    "title": "Input (song name)",
    "label": "Text label",
    "bars": "Frequency bars",
    "spectrum_line": "Spectrum line",
    "spectrum_dots": "Spectrum dots",
    "wave_dots": "Waveform dots",
    "mirror_scope": "Mirror scope",
    "radial_bars": "Radial bars",
    "matrix_dots": "Dot matrix",
    "vu": "VU meter",
    "bpm": "BPM",
    "blink": "Blink light",
    "pulse": "Pulse shape",
    "spin": "Spinning shape",
    "ring": "Beat ring",
    "orbit": "Orbit",
}

SHAPE_MODULES = {"blink", "pulse", "spin", "spectrum_dots", "wave_dots", "bars", "vu", "orbit", "matrix_dots"}


def default_spec(mtype):
    base = {"type": mtype, "cell": {"col": 0, "row": 0, "col_span": 1, "row_span": 1}}
    defaults = {
        "oscilloscope": {"color": "accent", "line_width": 3},
        "spectrogram": {"color": "accent2", "color2": "accent", "bins": 64},
        "input": {"color": "text", "font_size": 64, "align": "center", "bold": False, "italic": False},
        "label": {"text": "text", "color": "text", "color2": "accent", "font_size": 40,
                  "align": "center", "bold": False, "italic": False, "effect": "none"},
        "bars": {"color": "accent", "color2": "", "bars": 32, "shape": "theme"},
        "spectrum_line": {"color": "accent", "line_width": 3, "length": 1.0},
        "spectrum_dots": {"color": "accent2", "dots": 24, "dot_size": 12, "shape": "theme"},
        "wave_dots": {"color": "accent", "dots": 32, "dot_size": 10, "shape": "theme"},
        "mirror_scope": {"color": "accent2", "line_width": 2},
        "radial_bars": {"color": "accent", "bars": 48, "inner": 0.25, "outer": 0.48, "line_width": 3},
        "matrix_dots": {"color": "accent2", "cols": 16, "rows": 8, "dot_size": 6, "shape": "theme"},
        "vu": {"color": "accent", "color2": "accent2", "shape": "theme"},
        "bpm": {"color": "text", "font_size": 48, "bold": False, "italic": False},
        "blink": {"color": "accent", "size": 0.5, "duty": 0.2, "shape": "theme"},
        "pulse": {"color": "accent2", "size": 0.35, "amount": 0.6, "decay": 4.0, "shape": "theme"},
        "spin": {"color": "accent", "size": 0.5, "turns_per_beat": 1.0, "shape": "theme"},
        "ring": {"color": "accent", "size": 0.3, "spread": 0.45, "decay": 4.0, "line_width": 4},
        "orbit": {"color": "accent", "radius": 0.35, "turns_per_beat": 1.0, "trail": 0.5,
                  "dot_size": 10, "shape": "theme"},
    }
    base.update(defaults.get(mtype, {}))
    return base
