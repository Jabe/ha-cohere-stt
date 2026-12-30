"""Lädt beim Image-Build Modell und Laufzeit in festen Versionen und prüft jede Datei."""

import hashlib
import platform
import sys
import urllib.request
from pathlib import Path


def main(listing):
    for line in Path(listing).read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        expected, target, url = line.split()
        arch, _, name = target.rpartition(":")
        if arch and arch != platform.machine():
            continue
        path = Path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        digest = hashlib.sha256()
        with urllib.request.urlopen(url, timeout=60) as response, path.open("wb") as out:
            while block := response.read(1 << 20):
                digest.update(block)
                out.write(block)
        if digest.hexdigest() != expected:
            raise SystemExit(f"Prüfsumme falsch: {name}")
        print(f"OK {name} ({path.stat().st_size} Bytes)", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
