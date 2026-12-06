import subprocess
import io
from PIL import Image
import barcode
from barcode.writer import ImageWriter

from toysupermarket.config import PRINTER_NAME

def generate_barcode_image(data: str) -> bytes:
    """Generate a barcode image and convert to ESC/POS raster format."""
    # Generate barcode image in memory
    ean = barcode.get_barcode_class('code128')
    code = ean(data, writer=ImageWriter())
    buffer = io.BytesIO()
    code.write(buffer, options={"module_height": 10, "font_size": 8})
    buffer.seek(0)
    img = Image.open(buffer).convert("1")  # Convert to black/white

    # Convert image to ESC/POS raster format
    width_bytes = (img.width + 7) // 8
    bitmap = bytearray()

    # ESC/POS command: GS v 0
    bitmap.extend(b"\x1d\x76\x30\x00")
    bitmap.extend((width_bytes % 256, width_bytes // 256, img.height % 256, img.height // 256))

    pixels = img.load()
    for y in range(img.height):
        for x_byte in range(width_bytes):
            byte = 0
            for bit in range(8):
                x = x_byte * 8 + bit
                if x < img.width and pixels[x, y] == 0:
                    byte |= 1 << (7 - bit)
            bitmap.append(byte)

    return bytes(bitmap)

def print_barcode(data: str):
    try:
        esc_init = b"\x1b@"  # Initialize printer
        esc_feed_cut = b"\x1b\x64\x02\x1dV\x00"  # Feed & cut
        image_data = generate_barcode_image(data)
        payload = esc_init + image_data + esc_feed_cut

        subprocess.run(
            ["lp", "-d", PRINTER_NAME, "-o", "raw"],
            input=payload,
            check=True
        )
        print(f"✅ Printed barcode: {data}")
    except Exception as e:
        print(f"❌ Error printing barcode: {e}")

if __name__ == "__main__":
    print_barcode("123456789012")
