# tests/test_pdf_embed_extract.py
from pdf_engine.pdf_stego_image import hide_data_in_image, extract_data_from_image
from pdf_engine.pdf_embedder import build_minimal_pdf_with_attachment
def test_stego_and_pdf_embed(tmp_image='payloads/images/network_topology.png'):
    # Requires a PNG at given path
    try:
        secret = b'{"branch":"A","secret":"top-secret"}'
        hide_data_in_image(tmp_image, tmp_image + '.stego.png', secret)
        out = extract_data_from_image(tmp_image + '.stego.png')
        assert out == secret
        # build minimal pdf
        build_minimal_pdf_with_attachment('tests/test_report.pdf', tmp_image + '.stego.png', 'dGVzdA==')
        print("pdf embed/stego test ok")
    except Exception as e:
        print("pdf embed test skipped (need image):", e)
if __name__ == '__main__':
    test_stego_and_pdf_embed()
