import argparse
import os

from .audio_engine import AudioEngine, list_devices
from .config import Config


def main():
    parser = argparse.ArgumentParser(prog="slopsualizer", description="Minimalist live music visualizer")
    parser.add_argument("--audio", help="Path to an audio file to play and visualize")
    parser.add_argument("--input", choices=["file", "mic"], default="file",
                        help="Audio source: play a file or visualize microphone input")
    parser.add_argument("--device", type=int, default=None,
                        help="Audio device index (see --list-devices)")
    parser.add_argument("--loop", action="store_true",
                        help="Loop the audio file instead of stopping at the end")
    parser.add_argument("--list-devices", action="store_true",
                        help="List available audio devices and exit")
    parser.add_argument("--config", help="Path to a JSON config file")
    parser.add_argument("--configure", action="store_true",
                        help="Open the config GUI instead of the visualizer")
    parser.add_argument("--title", help="Song title shown in the title module (defaults to file name)")
    args = parser.parse_args()

    if args.list_devices:
        for i, dev in enumerate(list_devices()):
            kind = []
            if dev["max_input_channels"] > 0:
                kind.append("in")
            if dev["max_output_channels"] > 0:
                kind.append("out")
            print(f"[{i}] {'/'.join(kind):4s} {dev['name']}  ({dev['default_samplerate']:.0f} Hz)")
        return

    if args.input == "file" and not args.audio and not args.configure:
        parser.error("--audio is required when --input file (or use --input mic / --configure)")

    if args.configure:
        from .gui.app import run_gui
        run_gui(args)
        return

    from .renderer import Renderer
    config = Config.load(args.config)
    title = args.title
    if title is None and args.audio:
        title = os.path.splitext(os.path.basename(args.audio))[0]
    if title is None:
        title = "live input"

    engine = AudioEngine(mode=args.input, path=args.audio, device=args.device, loop=args.loop)
    engine.start()
    try:
        Renderer(config, engine, title_text=title, config_path=args.config or "config.json").run()
    finally:
        engine.stop()


if __name__ == "__main__":
    main()
