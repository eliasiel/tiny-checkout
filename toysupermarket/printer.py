import subprocess
from toysupermarket.config import PRINTER_NAME, STORE_NAME, RECEIPT_LOGO

class Printer:
    def __init__(self, printer_name=None):
        self.printer_name = printer_name or PRINTER_NAME

    def clear_queue(self):
        """Clear all pending jobs for this printer."""
        try:
            subprocess.run(
                ["cancel", "-a", self.printer_name],
                check=True
            )
            print(f"Cleared queue for printer '{self.printer_name}'.")
        except subprocess.CalledProcessError as e:
            print("Error clearing printer queue:", e)

    def initialize_printer(self):
        """Send ESC @ to initialize printer."""
        try:
            subprocess.run(
                ["lp", "-d", self.printer_name, "-o", "raw"],
                input=b"\x1b@",  # ESC @
                check=True
            )
            print("Printer initialized.")
        except subprocess.CalledProcessError as e:
            print("Error initializing printer:", e)

    def load_image_bytes(self, filepath: str) -> bytes:
        """Load pre-converted ESC/POS raster image bytes from file."""
        try:
            with open(filepath, "rb") as f:
                data = f.read()
            print(f"Loaded image bytes from {filepath} ({len(data)} bytes).")
            return data
        except Exception as e:
            print(f"Error loading image bytes from {filepath}: {e}")
            return b""

    def prepare_data(self, selected_products):
        """Prepare ESC/POS data with products and receipt layout."""
        lines = [b"\x1b@"]  # Initialize printer

        # Header / store name
        store_logo = (
            "==============================\r\n"
            f"      {STORE_NAME}\r\n"
            "==============================\r\n"
        )
        lines.append(store_logo.encode('utf-8'))
        lines.append(b"\r\n")

        subtotal = 0.0
        for product in selected_products:
            name = product['product_name']
            price = product['price']

            # Convert price safely
            try:
                price_value = float(str(price).replace('₪', '').replace(',', '').strip())
            except Exception:
                price_value = 0.0
            subtotal += price_value

            # Format with dots
            dots = '.' * max(0, 24 - len(name) - len(str(price)))
            line = f"{name} {dots} {price}\r\n"
            lines.append(line.encode('utf-8'))

        lines.append(b"\r\n")
        subtotal_line = f"SUBTOTAL: {subtotal:.2f}\r\n"
        lines.append(subtotal_line.encode('utf-8'))
        lines.append(b"\r\n")

        # Footer
        thank_you = "**THANK YOU FOR BUYING!**\r\n"
        lines.append(thank_you.encode('utf-8'))
        image_logo=self.load_image_bytes(RECEIPT_LOGO)
        lines.append(image_logo)
        lines.append(b"\r\n")

        # Feed and cut
        lines.append(b"\x1b\x64\x02")  # Feed 2 lines
        lines.append(b"\x1dV\x00")     # Full cut

        return b''.join(lines)

    def print_data(self, selected_products):
        """Clear queue and send print data."""
        self.clear_queue()  # Clear any old print jobs
        data = self.prepare_data(selected_products)
        try:
            subprocess.run(
                ["lp", "-d", self.printer_name, "-o", "raw"],
                input=data,
                check=True
            )
            print("Sent multi-line ESC/POS data to printer.")
        except subprocess.CalledProcessError as e:
            print("Error printing:", e)
