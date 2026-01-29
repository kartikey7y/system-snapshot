"""Ed25519 signing and verification."""
import hashlib
import json
import binascii
from dataclasses import asdict
from ..snapshot.schema import Snapshot, Signature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.primitives import serialization


def sign_snapshot(snapshot: Snapshot, signing_key: Ed25519PrivateKey) -> Signature:
    """Sign a snapshot."""
    # Create a copy without signature for signing
    snapshot_dict = snapshot_to_dict(snapshot)
    snapshot_dict["signature"] = None
    
    # Serialize to JSON
    snapshot_json = json.dumps(snapshot_dict, sort_keys=True, default=str)
    
    # Hash the snapshot
    hash_obj = hashlib.sha256(snapshot_json.encode())
    hash_bytes = hash_obj.digest()
    hash_hex = hash_obj.hexdigest()
    
    # Sign the hash
    signature_bytes = signing_key.sign(hash_bytes)
    signature_hex = binascii.hexlify(signature_bytes).decode()
    
    # Get public key
    public_key = signing_key.public_key()
    public_key_bytes = public_key.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    public_key_hex = binascii.hexlify(public_key_bytes).decode()
    
    return Signature(
        public_key=public_key_hex,
        signature=signature_hex,
        hash=hash_hex,
    )


def verify_snapshot(snapshot: Snapshot, signature: Signature) -> bool:
    """Verify snapshot signature."""
    # Create a copy without signature for verification
    snapshot_dict = snapshot_to_dict(snapshot)
    snapshot_dict["signature"] = None
    
    # Serialize to JSON
    snapshot_json = json.dumps(snapshot_dict, sort_keys=True, default=str)
    
    # Hash the snapshot
    hash_obj = hashlib.sha256(snapshot_json.encode())
    hash_bytes = hash_obj.digest()
    hash_hex = hash_obj.hexdigest()
    
    # Verify hash matches
    if hash_hex != signature.hash:
        raise ValueError("Hash mismatch")
    
    # Verify signature
    public_key_bytes = binascii.unhexlify(signature.public_key)
    public_key = Ed25519PublicKey.from_public_bytes(public_key_bytes)
    
    signature_bytes = binascii.unhexlify(signature.signature)
    
    try:
        public_key.verify(signature_bytes, hash_bytes)
        return True
    except Exception as e:
        raise ValueError(f"Signature verification failed: {e}")


def add_signature_to_snapshot(snapshot: Snapshot, signing_key: Ed25519PrivateKey) -> Snapshot:
    """Add signature to snapshot."""
    signature = sign_snapshot(snapshot, signing_key)
    snapshot.signature = signature
    return snapshot


def snapshot_to_dict(snapshot):
    """Convert snapshot to dictionary."""
    return asdict(snapshot)
