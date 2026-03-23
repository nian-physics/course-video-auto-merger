from __future__ import annotations

from datetime import datetime

from .models import CompatibilityCheckResult, SortKeyResult


def format_seconds(seconds: float) -> str:
    total_ms = int(round(seconds * 1000))
    ms = total_ms % 1000
    total_sec = total_ms // 1000
    s = total_sec % 60
    total_min = total_sec // 60
    m = total_min % 60
    h = total_min // 60
    return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"


def build_final_report(
    sorted_items: list[SortKeyResult],
    compatibility: CompatibilityCheckResult,
    output_video_name: str | None,
    output_duration_seconds: float | None,
    duration_tolerance_seconds: float,
    deleted_files: list[str],
    ffmpeg_success: bool,
    ffmpeg_stderr: str | None,
) -> str:
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    total_input_duration = sum(item.metadata.duration_seconds for item in sorted_items)

    duration_diff = None
    duration_match = None
    if output_duration_seconds is not None:
        duration_diff = abs(total_input_duration - output_duration_seconds)
        duration_match = duration_diff <= duration_tolerance_seconds

    lines: list[str] = []
    lines.append("课程视频自动拼接 - 最终报告")
    lines.append("=" * 72)
    lines.append(f"生成时间: {now_str}")
    lines.append(f"视频数量: {len(sorted_items)}")
    lines.append("")

    lines.append("一、排序后的文件列表")
    lines.append("-" * 72)

    for index, item in enumerate(sorted_items, start=1):
        meta = item.metadata
        lines.append(f"{index}. 文件名: {meta.name}")
        lines.append(f"   时长: {format_seconds(meta.duration_seconds)}")
        lines.append(f"   creation_time: {meta.creation_time}")
        lines.append(f"   creation_time 来源: {meta.creation_time_source}")
        lines.append(f"   排序依据: {item.source}")

        if meta.video_stream:
            lines.append(
                "   视频流: "
                f"codec={meta.video_stream.codec_name}, "
                f"resolution={meta.video_stream.width}x{meta.video_stream.height}, "
                f"pix_fmt={meta.video_stream.pix_fmt}, "
                f"avg_frame_rate={meta.video_stream.avg_frame_rate}"
            )

        if meta.audio_stream:
            lines.append(
                "   音频流: "
                f"codec={meta.audio_stream.codec_name}, "
                f"sample_rate={meta.audio_stream.sample_rate}, "
                f"channels={meta.audio_stream.channels}"
            )
        else:
            lines.append("   音频流: 无")

        lines.append("")

    lines.append("二、时长汇总")
    lines.append("-" * 72)
    lines.append(f"所有片段时长总和: {format_seconds(total_input_duration)}")

    if output_duration_seconds is not None:
        lines.append(f"拼接后输出视频时长: {format_seconds(output_duration_seconds)}")
        lines.append(f"时长差值: {duration_diff:.3f} 秒")
        lines.append(
            f"是否在允许误差范围内一致: {'是' if duration_match else '否'} "
            f"(容差={duration_tolerance_seconds:.3f} 秒)"
        )
    else:
        lines.append("拼接后输出视频时长: 未生成或无法读取")

    lines.append("")

    lines.append("三、无损拼接兼容性检查")
    lines.append("-" * 72)
    lines.append(f"参考文件: {compatibility.reference_file}")
    lines.append(f"是否可直接 stream copy 拼接: {'是' if compatibility.compatible else '否'}")

    if compatibility.reasons:
        lines.append("不兼容原因:")
        for reason in compatibility.reasons:
            lines.append(f"  - {reason}")
    else:
        lines.append("未发现明显不兼容项。")

    lines.append("")
    lines.append("四、拼接执行结果")
    lines.append("-" * 72)
    lines.append(f"ffmpeg 是否成功执行: {'是' if ffmpeg_success else '否'}")
    lines.append(f"输出文件名: {output_video_name or '未生成'}")

    if deleted_files:
        lines.append("已删除的原始片段:")
        for name in deleted_files:
            lines.append(f"  - {name}")
    else:
        lines.append("已删除的原始片段: 无")

    if ffmpeg_stderr:
        preview = ffmpeg_stderr.strip()
        if len(preview) > 3000:
            preview = preview[:3000] + "\n...（日志已截断）"
        lines.append("")
        lines.append("五、ffmpeg 日志摘录")
        lines.append("-" * 72)
        lines.append(preview)

    lines.append("")
    return "\n".join(lines)