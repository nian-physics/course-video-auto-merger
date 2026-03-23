from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from .models import SortKeyResult, VideoMetadata


def _parse_creation_time(value: str | None) -> datetime | None:
    if not value:
        return None

    value = value.strip()

    try:
        normalized = value.replace("Z", "+00:00")
        return datetime.fromisoformat(normalized)
    except ValueError:
        pass

    try:
        timestamp = float(value)
        return datetime.fromtimestamp(timestamp, tz=timezone.utc)
    except ValueError:
        pass

    return None


def _filename_fallback_key(path: Path) -> tuple:
    return (path.name.lower(),)


def build_sort_key(metadata: VideoMetadata) -> SortKeyResult:
    parsed_dt = _parse_creation_time(metadata.creation_time)

    if parsed_dt is not None:
        return SortKeyResult(
            metadata=metadata,
            sort_value=(0, parsed_dt.timestamp(), metadata.name.lower()),
            source=metadata.creation_time_source,
        )

    return SortKeyResult(
        metadata=metadata,
        sort_value=(1, *_filename_fallback_key(metadata.path)),
        source="filename:natural_fallback",
    )


def sort_videos_by_time(metadatas: list[VideoMetadata]) -> list[SortKeyResult]:
    items = [build_sort_key(item) for item in metadatas]
    items.sort(key=lambda x: x.sort_value)
    return items