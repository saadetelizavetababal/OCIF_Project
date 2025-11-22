# core_crypto/utils.py
from typing import Tuple

def xor_bytes(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))

def pad_pkcs7(data: bytes, block_size: int = 16) -> bytes:
    pad_len = block_size - (len(data) % block_size)
    return data + bytes([pad_len]) * pad_len

def unpad_pkcs7(data: bytes) -> bytes:
    if not data:
        return data
    pad_len = data[-1]
    if pad_len < 1 or pad_len > len(data):
        raise ValueError("invalid padding")
    return data[:-pad_len]

def hexdump(b: bytes) -> str:
    return b.hex()

def int_to_bytes(i: int, length: int = None) -> bytes:
    if i == 0:
        return b'\x00' if length is None else (b'\x00' * length)
    if length is None:
        length = (i.bit_length() + 7) // 8
    return i.to_bytes(length, 'big')

def bytes_to_int(b: bytes) -> int:
    return int.from_bytes(b, 'big')
