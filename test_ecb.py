
from crypto.ecb import encrypt_ecb
import os

def test_ecb_reveals_repeated_blocks():
    key = os.urandom(32)
    block = b"A" * 16
    message = block + block + block

    encrypted = encrypt_ecb(message, key)

    blocks = [
        encrypted[i:i+16]
        for i in range(0, len(encrypted), 16)
    ]

    assert blocks[0] == blocks[1]
    assert blocks[1] == blocks[2]
