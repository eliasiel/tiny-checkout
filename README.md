# Toy Supermarket

A Raspberry Pi pretend-play checkout that connects a barcode scanner, a graphical shopping cart, an NFC reader, and a thermal receipt printer. Children can scan toy groceries or choose products from an emoji grid, hear product names, and complete a simulated checkout by tapping a tag.

![Toy Supermarket workstation with display, PN532 reader, barcode scanner, keypad, and receipt printer](docs/images/workstation.png)

**This is a toy checkout.** It does not charge cards, verify a PIN, or process financial transactions. Any compatible NFC tag detected by the reader completes the pretend payment.

## Features

- Barcode entry from a USB scanner acting as a keyboard, plus manual product selection.
- A CSV catalog with 30 products, prices, emoji, and local voice prompts.
- Cart totals, item removal, and a full-screen pretend payment keypad.
- PN532 polling that keeps an outstanding scan active instead of repeatedly replacing it.
- Payment cancellation, a 120-second tag timeout, and reader-error feedback.
- ESC/POS receipts containing product lines, a subtotal, a raster illustration, and feed/cut commands, submitted through CUPS.
- A desktop launcher and separate barcode-label and receipt-artwork utilities.

## Architecture

```mermaid
flowchart TD
    Scanner[USB barcode scanner] --> GUI[FreeSimpleGUI checkout]
    Picker[Emoji product picker] --> GUI
    Catalog[data/products.csv] --> Products[Products catalog loader]
    Products --> GUI
    GUI --> Audio[Local WAV playback through aplay]
    GUI --> NFC[PN532 scan state and timeout]
    NFC --> SPI[SPI reader and NFC tag]
    NFC --> Receipt[Receipt generation]
    Receipt --> CUPS[CUPS raw print queue]
    CUPS --> Printer[ESC/POS thermal printer]
```

The application uses Python, FreeSimpleGUI/Tk, Adafruit Blinka and the PN532 driver, ALSA playback, and CUPS. Configuration is centralized in `toysupermarket/config.py`; catalog and media paths resolve relative to the project rather than a particular user's home directory.

## Hardware and setup

The intended target is Raspberry Pi OS with a graphical desktop. You need a display and input controls, a keyboard-mode barcode scanner, a PN532 module configured for SPI, an NFC tag, speakers, and an ESC/POS printer with a configured CUPS queue.

See [hardware notes](docs/hardware.md) for the interfaces selected by the code and the details that still need to be confirmed for a particular build.

On the Pi, enable SPI and install the operating-system dependencies:

```sh
sudo apt install python3-venv python3-tk alsa-utils cups-client fonts-noto-color-emoji
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements/pi.txt
python -m toysupermarket
```

These are Raspberry Pi installation instructions; the complete GUI/hardware stack has not been installed or validated on the Windows review host. The requirements preserve the project's existing pinned environment, with the previously missing `psutil` dependency added.

## Configure and use

The default print queue is `CLA58`. Set `TOY_PRINTER` to your configured queue before launching:

```sh
export TOY_PRINTER="your-printer-queue"
export TOY_STORE_NAME="TOY SUPERMARKET"
python -m toysupermarket
```

1. Scan a product barcode followed by Enter, or use the product picker.
2. Review the cart and select an item before removing it.
3. Open checkout, enter a pretend code, and choose the payment button.
4. Tap an NFC tag. The app prints a receipt and clears the cart.

`data/products.csv` contains `product_name`, `barcode`, `emoji`, `sound_path`, and `price`. Relative sound paths are resolved against the project; `TOY_VOICE_DIR` can override the standard voice folder. See [.env.example](.env.example) for optional settings. Environment files are **not** loaded automatically; export the variables in your shell or service configuration.

`python -m tools.add_product` opens the catalog editor. Emoji suggestions are optional: set `EMOJI_API_KEY` to use the external emoji service, or leave it unset and enter emoji manually. The checkout itself does not require this API.

For the launcher, run `bash scripts/run_main.sh` in an X11 desktop session. It disables screen blanking and opens the launcher, whose shutdown button can power off the Pi after confirmation. `bash scripts/start_toysupermarket.sh` starts checkout directly after a short desktop-start delay. Update existing autostart or service commands to use the new `scripts/` paths; see [migration notes](docs/development.md#existing-pi-installations).

## Tests

**18 host-side regression tests pass** using Python's standard-library test runner:

```sh
python -m unittest discover -s tests -v
```

The suite checks the package entry point, catalog lookup, CSV editing and audio paths, operation from a different working directory, receipt totals and command bytes, selected print-queue arguments, NFC pending-scan behavior, and optional API configuration. GUI, GPIO, HTTP, and print operations are stubbed or mocked where necessary; the tests do not operate hardware.

Physical barcode scanning, NFC reliability, audio playback, actual receipts, and the GUI require a separate Pi acceptance test. See [development notes](docs/development.md).

## Project layout

| Path | Purpose |
| --- | --- |
| `toysupermarket/` | Application package: GUI, catalog loading, NFC, audio, and receipts |
| `tools/` | Catalog editor, barcode printing, and receipt-artwork utilities |
| `scripts/` | Raspberry Pi launcher and environment activation scripts |
| `data/products.csv` | Example product catalog |
| `requirements/` | Raspberry Pi and optional tool dependencies |
| `assets/` | Runtime WAV prompts, receipt art, and raster bytes |
| `tests/` | Host-side automated regression checks |
| `docs/` | Hardware notes, development guide, and screenshots |

## Status and limitations

The checkout flows are implemented, but this repository cleanup has not validated the physical assembly. The cart is held in memory; restarting loses the current cart. The keypad is for play and is not an authentication mechanism. Prices use floating-point arithmetic suitable for this toy, not accounting software.

Printing uses a dedicated CUPS queue and clears pending jobs in that queue before submitting a receipt. Print failures do not currently provide a reliable retry workflow. NFC reads and short success animations run in the GUI event loop, so responsiveness depends on the hardware. The launcher assumes a Linux desktop environment.

Next improvements include hardware-resource cleanup between repeated checkouts, asynchronous NFC/print operations, and explicit print failure/retry handling.

## Demonstration

The workstation image above shows the checkout display, PN532 reader, barcode scanner, keypad, and receipt printer. The following captures show the application in use.

### Empty cart

![Checkout ready for products](docs/images/empty-cart.png)

### Shopping cart

![Scanned products with their prices and cart subtotal](docs/images/shopping-cart.png)

### NFC checkout

![Pretend payment prompt waiting for an NFC tag](docs/images/nfc-payment.png)

The NFC screen is part of the simulated payment flow; no real payment is processed. The illustration files under `assets/` are receipt artwork.

## Licensing

No project-wide license has been granted. Code and media remain subject to their owners' rights; third-party dependencies retain their own licenses.
