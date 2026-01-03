"""
Email service.
Handles Gmail IMAP operations for downloading expense files.
"""

import imaplib
import logging
import email as email_lib
from email.header import decode_header
from email.utils import parsedate_to_datetime
from datetime import datetime
from pathlib import Path
from typing import Optional
from dataclasses import dataclass

from ..config import settings, EmailSenderConfig

logger = logging.getLogger(__name__)


@dataclass
class DownloadedFile:
    """Information about a downloaded file."""
    source: str
    filename: str
    target_path: Path
    email_subject: str
    email_date: datetime
    file_size: int


class EmailService:
    """Service for downloading expense files from Gmail."""

    IMAP_SERVER = "imap.gmail.com"
    IMAP_PORT = 993

    def __init__(
        self,
        email: Optional[str] = None,
        password: Optional[str] = None,
    ):
        """
        Initialize email service.

        Args:
            email: Gmail address (uses settings if not provided)
            password: Gmail app password (uses settings if not provided)
        """
        self.email = email or settings.gmail_user
        self.password = password or settings.gmail_app_password
        self._mail: Optional[imaplib.IMAP4_SSL] = None

    def connect(self) -> bool:
        """
        Connect to Gmail IMAP server.

        Returns:
            True if connection successful

        Raises:
            ValueError: If credentials not configured
            ConnectionError: If connection fails
        """
        if not self.password:
            raise ValueError("Gmail app password not configured")

        try:
            self._mail = imaplib.IMAP4_SSL(self.IMAP_SERVER, self.IMAP_PORT)
            self._mail.login(self.email, self.password)
            return True
        except Exception as e:
            raise ConnectionError(f"Failed to connect to Gmail: {e}")

    def disconnect(self):
        """Disconnect from Gmail."""
        if self._mail:
            try:
                self._mail.logout()
            except imaplib.IMAP4.error as e:
                logger.debug(f"IMAP logout error (usually safe to ignore): {e}")
            except Exception as e:
                logger.warning(f"Unexpected error during disconnect: {e}")
            self._mail = None

    def _decode_header_value(self, value: str) -> str:
        """Decode email header value."""
        if not value:
            return ""

        decoded_parts = decode_header(value)
        result = ""
        for text, charset in decoded_parts:
            if isinstance(text, bytes):
                result += text.decode(charset or "utf-8", errors="ignore")
            else:
                result += text
        return result

    def download_expense_files(
        self,
        download_dir: Optional[Path] = None,
        search_limit: int = 100,
    ) -> list[DownloadedFile]:
        """
        Download expense files from Gmail.

        Args:
            download_dir: Directory to save files (uses settings if not provided)
            search_limit: Number of recent emails to search

        Returns:
            List of DownloadedFile objects
        """
        download_dir = download_dir or settings.expense_dir
        download_dir.mkdir(parents=True, exist_ok=True)

        if not self._mail:
            self.connect()

        # Select All Mail folder
        self._mail.select('"[Gmail]/All Mail"')

        # Search all emails
        status, messages = self._mail.search(None, "ALL")
        if status != "OK":
            return []

        all_ids = messages[0].split()

        # Track latest email per source
        latest_emails: dict[str, tuple] = {}  # source -> (email_id, date, attachment, subject)

        # Search through recent emails
        for eid in all_ids[-search_limit:]:
            try:
                status, msg_data = self._mail.fetch(eid, "(RFC822)")
                if status != "OK":
                    continue

                msg = email_lib.message_from_bytes(msg_data[0][1])
                from_addr = msg.get("From", "").lower()
                subject = self._decode_header_value(msg.get("Subject", ""))
                date_str = msg.get("Date", "")

                # Extract attachments
                for part in msg.walk():
                    content_disposition = part.get("Content-Disposition", "")
                    if "attachment" not in content_disposition:
                        continue

                    filename = part.get_filename()
                    if not filename:
                        continue

                    # Decode filename
                    decoded_filename = self._decode_header_value(filename)

                    if not decoded_filename.endswith((".xlsx", ".xls")):
                        continue

                    # Check against our sender patterns
                    for source, config in EmailSenderConfig.get_all_senders().items():
                        if config["from_address"].lower() not in from_addr:
                            continue
                        if config["subject_contains"] not in subject:
                            continue

                        # Check filename pattern if specified
                        if "filename_contains" in config:
                            if config["filename_contains"] not in decoded_filename:
                                continue

                        # Parse date
                        try:
                            email_date = parsedate_to_datetime(date_str)
                        except (TypeError, ValueError) as e:
                            logger.debug(f"Could not parse date '{date_str}': {e}, using current time")
                            email_date = datetime.now()

                        # Keep latest email per source
                        if source not in latest_emails or email_date > latest_emails[source][1]:
                            attachment_data = {
                                "filename": decoded_filename,
                                "data": part.get_payload(decode=True),
                                "target_filename": config["target_filename"],
                            }
                            latest_emails[source] = (eid, email_date, attachment_data, subject)

            except imaplib.IMAP4.error as e:
                logger.warning(f"IMAP error processing email {eid}: {e}")
                continue
            except Exception as e:
                logger.error(f"Unexpected error processing email {eid}: {e}")
                continue

        # Download files
        downloaded: list[DownloadedFile] = []

        for source, (eid, email_date, attachment, subject) in latest_emails.items():
            target_path = download_dir / attachment["target_filename"]

            # Save file
            with open(target_path, "wb") as f:
                f.write(attachment["data"])

            downloaded.append(DownloadedFile(
                source=source,
                filename=attachment["target_filename"],
                target_path=target_path,
                email_subject=subject,
                email_date=email_date,
                file_size=len(attachment["data"]),
            ))

        return downloaded

    def get_available_sources(self) -> list[str]:
        """Get list of sources that can be downloaded from email."""
        return list(EmailSenderConfig.get_all_senders().keys())

    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()
        return False
