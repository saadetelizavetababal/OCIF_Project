# pdf_engine/pdf_stego_image.py
def _byte_to_bits(byte: int):
    return [(byte >> i) & 1 for i in range(7, -1, -1)]

def _bits_to_byte(bits):
    v = 0
    for b in bits:
        v = (v << 1) | b
    return v

def hide_data_in_image(input_image_path: str, output_image_path: str, secret_data: bytes):
    try:
        from PIL import Image
    except Exception as e:
        raise ImportError("Pillow is required for image steganography: install Pillow") from e
    img = Image.open(input_image_path)
    img = img.convert("RGB")
    pixels = img.load()
    width, height = img.size

    data_len = len(secret_data)
    header = data_len.to_bytes(4, 'big')
    full = header + secret_data

    bit_stream = []
    for byte in full:
        bit_stream.extend(_byte_to_bits(byte))

    total_pixels = width * height
    if len(bit_stream) > total_pixels * 3:
        raise ValueError("Secret data too large to hide in image")

    idx = 0
    for y in range(height):
        for x in range(width):
            if idx >= len(bit_stream):
                break
            r, g, b = pixels[x, y]
            new_r = (r & ~1) | (bit_stream[idx] if idx < len(bit_stream) else 0); idx += 1
            new_g = (g & ~1) | (bit_stream[idx] if idx < len(bit_stream) else 0); idx += 1
            new_b = (b & ~1) | (bit_stream[idx] if idx < len(bit_stream) else 0); idx += 1
            pixels[x, y] = (new_r, new_g, new_b)
        if idx >= len(bit_stream):
            break
    img.save(output_image_path, "PNG")
    return True

def extract_data_from_image(stego_image_path: str) -> bytes:
    try:
        from PIL import Image
    except Exception as e:
        raise ImportError("Pillow is required for image steganography: install Pillow") from e
    img = Image.open(stego_image_path)
    img = img.convert("RGB")
    pixels = img.load()
    width, height = img.size

    bits = []
    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            bits.append(r & 1)
            bits.append(g & 1)
            bits.append(b & 1)

    header_bits = bits[:32]
    header_bytes = []
    for i in range(0, 32, 8):
        header_bytes.append(_bits_to_byte(header_bits[i:i+8]))
    data_len = int.from_bytes(bytes(header_bytes), 'big')
    total_bits = 32 + data_len * 8
    if total_bits > len(bits):
        raise ValueError("image does not contain full payload")
    data_bits = bits[32:total_bits]
    out = bytearray()
    for i in range(0, len(data_bits), 8):
        out.append(_bits_to_byte(data_bits[i:i+8]))
    return bytes(out)
