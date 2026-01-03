#!/usr/bin/env python3
"""
KakaoTalk Message Reader
Decrypts and reads messages from KakaoTalk Mac database.
"""
import hashlib
import base64
import subprocess
import json
from pathlib import Path
from datetime import datetime


def get_device_uuid():
    """Get the Mac's hardware UUID."""
    result = subprocess.run(
        ["ioreg", "-d2", "-c", "IOPlatformExpertDevice"],
        capture_output=True, text=True
    )
    for line in result.stdout.split('\n'):
        if 'IOPlatformUUID' in line:
            return line.split('"')[-2]
    raise Exception("Could not get device UUID")


def pbkdf2(password: bytes, salt: bytes):
    return hashlib.pbkdf2_hmac("sha256", password, salt, 100000, 128)


def hashedDeviceUUID(uuid: str):
    uuid_bytes = uuid.encode("ascii")
    return base64.b64encode(
        hashlib.sha1(uuid_bytes).digest() + hashlib.sha256(uuid_bytes).digest()
    ).decode("ascii")


def getDatabaseName(userId: int, uuid: str):
    hawawa = ".".join([
        ".", "F", str(userId), "A", "F",
        "".join(reversed(uuid)), ".", "|",
    ])
    return pbkdf2(
        hawawa.encode("ascii"),
        "".join(reversed(hashedDeviceUUID(uuid))).encode("ascii")
    ).hex()[28:28+78]


def getSecureKey(userId: int, uuid: str):
    hawawa = "F".join([
        "A", hashedDeviceUUID(uuid), "|", "F",
        uuid[:5], "H", str(userId), "|", uuid[7:]
    ])
    return pbkdf2(
        "".join(reversed(hawawa)).encode("ascii"),
        uuid[int(len(uuid) * 0.3):].encode("ascii")
    ).hex()


def find_user_id_from_cache():
    """Try to find user ID from cache database."""
    import sqlite3
    cache_path = Path.home() / "Library/Containers/com.kakao.KakaoTalkMac/Data/Library/Caches/Cache.db"

    if not cache_path.exists():
        return None

    conn = sqlite3.connect(str(cache_path))
    cursor = conn.cursor()
    cursor.execute("SELECT request_key FROM cfurl_cache_response WHERE request_key LIKE '%bzm-capi%'")

    for row in cursor.fetchall():
        url = row[0]
        if '/client/' in url:
            parts = url.split('/client/')
            if len(parts) > 1:
                user_id = parts[1].split('/')[0]
                if user_id.isdigit():
                    conn.close()
                    return int(user_id)

    conn.close()
    return None


def find_database():
    """Find the active KakaoTalk database."""
    base_path = Path.home() / "Library/Containers/com.kakao.KakaoTalkMac/Data/Library/Application Support/com.kakao.KakaoTalkMac"

    # Find the largest database file (most likely active)
    db_files = []
    for f in base_path.iterdir():
        if f.is_file() and len(f.name) == 78:  # Database name length
            db_files.append((f, f.stat().st_size))

    if db_files:
        db_files.sort(key=lambda x: x[1], reverse=True)
        return db_files[0][0]

    return None


def read_messages(limit=100, chat_id=None):
    """Read messages from KakaoTalk database."""
    from pysqlcipher3 import dbapi2 as sqlite

    uuid = get_device_uuid()
    user_id = find_user_id_from_cache()

    if not user_id:
        print("Could not find user ID automatically")
        return []

    print(f"Found user ID: {user_id}")
    print(f"Device UUID: {uuid}")

    db_path = find_database()
    if not db_path:
        print("Could not find KakaoTalk database")
        return []

    print(f"Database: {db_path.name}")

    # Verify database name matches
    expected_name = getDatabaseName(user_id, uuid)
    if db_path.name != expected_name:
        print(f"Warning: Database name mismatch")
        print(f"  Expected: {expected_name}")
        print(f"  Found: {db_path.name}")

    secure_key = getSecureKey(user_id, uuid)
    print(f"Secure key generated: {secure_key[:32]}...")

    try:
        conn = sqlite.connect(str(db_path))
        cursor = conn.cursor()

        # Set the encryption key
        cursor.execute(f"PRAGMA key = \"x'{secure_key}'\"")

        # Try different cipher compatibility modes
        for compat in [4, 3, 2, 1]:
            try:
                cursor.execute(f"PRAGMA cipher_compatibility = {compat}")
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                tables = cursor.fetchall()
                if tables:
                    print(f"Success with cipher_compatibility = {compat}")
                    print(f"Tables found: {[t[0] for t in tables]}")
                    break
            except Exception as e:
                continue
        else:
            print("Could not decrypt database with any compatibility mode")
            conn.close()
            return []

        # Read messages
        query = "SELECT * FROM NTChatMessage ORDER BY rowid DESC LIMIT ?"
        cursor.execute(query, (limit,))
        messages = cursor.fetchall()

        conn.close()
        return messages

    except Exception as e:
        print(f"Error reading database: {e}")
        return []


def main():
    print("=" * 60)
    print("KakaoTalk Message Reader")
    print("=" * 60)

    messages = read_messages(limit=50)

    if messages:
        print(f"\nFound {len(messages)} messages:")
        for msg in messages[:10]:
            print(f"  - {msg}")
    else:
        print("\nNo messages found or could not decrypt database")


if __name__ == "__main__":
    main()
