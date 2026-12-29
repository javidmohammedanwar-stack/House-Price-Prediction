"""Get the exact independently downloaded UCI Real Estate Valuation workbook."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
URL = "https://archive.ics.uci.edu/static/public/477/real+estate+valuation+data+set.zip"
ARCHIVE_HASH = "aa437bdac3ca23200258a0a58d251c0af90651aeaf7c7a07aaa714f0f9f25e2c"
WORKBOOK_HASH = "597d72fcc6c0539e6035a033ddb387db48fff3fb1f3c98fee31fe081c64a9059"
MEMBER = "Real estate valuation data set.xlsx"
LOCAL = ROOT / "data" / "real_estate_valuation.xlsx"

def extract(archive: bytes) -> bytes:
    if sha256(archive).hexdigest() != ARCHIVE_HASH:
        raise ValueError("Unexpected UCI archive hash; review upstream changes before proceeding.")
    with ZipFile(BytesIO(archive)) as z:
        workbook = z.read(MEMBER)
    if sha256(workbook).hexdigest() != WORKBOOK_HASH:
        raise ValueError("Unexpected workbook hash.")
    return workbook

def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path, help="Path to manually downloaded official UCI ZIP.")
    p.add_argument("--output", type=Path, default=LOCAL)
    a = p.parse_args()
    if a.archive:
        raw = a.archive.read_bytes()
    else:
        with urlopen(URL, timeout=30) as stream:
            raw = stream.read(1_000_001)
        if len(raw) > 1_000_000:
            raise ValueError("Unexpected ZIP size.")
    workbook = extract(raw)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    if a.output.exists() and a.output.read_bytes() != workbook:
        raise FileExistsError("Refusing to overwrite a different file.")
    a.output.write_bytes(workbook)
    print("Verified UCI workbook:", a.output)

if __name__ == "__main__":
    main()
