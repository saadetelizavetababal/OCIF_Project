# cli/ocif_encrypt.py
import argparse
from pathlib import Path
import json
import base64

from branches.branch_manager import load_pubkeys, build_multi_section_payload
from pdf_engine.pdf_stego_image import hide_data_in_image
from pdf_engine.pdf_embedder import build_minimal_pdf_with_attachment


def build_sections_from_manifest(manifest: dict):
    """bundle.json içeriğini okuyup branch→bytes plaintext map döndürür."""
    sections = {}

    for branch, items in manifest.items():
        collected = {"texts": {}, "images": {}, "bins": {}}

        # Textler
        for tname, tpath in items.get("texts", {}).items():
            collected["texts"][tname] = Path(tpath).read_text(encoding="utf-8")

        # Görseller
        for iname, ipath in items.get("images", {}).items():
            b = Path(ipath).read_bytes()
            collected["images"][iname] = base64.b64encode(b).decode("ascii")

        # Bin dosyalar
        for bname, bpath in items.get("bins", {}).items():
            b = Path(bpath).read_bytes()
            collected["bins"][bname] = base64.b64encode(b).decode("ascii")

        # JSON → bytes
        sections[branch] = json.dumps(collected).encode("utf-8")

    return sections


def main():
    parser = argparse.ArgumentParser(description="OCIF Encrypt CLI")
    parser.add_argument("--pdf", required=True, help="Cover PDF file")
    parser.add_argument("--image", required=True, help="Cover PNG file")
    parser.add_argument("--out", required=True, help="Output PDF path")
    parser.add_argument("--bundle-config", required=True, help="bundle.json path")
    parser.add_argument("--pubkey-dir", required=True, help="Branch public keys directory")
    parser.add_argument("--stego-config", help="Optional stego config")

    args = parser.parse_args()

    # Load bundle.json
    bundle_path = Path(args.bundle_config)
    manifest = json.loads(bundle_path.read_text(encoding="utf-8"))

    # Build per-branch plaintext sections (BYTES!)
    sections = build_sections_from_manifest(manifest)

    # Load branch public keys
    branch_pubkeys = load_pubkeys(args.pubkey_dir)

    # Encrypt sections into multi-section payload
    package = build_multi_section_payload(sections, branch_pubkeys)
    package_json = json.dumps(package)
    package_b64 = base64.b64encode(package_json.encode("utf-8")).decode("ascii")

    # Optional stego image (PNG içine JSON göm)
    stego_image = args.image
    if args.stego_config:
        stego_data = json.loads(Path(args.stego_config).read_text(encoding="utf-8"))
        stego_json = json.dumps(stego_data).encode("utf-8")

        stego_image = args.image + ".stego.png"
        hide_data_in_image(args.image, stego_image, stego_json)

    # Build final PDF with embedded attachment + stego image
    build_minimal_pdf_with_attachment(args.out, stego_image, package_b64)

    print(f"[OK] Encrypted OCIF PDF generated: {args.out}")


if __name__ == "__main__":
    main()
