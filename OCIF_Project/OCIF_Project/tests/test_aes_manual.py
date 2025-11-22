# tests/test_aes_manual.py
from core_crypto import aes_manual
def test_aes_ctr_roundtrip():
    key = b'\x01'*32
    nonce = b'\x00'*8
    pt = b"Example plaintext for AES-CTR mode testing." * 2
    ct = aes_manual.aes256_ctr_encrypt(key, nonce, pt)
    pt2 = aes_manual.aes256_ctr_decrypt(key, nonce, ct)
    assert pt2 == pt
if __name__ == '__main__':
    test_aes_ctr_roundtrip()
    print("aes ctr test ok")
