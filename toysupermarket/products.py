import csv
from pathlib import Path
from toysupermarket.config import CATALOG_PATH, VOICE_DIR, project_path

class Products:
    def __init__(self, catalog_path=None):
        self.catalog_path = Path(catalog_path) if catalog_path is not None else CATALOG_PATH
        self.name = None
        self.price = None
        self.sound = None  # Placeholder for sound, if needed
        self.emoji = None  # Placeholder for emoji, if needed
        self.products = []
        self.load_products()


    def get_products(self):
        return {key: [row[key] for row in self.products] for key in self.products[0].keys()} if self.products else {}

    def load_products(self):

        with self.catalog_path.open( newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                sound = row.get('sound_path', '')
                if sound:
                    path = Path(sound)
                    if not path.is_absolute():
                        path = VOICE_DIR / path.name if path.parent.as_posix() == 'assets/voices' else project_path(path)
                    row['sound_path'] = str(path)
                self.products.append(row)

    def get_images(self):
        return { row['emoji']: row['barcode'] for row in self.products}

    def get_product(self, barcode):
        for row in self.products:
            if row['barcode'] == str(barcode):
                return row
        return None

    def get_product_by_barcode(self, barcode):
        for row in self.products:
            if row['barcode'] == str(barcode):
                return row
        return None
