# Hardware and deployment notes

## Components

| Component | Interface / role |
| --- | --- |
| Raspberry Pi running a desktop Linux environment | Python/Tk application, SPI host, audio and print submission |
| Display plus touch, mouse, or keyboard controls | Cart and payment interface |
| USB barcode scanner | Keyboard-style barcode text followed by Enter |
| PN532 NFC module and compatible ISO14443A tag | Pretend payment tap |
| ESC/POS thermal printer | CUPS raw queue; default queue name `CLA58` |
| Speakers or an audio output device | ALSA `aplay` for bundled WAV files |

Exact Pi model, display, printer model, enclosure dimensions, fasteners, and assembly photographs have not been verified in this source copy.

## NFC connections selected by the source

`toysupermarket/pn532_common.py` creates `busio.SPI(board.SCK, board.MOSI, board.MISO)`, with chip select `board.D8` and reset `board.D6`. These are the software pin identifiers; confirm their mapping against your Pi board and PN532 module documentation before wiring. Configure the module for SPI and enable SPI on the Pi.

The module's exact power input, logic-level tolerances, selector/jumper layout, and the complete assembly's current budget are not established by this repository. Use the actual component specifications; do not infer a supply connection from the software pin names. Disconnect power before changing wiring, and power the printer according to its manufacturer's requirements.

## Printer

Create and verify a dedicated CUPS queue for the printer, then export `TOY_PRINTER` with its name. `Printer.print_data` cancels pending jobs in that queue and submits raw ESC/POS bytes using `lp`. The receipt ends with feed and full-cut commands; cutter support depends on the printer.

`assets/image_bytes/Unicorn's_Cheerful_Shopping_Adventure_raster.bin` is the default receipt image. It is retained as a runtime input, not discarded as a generic binary build artifact.

## Manual acceptance checklist

- Verify the scanner enters the expected catalog barcode and sends Enter.
- Add and remove products; confirm both displayed and printed totals.
- Test product audio and welcome/error prompts through the selected output.
- Tap a tag during checkout; verify cancellation and timeout behavior separately.
- Repeat several checkouts to detect stale GPIO/SPI resources.
- Check printed layout, raster width, feed, and cutter behavior.
- Confirm startup and shutdown behavior in the intended desktop session.

No item above was executed on hardware during repository preparation.
