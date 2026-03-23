from __future__ import annotations

import mimetypes
import smtplib
from email.message import EmailMessage
from pathlib import Path

from .config import Settings


def send_email(
    settings: Settings,
    subject: str,
    body: str,
    attachments: list[Path] | None = None,
) -> None:
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = settings.gmail_sender
    msg["To"] = settings.gmail_receiver
    msg.set_content(body)

    for attachment_path in attachments or []:
        mime_type, _ = mimetypes.guess_type(str(attachment_path))
        if mime_type is None:
            maintype, subtype = "application", "octet-stream"
        else:
            maintype, subtype = mime_type.split("/", 1)

        data = attachment_path.read_bytes()
        msg.add_attachment(
            data,
            maintype=maintype,
            subtype=subtype,
            filename=attachment_path.name,
        )

    with smtplib.SMTP(settings.gmail_smtp_host, settings.gmail_smtp_port) as server:
        server.starttls()
        server.login(settings.gmail_sender, settings.gmail_app_password)
        server.send_message(msg)