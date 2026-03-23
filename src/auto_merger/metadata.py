from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

from .models import StreamInfo, VideoFile, VideoMetadata


def _run_ffprobe(path: Path) -> dict[str, Any]:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(path),
    ]

    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        check=True,
    )

    return json.loads(result.stdout)


def _pick_first_stream(raw_probe: dict[str, Any], codec_type: str) -> dict[str, Any] | None:
    for stream in raw_probe.get("streams", []):
        if stream.get("codec_type") == codec_type:
            return stream
    return None


def _build_stream_info(stream: dict[str, Any] | None) -> StreamInfo | None:
    if stream is None:
        return None

    return StreamInfo(
        codec_type=stream.get("codec_type"),
        codec_name=stream.get("codec_name"),
        width=_safe_int(stream.get("width")),
        height=_safe_int(stream.get("height")),
        pix_fmt=stream.get("pix_fmt"),
        avg_frame_rate=stream.get("avg_frame_rate"),
        sample_rate=stream.get("sample_rate"),
        channels=_safe_int(stream.get("channels")),
    )


def _safe_int(value: Any) -> int | None:
    if value is None:
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _safe_float(value: Any) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _get_creation_time(raw_probe: dict[str, Any], path: Path) -> tuple[str | None, str]:
    format_tags = raw_probe.get("format", {}).get("tags", {}) or {}
    format_creation_time = format_tags.get("creation_time")
    if format_creation_time:
        return format_creation_time, "metadata:format.tags.creation_time"

    for stream in raw_probe.get("streams", []):
        tags = stream.get("tags", {}) or {}
        stream_creation_time = tags.get("creation_time")
        if stream_creation_time:
            return stream_creation_time, "metadata:stream.tags.creation_time"

    try:
        stat = path.stat()
        return str(stat.st_ctime), "filesystem:ctime"
    except OSError:
        pass

    try:
        stat = path.stat()
        return str(stat.st_mtime), "filesystem:mtime"
    except OSError:
        pass

    return None, "filename_or_unknown"


def probe_video_file(video: VideoFile) -> VideoMetadata:
    raw_probe = _run_ffprobe(video.path)

    duration = _safe_float(raw_probe.get("format", {}).get("duration"))
    if duration is None:
        raise ValueError(f"无法读取视频时长: {video.name}")

    creation_time, creation_time_source = _get_creation_time(raw_probe, video.path)

    video_stream_raw = _pick_first_stream(raw_probe, "video")
    audio_stream_raw = _pick_first_stream(raw_probe, "audio")

    return VideoMetadata(
        path=video.path,
        name=video.name,
        size_bytes=video.size_bytes,
        duration_seconds=duration,
        creation_time=creation_time,
        creation_time_source=creation_time_source,
        video_stream=_build_stream_info(video_stream_raw),
        audio_stream=_build_stream_info(audio_stream_raw),
        raw_probe=raw_probe,
    )


def probe_video_files(videos: list[VideoFile]) -> list[VideoMetadata]:
    results: list[VideoMetadata] = []
    for video in videos:
        results.append(probe_video_file(video))
    return results

def probe_video_path(path: Path) -> VideoMetadata:
    stat = path.stat()
    video = VideoFile(
        path=path,
        name=path.name,
        size_bytes=stat.st_size,
    )
    return probe_video_file(video)