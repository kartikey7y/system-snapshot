"""Key pair generation and management."""
import os
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.primitives import serialization


def get_keys_dir():
    """Get keys directory path."""
    home = os.path.expanduser("~")
    return Path(home) / ".system_snapshot" / "keys"


def ensure_keys_dir():
    """Ensure keys directory exists with proper permissions."""
    keys_dir = get_keys_dir()
    keys_dir.mkdir(parents=True, exist_ok=True)
    
    # Set permissions to 700 (owner read/write/execute only)
    if os.name != "nt":  # Unix-like systems
        os.chmod(keys_dir, 0o700)
    
    return keys_dir


def generate_keypair():
    """Generate a new Ed25519 key pair."""
    private_key = Ed25519PrivateKey.generate()
    public_key = private_key.public_key()
    return private_key, public_key


def load_or_generate_keypair():
    """Load existing key pair or generate new one."""
    keys_dir = ensure_keys_dir()
    private_key_path = keys_dir / "private_key"
    public_key_path = keys_dir / "public_key"
    
    if private_key_path.exists() and public_key_path.exists():
        # Load existing keys
        try:
            with open(private_key_path, "rb") as f:
                private_key = serialization.load_pem_private_key(
                    f.read(),
                    password=None,
                )
            
            with open(public_key_path, "rb") as f:
                public_key = serialization.load_pem_public_key(f.read())
            
            return private_key, public_key
        except Exception:
            pass
    
    # Generate new keys
    private_key, public_key = generate_keypair()
    
    # Save keys
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    
    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    
    with open(private_key_path, "wb") as f:
        f.write(private_pem)
    
    with open(public_key_path, "wb") as f:
        f.write(public_pem)
    
    # Set permissions on private key to 600
    if os.name != "nt":  # Unix-like systems
        os.chmod(private_key_path, 0o600)
    
    return private_key, public_key


def load_public_key():
    """Load public key from disk."""
    keys_dir = get_keys_dir()
    public_key_path = keys_dir / "public_key"
    
    if not public_key_path.exists():
        raise FileNotFoundError("Public key not found")
    
    with open(public_key_path, "rb") as f:
        return serialization.load_pem_public_key(f.read())
