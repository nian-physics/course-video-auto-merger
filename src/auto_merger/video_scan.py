from __future__ import annotations

from pathlib import Path

from .config import Settings
from .models import VideoFile


def is_video_file(path: Path, settings: Settings) -> bool:
    if not path.is_file():
        return False
    return path.suffix.lower() in settings.video_extensions


def scan_video_files(folder: Path, settings: Settings) -> list[VideoFile]:
    videos: list[VideoFile] = []

    for path in folder.iterdir():
        if is_video_file(path, settings):
            stat = path.stat()
            videos.append(
                VideoFile(
                    path=path,
                    name=path.name,
                    size_bytes=stat.st_size,
                )
            )

    videos.sort(key=lambda x: x.name.lower())
    return videos