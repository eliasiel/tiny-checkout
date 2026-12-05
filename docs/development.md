# Development

## Safe host-side validation

Run `python -m unittest discover -s tests -v` from the project root. These tests use only the standard library and application modules that can be isolated from GUI/hardware imports. They do not invoke the launcher, power off a device, scan a tag, or print a real receipt.

The original `nfc_*test.py` / diagnostic scripts are manual Pi troubleshooting utilities, not automated regression tests. Machine-specific versions and their logs remain local and ignored. `nfc_spi.py` is the retained command-line scan entry point; run it only on the configured Pi. `NFC_TIMEOUT=15 python nfc_spi.py` limits that diagnostic scan to 15 seconds; an unset or zero timeout waits until interrupted.

## Optional artwork and barcode tools

```sh
python -m pip install -r requirements-tools.txt
python create_bytes_image.py
```

The image converter writes the receipt raster under `assets/image_bytes/`. Review the source image and width before regenerating it. `print_bar_code.py` generates Code 128 labels and sends them to `TOY_PRINTER`; running it performs a real print operation.

## Configuration and privacy

- `TOY_CATALOG`: catalog filename, relative to the project or absolute.
- `TOY_VOICE_DIR`: directory used for standard `assets/voices/...` catalog entries and UI prompts.
- `TOY_PRINTER`: CUPS queue name.
- `TOY_STORE_NAME`: receipt header.
- `TOY_RECEIPT_LOGO`: receipt raster path.
- `EMOJI_API_KEY`: optional emoji lookup credential, used only by the product editor.

Do not commit credentials or `.env` files. NFC logs include tag identifiers, so logs are excluded from Git. The checkout is a play interaction and must not be used to collect real financial information.

## Preserved environment

The pinned Raspberry Pi requirements were retained rather than upgraded during cleanup. Optional image/label dependencies are separated into `requirements-tools.txt`. Updating dependencies or moving to another Pi/Python version requires installation and hardware validation on that target.

Keypad mappings from the original setup are kept in [KEYMAP.txt](KEYMAP.txt); their keycodes depend on the desktop/input configuration.
