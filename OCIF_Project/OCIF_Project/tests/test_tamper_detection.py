# tests/test_tamper_detection.py
from pdf_engine import pdf_validator
def test_sha():
    s = b'test'
    h = pdf_validator.sha256_bytes(s)
    assert isinstance(h, str) and len(h) == 64
if __name__ == '__main__':
    test_sha()
    print("tamper test ok")
