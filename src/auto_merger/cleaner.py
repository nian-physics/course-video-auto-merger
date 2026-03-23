from __future__ import annotations

from pathlib import Path


def delete_files(paths: list[Path]) -> list[str]:
    deleted: list[str] = []

    for path in paths:
        if path.exists() and path.is_file():
            path.unlink()
            deleted.append(path.name)

    return deleted