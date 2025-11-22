# scenarios/extraction_demo.py
import json
import base64
from pdf_engine.pdf_extractor import extract_attachment_from_minimal_pdf, extract_metadata_b64
from pdf_engine.pdf_stego_image import extract_data_from_image
from branches.branch_manager import decrypt_section_for_branch

def demo_decrypt(pdf_path: str, privkey_path: str):
    # extract stego image
    tmp_img = "tmp_extracted.png"
    extract_attachment_from_minimal_pdf(pdf_path, tmp_img)
    # extract stego data (if present)
    try:
        stego = extract_data_from_image(tmp_img)
        print("Stego data (raw):", stego.decode('utf-8'))
    except Exception as e:
        print("No stego or error:", e)
    meta_b64 = extract_metadata_b64(pdf_path)
    if not meta_b64:
        raise ValueError("No package metadata in PDF")
    package_json = base64.b64decode(meta_b64).decode('utf-8')
    package = json.loads(package_json)
    plaintext = decrypt_section_for_branch(package, privkey_path)
    print("Decrypted plaintext for branch:", plaintext.decode('utf-8')[:400])
