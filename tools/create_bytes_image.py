from PIL import Image
from toysupermarket.config import PROJECT_ROOT

def image_to_escpos_raster(path, max_width=400) -> bytes:
    """Convert an image to ESC/POS raster format (GS v 0)."""
    img = Image.open(path)
    img = img.convert("L")  # grayscale
    # Resize to printer width (max 50mm ~ 400px @ 203dpi)
    ratio = max_width / img.width
    img = img.resize((max_width, int(img.height * ratio)))
    img = img.convert("1")  # black & white (1-bit)

    width_bytes = (img.width + 7) // 8
    bitmap = bytearray()

    # ESC/POS raster command: GS v 0
    bitmap.extend(b"\x1d\x76\x30\x00")
    bitmap.extend((width_bytes % 256, width_bytes // 256, img.height % 256, img.height // 256))

    pixels = img.load()
    for y in range(img.height):
        for x_byte in range(width_bytes):
            byte = 0
            for bit in range(8):
                x = x_byte * 8 + bit
                if x < img.width and pixels[x, y] == 0:  # black pixel
                    byte |= 1 << (7 - bit)
            bitmap.append(byte)

    return bytes(bitmap)

# === Example usage ===
if __name__ == "__main__":
    image_path = PROJECT_ROOT / "assets/Unicorn's Cheerful Shopping Adventure.png"
    img_bytes = image_to_escpos_raster(image_path)
    image_name = image_path.stem

    # Save to file
    with open(PROJECT_ROOT / f"assets/image_bytes/{image_name}_raster.bin", "wb") as f:
        f.write(img_bytes)

    print(f"✅ Saved {image_name}_raster.bin ({len(img_bytes)} bytes)")
