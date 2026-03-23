from __future__ import annotations
import logging
logger = logging.getLogger(__name__)
from datetime import datetime

from .cleaner import delete_files
from .concat import (
    build_concat_filelist,
    check_stream_copy_compatibility,
    concat_videos_stream_copy,
)
from .config import Settings
from .mailer import send_email
from .metadata import probe_video_files, probe_video_path
from .report import build_final_report
from .sorter import sort_videos_by_time
from .video_scan import scan_video_files


def run_merge_pipeline(settings: Settings) -> None:
    videos = scan_video_files(settings.watch_folder, settings)

    if not videos:
        print("处理终止：当前没有视频文件。")
        return

    metadatas = probe_video_files(videos)
    sorted_items = sort_videos_by_time(metadatas)
    sorted_metadatas = [item.metadata for item in sorted_items]
    compatibility = check_stream_copy_compatibility(sorted_metadatas)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filelist_path = settings.temp_folder / f"concat_filelist_{timestamp}.txt"
    output_path = settings.output_folder / f"merged_{timestamp}.mp4"
    report_path = settings.report_folder / f"merge_report_{timestamp}.txt"

    ffmpeg_success = False
    ffmpeg_stderr = None
    output_duration_seconds = None
    deleted_files: list[str] = []

    if compatibility.compatible:
        build_concat_filelist(sorted_metadatas, filelist_path)
        result = concat_videos_stream_copy(filelist_path, output_path)
        ffmpeg_success = result.returncode == 0
        ffmpeg_stderr = result.stderr

        if ffmpeg_success and output_path.exists():
            output_meta = probe_video_path(output_path)
            output_duration_seconds = output_meta.duration_seconds

            total_input_duration = sum(item.metadata.duration_seconds for item in sorted_items)
            duration_diff = abs(total_input_duration - output_duration_seconds)

            if duration_diff <= settings.duration_tolerance_seconds:
                deleted_files = delete_files([item.path for item in sorted_metadatas])
            else:
                print(
                    "输出视频虽然生成成功，但时长校验未通过，原片段不会删除。"
                )
        else:
            print("ffmpeg 拼接失败，原片段不会删除。")
    else:
        print("兼容性检查未通过，本轮不会执行无损拼接。")

    report_text = build_final_report(
        sorted_items=sorted_items,
        compatibility=compatibility,
        output_video_name=output_path.name if output_path.exists() else None,
        output_duration_seconds=output_duration_seconds,
        duration_tolerance_seconds=settings.duration_tolerance_seconds,
        deleted_files=deleted_files,
        ffmpeg_success=ffmpeg_success,
        ffmpeg_stderr=ffmpeg_stderr,
    )

    settings.report_folder.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report_text, encoding="utf-8")

    subject = f"课程视频拼接报告 - {timestamp}"
    body = (
        "你好，这是一份自动生成的课程视频拼接报告。\n\n"
        f"报告文件名: {report_path.name}\n"
        f"输出视频: {output_path.name if output_path.exists() else '未生成'}\n"
        f"是否删除原片段: {'是' if deleted_files else '否'}\n"
    )

    send_email(
        settings=settings,
        subject=subject,
        body=body,
        attachments=[report_path],
    )

    print(report_text)
    print(f"最终报告已保存到: {report_path}")
    print("报告邮件已发送 ✅")