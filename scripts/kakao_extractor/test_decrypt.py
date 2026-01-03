#!/usr/bin/env python3
"""Test different decryption configurations for KakaoTalk database."""
from pysqlcipher3 import dbapi2 as sqlite
import hashlib
import base64

# Known values
USER_ID = 259586730
UUID = "C193BEBE-90D1-5CA1-8563-68A05003BC1A"
DB_PATH = "/Users/paulfecto/Library/Containers/com.kakao.KakaoTalkMac/Data/Library/Application Support/com.kakao.KakaoTalkMac/a45a031124cf74027516f22dacb78a0022368fb5f245b7843ed6c7674fd65cedb4dbdfce50d9be"

def pbkdf2(password: bytes, salt: bytes):
    return hashlib.pbkdf2_hmac("sha256", password, salt, 100000, 128)

def hashedDeviceUUID(uuid: str):
    uuid_bytes = uuid.encode("ascii")
    return base64.b64encode(
        hashlib.sha1(uuid_bytes).digest() + hashlib.sha256(uuid_bytes).digest()
    ).decode("ascii")

def getSecureKey(userId: int, uuid: str):
    hawawa = "F".join([
        "A", hashedDeviceUUID(uuid), "|", "F",
        uuid[:5], "H", str(userId), "|", uuid[7:]
    ])
    return pbkdf2(
        "".join(reversed(hawawa)).encode("ascii"),
        uuid[int(len(uuid) * 0.3):].encode("ascii")
    ).hex()

secure_key = getSecureKey(USER_ID, UUID)
print(f"Secure Key: {secure_key[:64]}...")
print(f"Key length: {len(secure_key)} chars = {len(secure_key)//2} bytes")

# Try different configurations
configs = [
    # Format 1: hex key with x prefix
    {"key": f"x'{secure_key}'", "desc": "Hex key with x prefix"},
    # Format 2: raw hex
    {"key": secure_key, "desc": "Raw hex string"},
    # Format 3: first 64 chars (32 bytes)
    {"key": f"x'{secure_key[:64]}'", "desc": "First 32 bytes hex"},
    # Format 4: blob format
    {"key": secure_key, "desc": "As blob", "blob": True},
]

for config in configs:
    print(f"\n--- Testing: {config['desc']} ---")
    try:
        conn = sqlite.connect(DB_PATH)
        cursor = conn.cursor()

        if config.get('blob'):
            key_bytes = bytes.fromhex(config['key'])
            cursor.execute(f"PRAGMA key = ?", (key_bytes,))
        else:
            cursor.execute(f"PRAGMA key = \"{config['key']}\"")

        # Try different cipher settings
        for compat in [None, 4, 3, 2, 1]:
            for page_size in [None, 4096, 1024, 8192]:
                try:
                    if compat:
                        cursor.execute(f"PRAGMA cipher_compatibility = {compat}")
                    if page_size:
                        cursor.execute(f"PRAGMA cipher_page_size = {page_size}")

                    cursor.execute("SELECT count(*) FROM sqlite_master")
                    count = cursor.fetchone()[0]

                    if count > 0:
                        print(f"  SUCCESS! compat={compat}, page_size={page_size}, tables={count}")
                        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                        tables = [t[0] for t in cursor.fetchall()]
                        print(f"  Tables: {tables[:5]}")
                        conn.close()
                        exit(0)
                except Exception as e:
                    pass

        conn.close()
    except Exception as e:
        print(f"  Error: {e}")

print("\n--- No working configuration found ---")
