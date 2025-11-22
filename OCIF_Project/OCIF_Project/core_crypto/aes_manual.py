# core_crypto/aes_manual.py
# Educational AES-256 core primitives + AES-CTR wrapper using those primitives.
# Decryption of block (inv ops) omitted for brevity; CTR mode is symmetric so encryption used for decrypt.

from typing import List
from core_crypto.utils import xor_bytes
# S-box and RCON arrays (standard)
SBOX = [
0x63,0x7c,0x77,0x7b,0xf2,0x6b,0x6f,0xc5,0x30,0x01,0x67,0x2b,0xfe,0xd7,0xab,0x76,
0xca,0x82,0xc9,0x7d,0xfa,0x59,0x47,0xf0,0xad,0xd4,0xa2,0xaf,0x9c,0xa4,0x72,0xc0,
0xb7,0xfd,0x93,0x26,0x36,0x3f,0xf7,0xcc,0x34,0xa5,0xe5,0xf1,0x71,0xd8,0x31,0x15,
0x04,0xc7,0x23,0xc3,0x18,0x96,0x05,0x9a,0x07,0x12,0x80,0xe2,0xeb,0x27,0xb2,0x75,
0x09,0x83,0x2c,0x1a,0x1b,0x6e,0x5a,0xa0,0x52,0x3b,0xd6,0xb3,0x29,0xe3,0x2f,0x84,
0x53,0xd1,0x00,0xed,0x20,0xfc,0xb1,0x5b,0x6a,0xcb,0xbe,0x39,0x4a,0x4c,0x58,0xcf,
0xd0,0xef,0xaa,0xfb,0x43,0x4d,0x33,0x85,0x45,0xf9,0x02,0x7f,0x50,0x3c,0x9f,0xa8,
0x51,0xa3,0x40,0x8f,0x92,0x9d,0x38,0xf5,0xbc,0xb6,0xda,0x21,0x10,0xff,0xf3,0xd2,
0xcd,0x0c,0x13,0xec,0x5f,0x97,0x44,0x17,0xc4,0xa7,0x7e,0x3d,0x64,0x5d,0x19,0x73,
0x60,0x81,0x4f,0xdc,0x22,0x2a,0x90,0x88,0x46,0xee,0xb8,0x14,0xde,0x5e,0x0b,0xdb,
0xe0,0x32,0x3a,0x0a,0x49,0x06,0x24,0x5c,0xc2,0xd3,0xac,0x62,0x91,0x95,0xe4,0x79,
0xe7,0xc8,0x37,0x6d,0x8d,0xd5,0x4e,0xa9,0x6c,0x56,0xf4,0xea,0x65,0x7a,0xae,0x08,
0xba,0x78,0x25,0x2e,0x1c,0xa6,0xb4,0xc6,0xe8,0xdd,0x74,0x1f,0x4b,0xbd,0x8b,0x8a,
0x70,0x3e,0xb5,0x66,0x48,0x03,0xf6,0x0e,0x61,0x35,0x57,0xb9,0x86,0xc1,0x1d,0x9e,
0xe1,0xf8,0x98,0x11,0x69,0xd9,0x8e,0x94,0x9b,0x1e,0x87,0xe9,0xce,0x55,0x28,0xdf,
0x8c,0xa1,0x89,0x0d,0xbf,0xe6,0x42,0x68,0x41,0x99,0x2d,0x0f,0xb0,0x54,0xbb,0x16
]

RCON = [
0x00000000,
0x01000000,0x02000000,0x04000000,0x08000000,0x10000000,0x20000000,0x40000000,0x80000000,0x1b000000,0x36000000
]

def sub_word(word: int) -> int:
    return (
        (SBOX[(word >> 24) & 0xff] << 24) |
        (SBOX[(word >> 16) & 0xff] << 16) |
        (SBOX[(word >> 8) & 0xff] << 8) |
        (SBOX[word & 0xff])
    )

def rot_word(word: int) -> int:
    return ((word << 8) | (word >> 24)) & 0xffffffff

