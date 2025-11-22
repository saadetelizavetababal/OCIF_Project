# pdf_engine/pdf_embedder.py
from pathlib import Path
import base64

def build_minimal_pdf_with_attachment(output_pdf: str, image_path: str, payload_b64: str):
    # image_bytes not used in this minimal builder; keep path param for API compatibility
    payload_bytes = base64.b64decode(payload_b64)

    pdf = f"""%PDF-1.7
1 0 obj
<< /Type /Catalog /Pages 2 0 R /Names << /EmbeddedFiles << /Names [(payload) 5 0 R] >> >> >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /Resources << >> /MediaBox [0 0 612 792] /Contents 4 0 R >>
endobj
4 0 obj
<< /Length 44 >>
stream
BT
/F1 24 Tf
50 700 Td
(OCIF stego PDF) Tj
ET
endstream
endobj
5 0 obj
<<
/Type /EmbeddedFile
/Length {len(payload_bytes)}
>>
stream
"""

    pdf_bytes = pdf.encode("latin1") + payload_bytes + b"\nendstream\nendobj\nxref\n0 6\n0000000000 65535 f \n"

    # Write xref + trailer
    startxref = len(pdf_bytes)
    trailer = f"""trailer
<< /Size 6 /Root 1 0 R >>
startxref
{startxref}
%%EOF
"""

    final_pdf = pdf_bytes + trailer.encode("latin1")

    Path(output_pdf).write_bytes(final_pdf)
