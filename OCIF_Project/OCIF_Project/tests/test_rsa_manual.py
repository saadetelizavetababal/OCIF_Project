# tests/test_rsa_manual.py
from core_crypto import rsa_manual
def test_rsa_roundtrip():
    kp = rsa_manual.rsa_generate(1024)
    pub = kp.public()
    priv = kp.private()
    msg = b"hello rsa"
    c = rsa_manual.rsa_encrypt(msg, pub)
    m = rsa_manual.rsa_decrypt(c, priv)
    assert m == msg
if __name__ == '__main__':
    test_rsa_roundtrip()
    print("rsa test ok")
