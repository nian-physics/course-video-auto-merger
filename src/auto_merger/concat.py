from __future__ import annotations

import subprocess
from fractions import Fraction
from pathlib import Path

from .models import CompatibilityCheckResult, VideoMetadata


def _parse_frame_rate(value: str | None) -> float | None:
    if not value or value == "0/0":
        return None
    try:
        return float(Fraction(value))
    except (ValueError, ZeroDivisionError):
        return None


def _compare_video_streams(reference: VideoMetadata, current: VideoMetadata) -> list[str]:
    reasons: list[str] = []

    ref_v = reference.video_stream
    cur_v = current.video_stream

    if ref_v is None or cur_v is None:
        reasons.append("缺少视频流，无法进行无损拼接检查")
        return reasons

    if ref_v.codec_name != cur_v.codec_name:
        reasons.append(f"视频编码不同: {ref_v.codec_name} != {cur_v.codec_name}")

    if ref_v.width != cur_v.width or ref_v.height != cur_v.height:
        reasons.append(
            f"视频分辨率不同: {ref_v.width}x{ref_v.height} != {cur_v.width}x{cur_v.height}"
        )

    if ref_v.pix_fmt != cur_v.pix_fmt:
        reasons.append(f"像素格式不同: {ref_v.pix_fmt} != {cur_v.pix_fmt}")

    ref_fps = _parse_frame_rate(ref_v.avg_frame_rate)
    cur_fps = _parse_frame_rate(cur_v.avg_frame_rate)

    # if ref_fps is None or cur_fps is None:
    #     reasons.append(
    #         f"无法解析平均帧率: {ref_v.avg_frame_rate} vs {cur_v.avg_frame_rate}"
    #     )
    # elif abs(ref_fps - cur_fps) > 0.01:
    #     reasons.append(
    #         f"平均帧率数值不同: {ref_v.avg_frame_rate} ({ref_fps:.6f}) != "
    #         f"{cur_v.avg_frame_rate} ({cur_fps:.6f})"
    #     )

    return reasons


def _compare_audio_streams(reference: VideoMetadata, current: VideoMetadata) -> list[str]:
    reasons: list[str] = []

    ref_a = reference.audio_stream
    cur_a = current.audio_stream

    if ref_a is None and cur_a is None:
        return reasons

    if (ref_a is None) != (cur_a is None):
        reasons.append("音频流存在性不同")
        return reasons

    assert ref_a is not None
    assert cur_a is not None

    if ref_a.codec_name != cur_a.codec_name:
        reasons.append(f"音频编码不同: {ref_a.codec_name} != {cur_a.codec_name}")

    if ref_a.sample_rate != cur_a.sample_rate:
        reasons.append(f"采样率不同: {ref_a.sample_rate} != {cur_a.sample_rate}")

    if ref_a.channels != cur_a.channels:
        reasons.append(f"声道数不同: {ref_a.channels} != {cur_a.channels}")

    return reasons


def check_stream_copy_compatibility(
    metadatas: list[VideoMetadata],
) -> CompatibilityCheckResult:
    if not metadatas:
        return CompatibilityCheckResult(
            compatible=False,
            reasons=["没有可供检查的视频"],
            reference_file=None,
        )

    reference = metadatas[0]
    all_reasons: list[str] = []

    for current in metadatas[1:]:
        reasons = []
        reasons.extend(_compare_video_streams(reference, current))
        reasons.extend(_compare_audio_streams(reference, current))

        if reasons:
            all_reasons.append(f"{current.name}: " + "；".join(reasons))

    return CompatibilityCheckResult(
        compatible=(len(all_reasons) == 0),
        reasons=all_reasons,
        reference_file=reference.name,
    )


def build_concat_filelist(sorted_metadatas: list[VideoMetadata], filelist_path: Path) -> None:
    lines: list[str] = []
    for item in sorted_metadatas:
        escaped = str(item.path.resolve()).replace("'", r"'\''")
        lines.append(f"file '{escaped}'")

    filelist_path.parent.mkdir(parents=True, exist_ok=True)
    filelist_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def concat_videos_stream_copy(
    filelist_path: Path,
    output_path: Path,
) -> subprocess.CompletedProcess[str]:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(filelist_path),
        "-c",
        "copy",
        str(output_path),
    ]

    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
    )