# core_crypto/kdf.py
import hmac
import hashlib

def simple_pbkdf2(password: bytes, salt: bytes, iterations: int, dklen: int) -> bytes:
    """
    Simple PBKDF2-like KDF for demonstration only.
    """
    def prf(key, data):
        return hmac.new(key, data, hashlib.sha256).digest()

    derived = b''
    block_index = 1
    while len(derived) < dklen:
        U = prf(password, salt + block_index.to_bytes(4, 'big'))
        T = U
        for _ in range(iterations - 1):
            U = prf(password, U)
            T = bytes(x ^ y for x, y in zip(T, U))
        derived += T
        block_index += 1
    return derived[:dklen]

def hkdf_extract(salt: bytes, ikm: bytes) -> bytes:
    return hmac.new(salt if salt else b'\x00'*32, ikm, hashlib.sha256).digest()

def hkdf_expand(prk: bytes, info: bytes, length: int) -> bytes:
    okm = b''
    t = b''
    counter = 1
    while len(okm) < length:
        t = hmac.new(prk, t + info + bytes([counter]), hashlib.sha256).digest()
        okm += t
        counter += 1
    return okm[:length]
