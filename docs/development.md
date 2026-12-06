# Development

## Safe host-side validation

Run `python -m unittest discover -s tests -v` from the project root. These tests use only the standard library and application modules that can be isolated from GUI/hardware imports. They do not invoke the launcher, power off a device, scan a tag, or print a real receipt.

The original `nfc_*test.py` / diagnostic scripts are manual Pi troubleshooting utilities, not automated regression tests. Machine-specific versions and their logs remain local and ignored. `tiny_checkout/nfc_spi.py` is the retained command-line scan entry point; run it only on the configured Pi. `NFC_TIMEOUT=15 python -m tiny_checkout.nfc_spi` limits that diagnostic scan to 15 seconds; an unset or zero timeout waits until interrupted.

## Optional artwork and barcode tools

```sh
python -m pip install -r requirements/tools.txt
python -m tools.create_bytes_image
```

The image converter writes the receipt raster under `assets/image_bytes/`. Review the source image and width before regenerating it. `tools/print_bar_code.py` generates Code 128 labels and sends them to `TOY_PRINTER`; running it performs a real print operation.

## Configuration and privacy

- `TOY_CATALOG`: catalog filename, relative to the project or absolute.
- `TOY_VOICE_DIR`: directory used for standard `assets/voices/...` catalog entries and UI prompts.
- `TOY_PRINTER`: CUPS queue name.
- `TOY_STORE_NAME`: receipt header.
- `TOY_RECEIPT_LOGO`: receipt raster path.
- `EMOJI_API_KEY`: optional emoji lookup credential, used only by the product editor.

Do not commit credentials or `.env` files. NFC logs include tag identifiers, so logs are excluded from Git. The checkout is a play interaction and must not be used to collect real financial information.

## Preserved environment

The pinned Raspberry Pi requirements were retained rather than upgraded during cleanup. Optional image/label dependencies are separated into `requirements/tools.txt`. Updating dependencies or moving to another Pi/Python version requires installation and hardware validation on that target.

Keypad mappings from the original setup are kept in [KEYMAP.txt](KEYMAP.txt); their keycodes depend on the desktop/input configuration.

## Existing Pi installations

The application now runs as a Python package. From the repository root use `python -m tiny_checkout`; use `python -m tiny_checkout.gui_runner` for the launcher. Run utilities with `python -m tools.add_product`, `python -m tools.create_bytes_image`, or `python -m tools.print_bar_code`.

Update desktop autostart entries and service `ExecStart` commands to reference `scripts/run_main.sh` or `scripts/start_tiny_checkout.sh`. Set the working directory to the repository root when using Python module commands directly. Activate the environment with `source scripts/set_env.sh`.

The bundled catalog moved to `data/products.csv`. Update an existing `TOY_CATALOG=products.csv` override, or unset it to use the new default. Preserve custom catalogs before updating a Pi checkout. Runtime assets and the root `nfc.log` location are unchanged. Local ignored diagnostic scripts may still contain old imports; use the maintained package NFC command or adapt those scripts before running them.

The Python package is now `tiny_checkout` and the direct-start script is `scripts/start_tiny_checkout.sh`. Update older module and service commands accordingly. Existing `TOY_*` environment variables remain supported.
