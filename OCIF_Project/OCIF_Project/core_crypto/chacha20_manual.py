# core_crypto/chacha20_manual.py
import struct
from core_crypto.utils import xor_bytes

def rotate(v, c):
    # Perform a 32-bit left rotate and mask to 32 bits to avoid
    # leaking higher bits when Python ints grow beyond 32 bits.
    return ((v << c) | (v >> (32 - c))) & 0xffffffff

def quarter_round(state, a, b, c, d):
    state[a] = (state[a] + state[b]) & 0xffffffff
    state[d] ^= state[a]
    state[d] = rotate(state[d], 16)

    state[c] = (state[c] + state[d]) & 0xffffffff
    state[b] ^= state[c]
    state[b] = rotate(state[b], 12)

    state[a] = (state[a] + state[b]) & 0xffffffff
    state[d] ^= state[a]
    state[d] = rotate(state[d], 8)

    state[c] = (state[c] + state[d]) & 0xffffffff
    state[b] ^= state[c]
    state[b] = rotate(state[b], 7)

def chacha20_block(key: bytes, counter: int, nonce: bytes) -> bytes:
    if len(key) != 32 or len(nonce) != 12:
        raise ValueError("invalid key/nonce length")
    constants = b"expand 32-byte k"
    state = list(struct.unpack('<4I', constants) + struct.unpack('<8I', key))
    # append counter and nonce (3 words)
    state = state[:12]
    state += [counter & 0xffffffff]
    state += list(struct.unpack('<3I', nonce))
    working = state.copy()
    for _ in range(10):
        quarter_round(working, 0,4,8,12)
        quarter_round(working, 1,5,9,13)
        quarter_round(working, 2,6,10,14)
        quarter_round(working, 3,7,11,15)
        quarter_round(working, 0,5,10,15)
        quarter_round(working, 1,6,11,12)
        quarter_round(working, 2,7,8,13)
        quarter_round(working, 3,4,9,14)
    out = [(working[i] + state[i]) & 0xffffffff for i in range(16)]
    return struct.pack('<16I', *out)

def chacha20_keystream(key: bytes, nonce: bytes, counter: int, length: int) -> bytes:
    out = b''
    block_num = 0
    while len(out) < length:
        block = chacha20_block(key, counter + block_num, nonce)
        out += block
        block_num += 1
    return out[:length]

def chacha20_xor(key: bytes, nonce: bytes, counter: int, plaintext: bytes) -> bytes:
    ks = chacha20_keystream(key, nonce, counter, len(plaintext))
    return xor_bytes(plaintext, ks)
