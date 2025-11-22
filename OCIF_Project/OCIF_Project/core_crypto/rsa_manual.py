# core_crypto/rsa_manual.py
# Educational RSA implementation with Miller-Rabin prime test.
# Not production secure. Use Python's cryptography libs in real use.

import secrets
import random
import math
from core_crypto.utils import int_to_bytes, bytes_to_int

def is_probable_prime(n: int, k: int = 8) -> bool:
    if n < 2:
        return False
    small_primes = [2,3,5,7,11,13,17,19,23,29]
    for p in small_primes:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for _ in range(k):
        a = secrets.randbelow(n - 3) + 2
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True

def generate_large_prime(bits: int) -> int:
    if bits < 16:
        raise ValueError("bit length too small")
    while True:
        p = secrets.randbits(bits) | (1 << (bits - 1)) | 1
        if is_probable_prime(p):
            return p

def egcd(a: int, b: int):
    if b == 0:
        return (a, 1, 0)
    else:
        g, y, x = egcd(b, a % b)
        return (g, x, y - (a // b) * x)

def modinv(a: int, m: int) -> int:
    g, x, y = egcd(a, m)
    if g != 1:
        raise ValueError("modinv does not exist")
    return x % m

class RSAKeyPair:
    def __init__(self, n: int, e: int, d: int):
        self.n = n
        self.e = e
        self.d = d

    def public(self):
        return {'n': self.n, 'e': self.e}

    def private(self):
        return {'n': self.n, 'd': self.d}

def rsa_generate(bits: int = 2048) -> RSAKeyPair:
    p = generate_large_prime(bits // 2)
    q = generate_large_prime(bits // 2)
    n = p * q
    phi = (p - 1) * (q - 1)
    e = 65537
    if math.gcd(e, phi) != 1:
        e = 3
        while math.gcd(e, phi) != 1:
            e += 2
    d = modinv(e, phi)
    return RSAKeyPair(n, e, d)

def rsa_encrypt(message: bytes, pub: dict) -> bytes:
    m_int = bytes_to_int(message)
    n = pub['n']
    e = pub['e']
    if m_int >= n:
        raise ValueError("message too large for modulus")
    c = pow(m_int, e, n)
    clen = (n.bit_length() + 7) // 8
    return int_to_bytes(c, clen)

def rsa_decrypt(ciphertext: bytes, priv: dict) -> bytes:
    c_int = bytes_to_int(ciphertext)
    n = priv['n']
    d = priv['d']
    m = pow(c_int, d, n)
    mlen = (m.bit_length() + 7) // 8
    return int_to_bytes(m, mlen)
