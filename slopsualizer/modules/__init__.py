from .oscilloscope import OscilloscopeModule
from .spectrogram import SpectrogramModule
from .title import TitleModule

REGISTRY = {
    "oscilloscope": OscilloscopeModule,
    "spectrogram": SpectrogramModule,
    "title": TitleModule,
}
