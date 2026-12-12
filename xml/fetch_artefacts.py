"""Download and pin the official validation artefacts.

    python3.11 xml/fetch_artefacts.py           # download, verify, unpack
    python3.11 xml/fetch_artefacts.py --verify  # only re-check the unpacked files

Two packages, each pinned by the SHA-256 of the zip as downloaded on 12 Dec 2026:
- PINT AE Billing 1.0.4 (UAE Peppol Authority / OpenPeppol): Schematron rules,
  code lists, official examples and specification PDFs.
- OASIS UBL 2.1: the XML schemas (only the xsd/ folder is kept).

The unpacked files are not committed (licence terms for redistribution are not
stated in the PINT AE package); MANIFEST.sha256 is committed instead, so every
teammate can prove they validate against byte-identical artefacts.
"""
import hashlib
import io
import pathlib
import sys
import urllib.request
import zipfile

HERE = pathlib.Path(__file__).resolve().parent / "artefacts"
MANIFEST = HERE / "MANIFEST.sha256"

PACKAGES = {
    "pint-ae-1.0.4": {
        "url": "https://docs.peppol.eu/poac/ae/pint-ae/resources.zip",
        "sha256": "1e8b0bd595c672ac9d6fc886ddd0eb8027cb39a1d26bebdcb1ada37b7eee491f",
        "keep": "",          # keep everything
    },
    "ubl-2.1": {
        "url": "https://docs.oasis-open.org/ubl/os-UBL-2.1/UBL-2.1.zip",
        "sha256": "60b80d76394a8a2add90723ecb8e0e2e9d826775de9749df37a72d60703f86ed",
        "keep": "xsd/",      # schemas only
    },
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def manifest_lines():
    lines = []
    for f in sorted(p for p in HERE.rglob("*") if p.is_file() and p != MANIFEST):
        lines.append(f"{sha256(f.read_bytes())}  {f.relative_to(HERE).as_posix()}")
    return lines


def fetch():
    for name, pkg in PACKAGES.items():
        print(f"downloading {name} …")
        with urllib.request.urlopen(pkg["url"], timeout=300) as r:
            data = r.read()
        got = sha256(data)
        if got != pkg["sha256"]:
            sys.exit(f"{name}: checksum mismatch\n  expected {pkg['sha256']}\n  got      {got}\n"
                     "The publisher changed the file. Do not use it until the team re-pins it.")
        dest = HERE / name
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for m in z.infolist():
                if m.is_dir() or not m.filename.startswith(pkg["keep"]):
                    continue
                target = (dest / m.filename).resolve()
                if dest.resolve() not in target.parents:      # no paths outside the folder
                    sys.exit(f"unsafe path in zip: {m.filename}")
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(z.read(m))
        print(f"  ok, sha256 {got[:16]}…, unpacked to {dest.relative_to(HERE.parent.parent)}")


def verify():
    if not MANIFEST.exists():
        MANIFEST.write_text("\n".join(manifest_lines()) + "\n")
        print(f"wrote {MANIFEST.name} ({len(manifest_lines())} files)")
        return
    want = MANIFEST.read_text().splitlines()
    have = manifest_lines()
    if want != have:
        diff = sorted(set(want) ^ set(have))
        sys.exit("artefacts differ from MANIFEST.sha256:\n  " + "\n  ".join(diff[:20]))
    print(f"all {len(have)} artefact files match MANIFEST.sha256")


if __name__ == "__main__":
    if "--verify" not in sys.argv:
        fetch()
    verify()
