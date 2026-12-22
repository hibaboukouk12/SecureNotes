
from crypto.gcm import encrypt_gcm, decrypt_gcm
from cryptography.exceptions import InvalidTag
import os
import pytest


def test_gcm_encrypts_and_decrypts():
    key = os.urandom(32)
    message = b"Bonjour, ceci est mon premier test AES GCM !"

    nonce, encrypted = encrypt_gcm(message, key)
    decrypted = decrypt_gcm(nonce, encrypted, key)

    assert decrypted == message


def test_gcm_detects_tampering():
    key = os.urandom(32)
    message = b"Message a proteger"

    nonce, encrypted = encrypt_gcm(message, key)

    tampered = bytearray(encrypted)
    tampered[0] ^= 1

    with pytest.raises(InvalidTag):
        decrypt_gcm(nonce, bytes(tampered), key)
