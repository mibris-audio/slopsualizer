from .bars import BarsModule
from .blink import BlinkModule
from .bpm import BpmModule
from .oscilloscope import OscilloscopeModule
from .pulse import PulseModule
from .spectrogram import SpectrogramModule
from .spin import SpinModule
from .spectrum_dots import SpectrumDotsModule
from .spectrum_line import SpectrumLineModule
from .title import TitleModule
from .wave_dots import WaveDotsModule

REGISTRY = {
    "oscilloscope": OscilloscopeModule,
    "spectrogram": SpectrogramModule,
    "title": TitleModule,
    "bars": BarsModule,
    "spectrum_line": SpectrumLineModule,
    "spectrum_dots": SpectrumDotsModule,
    "wave_dots": WaveDotsModule,
    "bpm": BpmModule,
    "blink": BlinkModule,
    "pulse": PulseModule,
    "spin": SpinModule,
}

LABELS = {
    "oscilloscope": "Oscilloscope",
    "spectrogram": "Spectrogram",
    "title": "Title",
    "bars": "Frequency bars",
    "spectrum_line": "Spectrum line",
    "spectrum_dots": "Spectrum dots",
    "wave_dots": "Waveform dots",
    "bpm": "BPM",
    "blink": "Blink light",
    "pulse": "Pulse shape",
    "spin": "Spinning shape",
}


def default_spec(mtype):
    base = {"type": mtype, "cell": {"col": 0, "row": 0, "col_span": 1, "row_span": 1}}
    defaults = {
        "oscilloscope": {"color": "accent", "line_width": 3},
        "spectrogram": {"color": "accent2", "color2": "accent", "bins": 64},
        "title": {"color": "text", "font_size": 64, "align": "center", "bold": False, "italic": False},
        "bars": {"color": "accent", "color2": "", "bars": 32},
        "spectrum_line": {"color": "accent", "line_width": 3, "length": 1.0},
        "spectrum_dots": {"color": "accent2", "dots": 24, "dot_size": 12},
        "wave_dots": {"color": "accent", "dots": 32, "dot_size": 10},
        "bpm": {"color": "text", "font_size": 48, "bold": False, "italic": False},
        "blink": {"color": "accent", "size": 0.5, "duty": 0.2},
        "pulse": {"color": "accent2", "size": 0.35, "amount": 0.6, "decay": 4.0},
        "spin": {"color": "accent", "size": 0.5, "turns_per_beat": 1.0},
    }
    base.update(defaults.get(mtype, {}))
    return base
