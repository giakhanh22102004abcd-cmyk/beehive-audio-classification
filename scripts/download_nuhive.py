"""Download the NU-Hive recordings (Zenodo 1321278, CC BY 4.0) into data/raw/nuhive.

    python scripts/download_nuhive.py

About 3.2 GB. Files already present with the right MD5 are skipped, so the
command can be re-run after an interrupted download.
"""

import _bootstrap  # noqa: F401

from beehive.config import RAW_DIR
from beehive.download import download_all

if __name__ == "__main__":
    paths = download_all(RAW_DIR / "nuhive")
    print(f"OK: {len(paths)} files verified in {RAW_DIR / 'nuhive'}")