def key_expansion(key: bytes) -> List[int]:
    Nk = 8
    Nr = 14
    w = []
    for i in range(Nk):
        w.append(int.from_bytes(key[4*i:4*i+4], 'big'))
    for i in range(Nk, 4*(Nr+1)):
        temp = w[i-1]
        if i % Nk == 0:
            temp = sub_word(rot_word(temp)) ^ RCON[i//Nk]
        elif Nk > 6 and i % Nk == 4:
            # For AES-256 (Nk=8) perform the extra SubWord on every
            # fourth word as part of the key schedule.
            temp = sub_word(temp)
        w.append(w[i - Nk] ^ temp)
    return w

def add_round_key(state: List[int], round_key_words: List[int]):
    for i in range(4):
        state[i] ^= round_key_words[i]

def sub_bytes(state: List[int]):
    for i in range(4):
        s = state[i]
        b0 = SBOX[(s >> 24) & 0xff]
        b1 = SBOX[(s >> 16) & 0xff]
        b2 = SBOX[(s >> 8) & 0xff]
        b3 = SBOX[s & 0xff]
        state[i] = (b0 << 24) | (b1 << 16) | (b2 << 8) | b3

def shift_rows(state: List[int]):
    m = [[0]*4 for _ in range(4)]
    for c in range(4):
        word = state[c]
        m[0][c] = (word >> 24) & 0xff
        m[1][c] = (word >> 16) & 0xff
        m[2][c] = (word >> 8) & 0xff
        m[3][c] = word & 0xff
    for r in range(4):
        m[r] = m[r][r:] + m[r][:r]
    for c in range(4):
        state[c] = (m[0][c] << 24) | (m[1][c] << 16) | (m[2][c] << 8) | m[3][c]

def xtime(a):
    return ((a << 1) ^ 0x1b) & 0xff if (a & 0x80) else (a << 1) & 0xff

def mix_single_column(a):
    t = a[0] ^ a[1] ^ a[2] ^ a[3]
    u = a[0]
    a[0] ^= t ^ xtime(a[0] ^ a[1])
    a[1] ^= t ^ xtime(a[1] ^ a[2])
    a[2] ^= t ^ xtime(a[2] ^ a[3])
    a[3] ^= t ^ xtime(a[3] ^ u)

def mix_columns(state: List[int]):
    m = [[0]*4 for _ in range(4)]
    for c in range(4):
        word = state[c]
        m[0][c] = (word >> 24) & 0xff
        m[1][c] = (word >> 16) & 0xff
        m[2][c] = (word >> 8) & 0xff
        m[3][c] = word & 0xff
    for c in range(4):
        col = [m[r][c] for r in range(4)]
        mix_single_column(col)
        for r in range(4):
            m[r][c] = col[r]
    for c in range(4):
        state[c] = (m[0][c] << 24) | (m[1][c] << 16) | (m[2][c] << 8) | m[3][c]

def bytes_to_state(block: bytes) -> List[int]:
    return [int.from_bytes(block[4*c:4*c+4], 'big') for c in range(4)]

def state_to_bytes(state: List[int]) -> bytes:
    out = b''
    for c in range(4):
        out += state[c].to_bytes(4, 'big')
    return out

def aes_encrypt_block(block: bytes, round_keys: List[int]) -> bytes:
    state = bytes_to_state(block)
    Nr = 14
    add_round_key(state, round_keys[0:4])
    for rnd in range(1, Nr):
        sub_bytes(state)
        shift_rows(state)
        mix_columns(state)
        add_round_key(state, round_keys[4*rnd:4*(rnd+1)])
    sub_bytes(state)
    shift_rows(state)
    add_round_key(state, round_keys[4*Nr:4*(Nr+1)])
    return state_to_bytes(state)

def aes256_ctr_encrypt(key: bytes, nonce: bytes, plaintext: bytes, initial_counter: int = 1) -> bytes:
    if len(key) != 32:
        raise ValueError("key must be 32 bytes for AES-256")
    if len(nonce) != 8:
        raise ValueError("nonce must be 8 bytes")
    round_keys = key_expansion(key)
    out = b''
    blocks = (len(plaintext) + 15) // 16
    for i in range(blocks):
        counter = (initial_counter + i) & 0xffffffffffffffff
        counter_block = nonce + counter.to_bytes(8, 'big')
        keystream = aes_encrypt_block(counter_block, round_keys)
        chunk = plaintext[16*i:16*(i+1)]
        out += bytes(a ^ b for a, b in zip(chunk, keystream[:len(chunk)]))
    return out

def aes256_ctr_decrypt(key: bytes, nonce: bytes, ciphertext: bytes, initial_counter: int = 1) -> bytes:
    return aes256_ctr_encrypt(key, nonce, ciphertext, initial_counter)
