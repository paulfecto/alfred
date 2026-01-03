#!/usr/bin/env python3
"""
KakaoTalk User ID Finder
Brute-forces user ID to match the encrypted database filename.
"""
import hashlib
import base64
import os
from pathlib import Path


def pbkdf2(password: bytes, salt: bytes):
    return hashlib.pbkdf2_hmac("sha256", password, salt, 100000, 128)


def hashedDeviceUUID(uuid: str):
    uuid_bytes = uuid.encode("ascii")
    return base64.b64encode(
        hashlib.sha1(uuid_bytes).digest() + hashlib.sha256(uuid_bytes).digest()
    ).decode("ascii")


def getDatabaseName(userId: int, uuid: str):
    hawawa = ".".join([
        ".",
        "F",
        str(userId),
        "A",
        "F",
        "".join(reversed(uuid)),
        ".",
        "|",
    ])

    return pbkdf2(
        hawawa.encode("ascii"),
        "".join(reversed(hashedDeviceUUID(uuid))).encode("ascii")
    ).hex()[28:28+78]


def getSecureKey(userId: int, uuid: str):
    hawawa = "F".join([
        "A",
        hashedDeviceUUID(uuid),
        "|",
        "F",
        uuid[:5],
        "H",
        str(userId),
        "|",
        uuid[7:]
    ])

    return pbkdf2(
        "".join(reversed(hawawa)).encode("ascii"),
        uuid[int(len(uuid) * 0.3):].encode("ascii")
    ).hex()


def find_user_id():
    # Device UUID
    uuid = "C193BEBE-90D1-5CA1-8563-68A05003BC1A"

    # Target database filename (the active one - 90MB)
    target_db_name = "a45a031124cf74027516f22dacb78a0022368fb5f245b7843ed6c7674fd65cedb4dbdfce50d9be"

    # Potential user IDs found from plist and cache
    potential_ids = [
        # From AlertKakaoIDsList in plist (most likely)
        25411718, 344940307, 388584983, 366369712,
        # From cache
        10008141, 10034520, 100522582, 100662816, 101068170, 101995754,
        10233253, 102480478, 102644501, 10376475, 104130371, 10460088,
        10460663, 10470730, 104930952, 105323916, 105326220
    ]

    print(f"Target database: {target_db_name}")
    print(f"Device UUID: {uuid}")
    print(f"Testing {len(potential_ids)} potential user IDs...\n")

    for user_id in potential_ids:
        generated = getDatabaseName(user_id, uuid)
        if generated == target_db_name:
            print(f"✅ FOUND! User ID: {user_id}")
            print(f"   Database name: {generated}")
            secure_key = getSecureKey(user_id, uuid)
            print(f"   Secure key: {secure_key[:32]}...")
            return user_id, secure_key
        else:
            print(f"❌ {user_id}: {generated[:40]}...")

    print("❌ User ID not found in tested candidates")
    return None, None


if __name__ == "__main__":
    find_user_id()
