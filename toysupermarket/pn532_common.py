"""Shared PN532 logic — nfc_deep_test.py, nfc_spi.py, and gui checkout use this."""
import time

import board
import busio
from digitalio import DigitalInOut, Direction
import adafruit_pn532.spi as pn532_spi

from toysupermarket.nfc_log import nfc_log


def connect_pn532(source="nfc"):
    try:
        spi = busio.SPI(board.SCK, board.MOSI, board.MISO)
        cs = DigitalInOut(board.D8)
        reset_pin = DigitalInOut(board.D6)
        reset_pin.direction = Direction.OUTPUT
        reset_pin.value = True
        time.sleep(0.02)
        pn532 = pn532_spi.PN532_SPI(spi, cs, reset=reset_pin, debug=False)
        ic, ver, rev, support = pn532.firmware_version
        fw = f"{ver}.{rev}"
        nfc_log(source, f"connect ok fw={fw} ic={hex(ic)} support={hex(support)}")
        return pn532, fw, ic, support
    except Exception as exc:
        nfc_log(source, f"connect FAILED {exc}")
        raise


def prepare_reader(pn532, source="nfc"):
    try:
        pn532.reset()
        pn532._toy_scan_pending = False
        pn532.SAM_configuration()
        nfc_log(source, "SAM configured")
    except Exception as exc:
        nfc_log(source, f"SAM FAILED {exc}")
        raise


def poll_once(pn532, listens=0):
    """Start one scan, then keep reading it without replacing a pending command."""
    if not getattr(pn532, "_toy_scan_pending", False):
        if not pn532.listen_for_passive_target(timeout=0.4):
            raise RuntimeError("PN532 did not acknowledge the scan command")
        pn532._toy_scan_pending = True
        listens += 1
    uid = pn532.get_passive_target(timeout=0.1)
    if uid:
        pn532._toy_scan_pending = False
    return uid, listens


def scan_for_tag(pn532, timeout_seconds=15, sam_configure=True, source="nfc"):
    """
    Poll for ISO14443A tag. Returns (uid or None, listen_ok_count).
    """
    if sam_configure:
        prepare_reader(pn532, source=source)

    nfc_log(source, f"scan start timeout={timeout_seconds}")
    listens = 0
    t0 = time.monotonic()
    last_heartbeat = t0
    while timeout_seconds is None or time.monotonic() - t0 < timeout_seconds:
        uid, listens = poll_once(pn532, listens)
        if uid:
            nfc_log(source, f"tag ok uid={[hex(x) for x in uid]} listen_ok={listens}")
            return uid, listens

        now = time.monotonic()
        if timeout_seconds is None and now - last_heartbeat >= 5:
            print(f"  still waiting... listen_ok={listens} ({int(now - t0)}s)", flush=True)
            last_heartbeat = now

    nfc_log(
        source,
        f"scan end NO TAG listen_ok={listens} elapsed={int(time.monotonic() - t0)}s",
    )
    return None, listens
