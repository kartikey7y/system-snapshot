"""AES-256-GCM encryption."""
import json
import base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend
import os


def encrypt_snapshot(data: bytes, password: str):
    """Encrypt data with AES-256-GCM."""
    # Generate salt
    salt = os.urandom(16)
    
    # Derive key using PBKDF2
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
        backend=default_backend(),
    )
    key = kdf.derive(password.encode())
    
    # Create cipher
    aesgcm = AESGCM(key)
    
    # Generate nonce
    nonce = os.urandom(12)
    
    # Encrypt
    ciphertext = aesgcm.encrypt(nonce, data, None)
    
    return {
        "ciphertext": ciphertext,
        "nonce": nonce,
        "salt": salt,
    }


def decrypt_snapshot(encrypted_data: dict, password: str) -> bytes:
    """Decrypt data with AES-256-GCM."""
    ciphertext = encrypted_data["ciphertext"]
    nonce = encrypted_data["nonce"]
    salt = encrypted_data["salt"]
    
    # Derive key using PBKDF2
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
        backend=default_backend(),
    )
    key = kdf.derive(password.encode())
    
    # Create cipher
    aesgcm = AESGCM(key)
    
    # Decrypt
    plaintext = aesgcm.decrypt(nonce, ciphertext, None)
    
    return plaintext


def encrypt_snapshot_json(json_str: str, password: str) -> str:
    """Encrypt snapshot JSON."""
    encrypted = encrypt_snapshot(json_str.encode(), password)
    
    encrypted_json = {
        "ciphertext": base64.b64encode(encrypted["ciphertext"]).decode(),
        "nonce": base64.b64encode(encrypted["nonce"]).decode(),
        "salt": base64.b64encode(encrypted["salt"]).decode(),
    }
    
    return json.dumps(encrypted_json)


def decrypt_snapshot_json(encrypted_json_str: str, password: str) -> str:
    """Decrypt snapshot JSON."""
    encrypted_data = json.loads(encrypted_json_str)
    
    encrypted = {
        "ciphertext": base64.b64decode(encrypted_data["ciphertext"]),
        "nonce": base64.b64decode(encrypted_data["nonce"]),
        "salt": base64.b64decode(encrypted_data["salt"]),
    }
    
    plaintext = decrypt_snapshot(encrypted, password)
    return plaintext.decode()
