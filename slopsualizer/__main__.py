import argparse
import os

from .audio_engine import AudioEngine
from .config import Config
from .renderer import Renderer


def main():
    parser = argparse.ArgumentParser(prog="slopsualizer", description="Minimalist live music visualizer")
    parser.add_argument("--audio", help="Path to an audio file to play and visualize")
    parser.add_argument("--input", choices=["file", "mic"], default="file",
                        help="Audio source: play a file or visualize microphone input")
    parser.add_argument("--config", help="Path to a JSON config file")
    parser.add_argument("--title", help="Song title shown in the title module (defaults to file name)")
    args = parser.parse_args()

    if args.input == "file" and not args.audio:
        parser.error("--audio is required when --input file (or use --input mic)")

    config = Config.load(args.config)
    title = args.title
    if title is None and args.audio:
        title = os.path.splitext(os.path.basename(args.audio))[0]
    if title is None:
        title = "live input"

    engine = AudioEngine(mode=args.input, path=args.audio)
    engine.start()
    try:
        Renderer(config, engine, title_text=title).run()
    finally:
        engine.stop()


if __name__ == "__main__":
    main()
