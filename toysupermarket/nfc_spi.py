import os
import sys

from toysupermarket.pn532_common import connect_pn532, scan_for_tag
from toysupermarket.nfc_log import nfc_log


def _log(msg):
    print(msg, flush=True)


def scan_nfc_card(timeout_seconds=120):
    source = "checkout" if os.environ.get("NFC_CHECKOUT") else "cli"
    _log("Opening SPI / PN532 on D8 (CE0)...")
    pn532, fw, ic, support = connect_pn532(source=source)
    _log(f"Firmware {fw} ic={hex(ic)} support={hex(support)}")
    if timeout_seconds is None:
        _log("Tap fob on coil now (no timeout — Ctrl+C to stop)...")
    else:
        _log(f"Tap fob on coil now (up to {timeout_seconds}s)...")

    uid, listens = scan_for_tag(
        pn532, timeout_seconds=timeout_seconds, sam_configure=True, source=source
    )
    if uid:
        _log(f"Card detected! UID {[hex(x) for x in uid]}")
        return True

    _log(f"No tag (listen_ok={listens})")
    return False


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(line_buffering=True)
    except Exception:
        pass
    nfc_log("cli", "nfc_spi.py started")
    env = os.environ.get("NFC_TIMEOUT")
    if env is None or env.strip() == "" or env.strip() == "0":
        seconds = None
    else:
        seconds = int(env)
    ok = scan_nfc_card(timeout_seconds=seconds)
    nfc_log("cli", f"nfc_spi.py finished result={ok}")
    _log(f"Result: {ok}")
