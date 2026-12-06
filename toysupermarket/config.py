"""Portable paths and optional environment overrides for the Raspberry Pi app."""
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def project_path(value):
    path = Path(value).expanduser()
    return path if path.is_absolute() else PROJECT_ROOT / path


CATALOG_PATH = project_path(os.environ.get("TOY_CATALOG", "data/products.csv"))
VOICE_DIR = project_path(os.environ.get("TOY_VOICE_DIR", "assets/voices"))
PRINTER_NAME = os.environ.get("TOY_PRINTER", "CLA58")
STORE_NAME = os.environ.get("TOY_STORE_NAME", "TOY SUPERMARKET")
RECEIPT_LOGO = project_path(os.environ.get(
    "TOY_RECEIPT_LOGO", "assets/image_bytes/Unicorn's_Cheerful_Shopping_Adventure_raster.bin"
))
