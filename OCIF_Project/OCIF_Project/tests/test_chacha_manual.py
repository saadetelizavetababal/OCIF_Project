# tests/test_chacha_manual.py
from core_crypto import chacha20_manual
def test_chacha_roundtrip():
    key = b'\x00'*32
    nonce = b'\x00'*12
    pt = b"Attack at dawn" * 4
    ct = chacha20_manual.chacha20_xor(key, nonce, 1, pt)
    pt2 = chacha20_manual.chacha20_xor(key, nonce, 1, ct)
    assert pt2 == pt
if __name__ == '__main__':
    test_chacha_roundtrip()
    print("chacha test ok")
