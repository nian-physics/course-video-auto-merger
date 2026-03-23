from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class VideoFile:
    path: Path
    name: str
    size_bytes: int


@dataclass(frozen=True)
class StreamInfo:
    codec_type: str | None
    codec_name: str | None
    width: int | None = None
    height: int | None = None
    pix_fmt: str | None = None
    avg_frame_rate: str | None = None
    sample_rate: str | None = None
    channels: int | None = None


@dataclass(frozen=True)
class VideoMetadata:
    path: Path
    name: str
    size_bytes: int
    duration_seconds: float
    creation_time: str | None
    creation_time_source: str
    video_stream: StreamInfo | None
    audio_stream: StreamInfo | None
    raw_probe: dict[str, Any]


@dataclass(frozen=True)
class SortKeyResult:
    metadata: VideoMetadata
    sort_value: tuple
    source: str


@dataclass(frozen=True)
class CompatibilityCheckResult:
    compatible: bool
    reasons: list[str]
    reference_file: str | None
    
#  这里比上一轮多了几个很重要的对象：

# `StreamInfo`  
# 专门描述单个音频流或视频流的关键参数

# `VideoMetadata`  
# 这是后面真正的“业务核心数据”
# 以后排序、报告、拼接判断都围绕它转

# `SortKeyResult`  
# 不仅保存排序值，还保存“排序依据来自哪里”

# `CompatibilityCheckResult`  
# 用来告诉你“能不能无损拼”，以及不行的原因是什么

# 这一步的核心思想是：  
# 不要把“视频元数据”散落在一堆 dict 里到处传。  
# 要尽早把它结构化。