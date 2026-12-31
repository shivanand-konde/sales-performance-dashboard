"""Download the original UCI Online Retail workbook."""
from __future__ import annotations
import argparse
import io
import zipfile
from pathlib import Path
import requests

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATASET_URL = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"
OUTPUT_FILE = RAW_DIR / "Online Retail.xlsx"

def download_dataset(force: bool = False) -> Path:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if OUTPUT_FILE.exists() and not force:
        print(f"Dataset already exists: {OUTPUT_FILE}")
        return OUTPUT_FILE
    print("Downloading the UCI Online Retail dataset...")
    response = requests.get(DATASET_URL, timeout=(30, 180))
    response.raise_for_status()
    try:
        with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
            candidate = next((name for name in archive.namelist() if Path(name).name.lower() == "online retail.xlsx"), None)
            if candidate is None:
                raise FileNotFoundError("The UCI archive did not contain Online Retail.xlsx")
            data = archive.read(candidate)
    except zipfile.BadZipFile as exc:
        raise RuntimeError("The downloaded UCI file was not a valid ZIP archive.") from exc
    OUTPUT_FILE.write_bytes(data)
    print(f"Dataset saved to: {OUTPUT_FILE}")
    return OUTPUT_FILE

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="Download again even if the workbook exists")
    args = parser.parse_args()
    download_dataset(force=args.force)

if __name__ == "__main__":
    main()
