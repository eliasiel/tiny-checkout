import os
from datetime import datetime

LOG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nfc.log")


def nfc_log(source, message):
    """Append one line to nfc.log (source: checkout, cli, deep_test, ...)."""
    line = f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} [{source}] {message}\n"
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(line)
    except OSError as exc:
        print(f"nfc_log write failed: {exc}", flush=True)
