from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    watch_folder: Path
    output_folder: Path
    report_folder: Path
    log_folder: Path
    temp_folder: Path

    video_extensions: tuple[str, ...]

    stable_seconds: int
    poll_interval_seconds: int
    stable_rounds_required: int
    duration_tolerance_seconds: float

    gmail_smtp_host: str
    gmail_smtp_port: int
    gmail_sender: str
    gmail_app_password: str
    gmail_receiver: str


def _get_required(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


def load_settings() -> Settings:
    video_extensions = tuple(
        ext.strip().lower()
        for ext in _get_required("VIDEO_EXTENSIONS").split(",")
        if ext.strip()
    )

    return Settings(
        watch_folder=Path(_get_required("WATCH_FOLDER")),
        output_folder=Path(_get_required("OUTPUT_FOLDER")),
        report_folder=Path(_get_required("REPORT_FOLDER")),
        log_folder=Path(_get_required("LOG_FOLDER")),
        temp_folder=Path(_get_required("TEMP_FOLDER")),
        video_extensions=video_extensions,
        stable_seconds=int(_get_required("STABLE_SECONDS")),
        poll_interval_seconds=int(_get_required("POLL_INTERVAL_SECONDS")),
        stable_rounds_required=int(_get_required("STABLE_ROUNDS_REQUIRED")),
        duration_tolerance_seconds=float(_get_required("DURATION_TOLERANCE_SECONDS")),
        gmail_smtp_host=_get_required("GMAIL_SMTP_HOST"),
        gmail_smtp_port=int(_get_required("GMAIL_SMTP_PORT")),
        gmail_sender=_get_required("GMAIL_SENDER"),
        gmail_app_password=_get_required("GMAIL_APP_PASSWORD"),
        gmail_receiver=_get_required("GMAIL_RECEIVER"),
    )