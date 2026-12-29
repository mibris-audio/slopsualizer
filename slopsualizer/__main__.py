import argparse
import os
import sys

from .config import Config
from .renderer import Renderer


class _Tee:
    def __init__(self, *streams):
        self.streams = streams

    def write(self, data):
        for s in self.streams:
            try:
                s.write(data)
                s.flush()
            except Exception:
                pass

    def flush(self):
        for s in self.streams:
            try:
                s.flush()
            except Exception:
                pass


def _start_session_log():
    try:
        os.makedirs("logs", exist_ok=True)
        fh = open(os.path.join("logs", "last_session.log"), "w", encoding="utf-8")
        sys.stdout = _Tee(sys.stdout, fh)
        sys.stderr = _Tee(sys.stderr, fh)
    except Exception:
        pass


def build_engine(config):
    from .audio_engine import engine_from_config
    return engine_from_config(config)


def main():
    try:
        _main()
    except SystemExit:
        raise
    except BaseException:
        import traceback
        try:
            os.makedirs("logs", exist_ok=True)
            with open(os.path.join("logs", "launch_error.txt"), "a", encoding="utf-8") as fh:
                traceback.print_exc(file=fh)
        except Exception:
            pass
        raise


def _main():
    parser = argparse.ArgumentParser(prog="slopsualizer", description="Minimalist live music visualizer")
    parser.add_argument("--config", help="Path to a JSON config file (default: config.json)")
    parser.add_argument("--title", help="Song title shown in the title module (defaults to file name)")
    args = parser.parse_args()
    _start_session_log()

    config = Config.load_with_default_save(args.config)
    audio = config.data.get("audio", {})
    path = audio.get("path") or None
    title = args.title
    if title is None and path:
        title = os.path.basename(path)
    if title is None:
        title = "live input"

    engine = build_engine(config)
    try:
        Renderer(config, engine, title_text=title, config_path=args.config or "config.json").run()
    finally:
        engine.stop()


if __name__ == "__main__":
    main()
