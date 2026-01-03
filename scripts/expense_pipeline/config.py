"""
Configuration module for Expense Pipeline.
Handles environment variables and application settings.
"""

import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Gmail Configuration - NO DEFAULT VALUES for security
    gmail_user: str = Field(default="", alias="GMAIL_USER")
    gmail_app_password: str = Field(default="", alias="GMAIL_APP_PASSWORD")

    # Excel Configuration - NO DEFAULT VALUES for security
    excel_password: str = Field(default="", alias="EXCEL_PASSWORD")

    # Directory Configuration
    expense_dir: Path = Field(
        default=Path("/Users/paulfecto/Downloads/expensis 2025"),
        alias="EXPENSE_DIR"
    )

    # API Configuration
    api_title: str = "Expense Pipeline API"
    api_version: str = "1.0.0"
    api_description: str = "Modular expense file processing and analysis"

    # CORS - explicit origins only (no wildcards for security)
    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ]

    class Config:
        # Load from root .env file (alfred/.env)
        env_file = Path(__file__).parent.parent.parent / ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


class EmailSenderConfig:
    """Email sender configurations for each provider."""

    SENDERS = {
        "hyundai": {
            "name": "현대카드",
            "from_address": "webmaster@hcs.com",
            "subject_contains": "현대카드",
            "target_filename": "2025 현대카드.xlsx",
        },
        "kakao_personal": {
            "name": "카카오뱅크(개인통장)",
            "from_address": "no-reply@mail.kakaobank.com",
            "subject_contains": "거래내역",
            "filename_contains": "N2948060697",
            "target_filename": "카카오뱅크(개인통장).xlsx",
        },
        "kakao_business": {
            "name": "카카오뱅크(사업자통장)",
            "from_address": "no-reply@mail.kakaobank.com",
            "subject_contains": "거래내역",
            "filename_contains": "N4582030764",
            "target_filename": "카카오뱅크(사업자통장).xlsx",
        },
    }

    @classmethod
    def get_sender(cls, key: str) -> Optional[dict]:
        return cls.SENDERS.get(key)

    @classmethod
    def get_all_senders(cls) -> dict:
        return cls.SENDERS


class FileConfig:
    """File path configurations for each provider."""

    @staticmethod
    def get_file_paths(expense_dir: Path) -> dict[str, Path]:
        return {
            "samsung": expense_dir / "2025 삼성카드.xlsx",
            "hyundai": expense_dir / "2025 현대카드.xlsx",
            "kakao_personal": expense_dir / "카카오뱅크(개인통장).xlsx",
            "kakao_business": expense_dir / "카카오뱅크(사업자통장).xlsx",
        }


# Global settings instance
settings = Settings()
