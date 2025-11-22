# scenarios/report_generator.py
import json
import base64
from pathlib import Path
from payloads.combined_payload_builder import build_payload
from branches.branch_manager import build_multi_section_payload
from pdf_engine.pdf_stego_image import hide_data_in_image
from pdf_engine.pdf_embedder import build_minimal_pdf_with_attachment

def generate_ocif_report(output_pdf_path: str, pdf_path: str, bundle: dict, branch_pubkeys: dict, stego_data_per_branch: dict = None):
    """
    Encrypts the payload for each branch, optionally embeds in a cover PDF/image using LSB stego.
    - output_pdf_path: path to output PDF
    - pdf_path: path to cover PDF/image
    - bundle: per-branch manifest
    - branch_pubkeys: public keys of branches
    - stego_data_per_branch: optional mapping of branch->data to embed in image
    """

    # 1) Build per-branch plaintext sections as bytes
    sections = {}
    for branch, items in bundle.items():
        collected = {'texts':{}, 'images':{}, 'bins':{}}
        for tname, tpath in items.get('texts', {}).items():
            collected['texts'][tname] = Path(tpath).read_text(encoding="utf-8")
        for iname, ipath in items.get('images', {}).items():
            b = Path(ipath).read_bytes()
            collected['images'][iname] = base64.b64encode(b).decode('ascii')
        for bname, bpath in items.get('bins', {}).items():
            b = Path(bpath).read_bytes()
            collected['bins'][bname] = base64.b64encode(b).decode('ascii')
        sections[branch] = json.dumps(collected).encode('utf-8')

    # 2) Build package with per-branch encrypted sections
    package = build_multi_section_payload(sections, branch_pubkeys)

    # 3) Stego: embed optional data into image
    stego_image_path = pdf_path
    if stego_data_per_branch:
        stego_json = json.dumps(stego_data_per_branch).encode('utf-8')
        stego_image_path = Path(pdf_path).with_suffix(".stego.png")
        hide_data_in_image(pdf_path, stego_image_path, stego_json)

    # 4) Convert encrypted package to base64
    package_json = json.dumps(package)
    package_b64 = base64.b64encode(package_json.encode('utf-8')).decode('ascii')

    # 5) Embed base64 package as PDF attachment
    build_minimal_pdf_with_attachment(output_pdf_path, stego_image_path, package_b64)

    return output_pdf_path

# --- Optional: standalone attach function ---
def attach_payload_to_pdf(pdf_path: str, payload_bytes: bytes, out_path: str):
    """
    Minimal PDF attachment function if needed independently.
    Just wraps payload bytes into the PDF using build_minimal_pdf_with_attachment.
    """
    build_minimal_pdf_with_attachment(out_path, pdf_path, base64.b64encode(payload_bytes).decode('ascii'))
