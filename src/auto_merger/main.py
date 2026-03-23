from __future__ import annotations

from .config import load_settings
from .pipeline import run_merge_pipeline
from .watcher import start_watching


def main() -> None:
    settings = load_settings()
    start_watching(settings, on_stable=run_merge_pipeline)


if __name__ == "__main__":
    main()