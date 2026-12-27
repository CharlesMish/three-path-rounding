"""Compare the public working tree with the archived R7 package, byte for byte."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
NAME = "MIRROR-Three-Direct-r7"
ZIP_SHA = "c5a59d9b1143359260b27175e9a4720f290069fc3a6c86d2763c9a51410c2bd1"
PDF_SHA = "bb8733ba4c96af6203512a00a3e6b9842cffd485300168b9c0a1728eba328113"


def check(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"Checksum mismatch in {path.name}")
    print(f"OK  {digest}  {path.name}")


def main():
    archive = ROOT / (NAME + ".zip")
    folder = ROOT / "r7"
    check(archive, ZIP_SHA)
    check(folder / (NAME + ".pdf"), PDF_SHA)
    with ZipFile(archive) as package:
        members = [item for item in package.infolist() if not item.is_dir()]
        for item in members:
            path = folder / item.filename.removeprefix(NAME + "/")
            if path.read_bytes() != package.read(item):
                raise SystemExit(f"File differs from the archive: {path}")
    print(f"OK  All {len(members)} archived files match r7/")


if __name__ == "__main__":
    main()
