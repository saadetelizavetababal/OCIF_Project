# pdf_engine/pdf_validator.py
import hashlib

def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()

def validate_metadata_hash(expected_hex: str, data: bytes) -> bool:
    return sha256_bytes(data) == expected_hex
