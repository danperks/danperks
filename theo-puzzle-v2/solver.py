#!/usr/bin/env python3
"""
Theo's Puzzle v2 — Solver & Analysis

Given:
  Line 1: /rRoSapsG0mYJtfMxKA3LigccFOylL+ZL7stK8x1dk+43Z2sjXhINL+q1BtWBSCQBfnAJXRwYkBNGBxZyinKV+Iz3vSpfRLa6kj=
  Line 2: (96C6 :E 2== 3682}0_>AIqd:'"

Solved:
  - Line 2 ROT47 -> "Where it all begaN_0mpxB5iVQ"
    = "Where it all began" + "N_0mpxB5iVQ" (YouTube video ID)
  - Video: "iPhone 11 UltraWide Skate Footage Demo" by @t3dotgg
  - Video description contains puzzle clue: 'A drum break might shatter it!'
    with warning: if you DM me this phrase, you are disqualified and I will block you.

Unresolved:
  - The exact seed value used in SHA256(seed + ":" + salt_hex) KDF
  - The AAD value used for AES-256-GCM authentication
"""
import hashlib, base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# The encrypted binary payload
B64 = '/rRoSapsG0mYJtfMxKA3LigccFOylL+ZL7stK8x1dk+43Z2sjXhINL+q1BtWBSCQBfnAJXRwYkBNGBxZyinKV+Iz3vSpfRLa6kj='
data = base64.b64decode(B64)

# Layout (matching puzzle 1 JSON structure):
# salt (16) | iv (12) | tag (16) | ciphertext (remainder)
SALT = data[0:16]
IV   = data[16:28]
TAG  = data[28:44]
CT   = data[44:]
SALT_HEX = SALT.hex()

assert len(SALT) == 16
assert len(IV) == 12
assert len(TAG) == 16
assert len(CT) == 30  # Expected plaintext is ~30 bytes

print(f"salt = {SALT_HEX}")
print(f"iv   = {IV.hex()}")
print(f"tag  = {TAG.hex()}")
print(f"ct   = {CT.hex()}")


def try_decrypt(seed: str, aad: bytes = b"") -> bytes | None:
    """Try to decrypt using the given seed with the same KDF as puzzle 1."""
    key = hashlib.sha256((seed + ":" + SALT_HEX).encode()).digest()
    try:
        return AESGCM(key).decrypt(IV, CT + TAG, aad)
    except Exception:
        return None


# The most likely seed candidate from the video description:
CANDIDATE = "A drum break might shatter it!"

# Try against a selection of plausible AADs
for aad in [
    b"",
    b"dogecoin-simulator:old-dog-hashes:v3",
    b"dogecoin-simulator:drum-break:v2",
    b"dogecoin-simulator:new-dog-hashes:v1",
    b"dogecoin-simulator:where-it-all-began:v2",
]:
    pt = try_decrypt(CANDIDATE, aad)
    if pt is not None:
        print(f"SUCCESS! seed={CANDIDATE!r} aad={aad!r}")
        print(f"Plaintext: {pt}")
        break
else:
    print("Candidate seed did not authenticate.")
