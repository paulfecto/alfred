"""
Excel file utilities.
Handles encrypted Excel file decryption and safe loading.
"""

import io
from pathlib import Path
from typing import Union

import openpyxl
import msoffcrypto
from openpyxl import Workbook


def decrypt_excel(file_path: Union[str, Path], password: str) -> Workbook:
    """
    Decrypt a password-protected Excel file and return workbook.

    Args:
        file_path: Path to the encrypted Excel file
        password: Password for decryption

    Returns:
        openpyxl Workbook object

    Raises:
        ValueError: If decryption fails
        FileNotFoundError: If file doesn't exist
    """
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    try:
        with open(file_path, "rb") as f:
            office_file = msoffcrypto.OfficeFile(f)
            office_file.load_key(password=password)

            decrypted = io.BytesIO()
            office_file.decrypt(decrypted)
            decrypted.seek(0)

            return openpyxl.load_workbook(decrypted, data_only=True)
    except Exception as e:
        raise ValueError(f"Failed to decrypt {file_path.name}: {e}")


def load_workbook_safe(file_path: Union[str, Path], password: str = None) -> Workbook:
    """
    Load an Excel workbook, with optional decryption.

    Args:
        file_path: Path to the Excel file
        password: Optional password for encrypted files

    Returns:
        openpyxl Workbook object
    """
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    # Try loading directly first
    try:
        return openpyxl.load_workbook(file_path, data_only=True)
    except Exception:
        # If direct load fails and we have a password, try decryption
        if password:
            return decrypt_excel(file_path, password)
        raise


def is_encrypted(file_path: Union[str, Path]) -> bool:
    """
    Check if an Excel file is encrypted.

    Args:
        file_path: Path to the Excel file

    Returns:
        True if file is encrypted, False otherwise
    """
    file_path = Path(file_path)

    try:
        with open(file_path, "rb") as f:
            office_file = msoffcrypto.OfficeFile(f)
            return office_file.is_encrypted()
    except Exception:
        return False
