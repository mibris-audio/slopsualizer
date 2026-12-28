import argparse
import os

from .config import Config


def build_engine(config):
    from .audio_engine import engine_from_config
    return engine_from_config(config)


def main():
    parser = argparse.ArgumentParser(prog="slopsualizer", description="Minimalist live music visualizer")
    parser.add_argument("--config", help="Path to a JSON config file (default: config.json)")
    parser.add_argument("--configure", action="store_true",
                        help="Open the config GUI instead of the visualizer")
    parser.add_argument("--title", help="Song title shown in the title module (defaults to file name)")
    args = parser.parse_args()

    if args.configure:
        from .gui.app import run_gui
        run_gui(args)
        return

    from .renderer import Renderer
    config = Config.load(args.config)
    audio = config.data.get("audio", {})
    path = audio.get("path") or None
    title = args.title
    if title is None and path:
        title = os.path.splitext(os.path.basename(path))[0]
    if title is None:
        title = "live input"

    engine = build_engine(config)
    try:
        engine.start()
    except RuntimeError as exc:
        print(f"Could not start audio source '{config.data.get('audio', {}).get('mode')}': {exc}")
        print("Falling back to microphone input.")
        config.data.setdefault("audio", {})["mode"] = "mic"
        engine = build_engine(config)
        engine.start()
    try:
        Renderer(config, engine, title_text=title, config_path=args.config or "config.json").run()
    finally:
        engine.stop()


if __name__ == "__main__":
    main()
