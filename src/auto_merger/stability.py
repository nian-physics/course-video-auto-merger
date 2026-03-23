from __future__ import annotations

import time
from pathlib import Path

from .config import Settings
from .video_scan import scan_video_files


def snapshot_video_sizes(folder: Path, settings: Settings) -> dict[str, int]:
    videos = scan_video_files(folder, settings)
    return {video.name: video.size_bytes for video in videos}


def wait_until_videos_stable(folder: Path, settings: Settings) -> list[str]:
    stable_rounds = 0
    previous_snapshot: dict[str, int] | None = None

    while True:
        current_snapshot = snapshot_video_sizes(folder, settings)

        if not current_snapshot:
            print("当前没有视频文件，继续等待...")
            time.sleep(settings.poll_interval_seconds)
            continue

        if previous_snapshot is not None and current_snapshot == previous_snapshot:
            stable_rounds += 1
            print(
                f"文件大小已稳定 {stable_rounds}/{settings.stable_rounds_required} 轮"
            )
        else:
            stable_rounds = 0
            print("检测到新视频或文件大小变化，重新开始稳定计数...")

        previous_snapshot = current_snapshot

        if stable_rounds >= settings.stable_rounds_required:
            print("视频文件已稳定，可进入后续处理 ✅")
            return sorted(current_snapshot.keys())

        time.sleep(settings.poll_interval_seconds)