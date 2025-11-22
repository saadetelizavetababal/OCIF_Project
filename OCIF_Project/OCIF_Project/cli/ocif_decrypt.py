# cli/ocif_decrypt.py
import argparse
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from pdf_engine.pdf_extractor import extract_attachment_from_minimal_pdf
from branches.branch_manager import decrypt_section_for_branch


def main():
    parser = argparse.ArgumentParser(description="OCIF Decrypt CLI")
    parser.add_argument("--pdf", required=True, help="Encrypted OCIF PDF")
    parser.add_argument("--privkey", required=True, help="Branch private key JSON")
    args = parser.parse_args()

    # 1) Extract raw attachment (contains encrypted package JSON)
    with NamedTemporaryFile(delete=False) as tmp:
        tmp_path = tmp.name

    extract_attachment_from_minimal_pdf(args.pdf, tmp_path)
    print(f"[OK] Extracted attachment -> {tmp_path}")

    # 2) Read extracted encrypted package
    package_json = Path(tmp_path).read_bytes().decode("utf-8")
    package = json.loads(package_json)

    # 3) Decrypt for this branch
    plaintext = decrypt_section_for_branch(package, args.privkey)

    # 4) Output to stdout (binary safe)
    import sys
    sys.stdout.buffer.write(plaintext)


if __name__ == "__main__":
    main()
