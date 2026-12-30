"""Check the local CSVs or restore missing copies from a pinned public revision."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.request import build_opener, HTTPRedirectHandler

ROOT = Path(__file__).resolve().parent
CATALOG = json.loads((ROOT / "datasets.json").read_bytes())
REPOSITORY = "Hexus-Tech/Python-for-Finance"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def verify(name, data):
    spec = CATALOG[name]
    if len(data) != spec["bytes"] or sha256(data).hexdigest() != spec["sha256"]:
        raise ValueError(f"Unexpected bytes for {name}. Check the revision and data dictionary.")


def public_bytes(name, revision):
    if name not in CATALOG or not re.fullmatch(r"[\w-]+\.csv", name):
        raise ValueError("Choose a CSV listed in datasets.json.")
    if not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("Use a full, lowercase Git commit identifier.")
    url = f"https://raw.githubusercontent.com/{REPOSITORY}/{revision}/book/data/{name}"
    with build_opener(NoRedirect()).open(url, timeout=30) as response:
        if response.status != 200 or response.geturl() != url:
            raise ValueError("Unverified dataset destination.")
        data = response.read(CATALOG[name]["bytes"] + 1)
    verify(name, data)
    return data


def restore(name, revision=None, destination=ROOT / "data"):
    if name not in CATALOG or not re.fullmatch(r"[\w-]+\.csv", name):
        raise ValueError("Unknown dataset.")
    path = destination / name
    if path.is_file():
        verify(name, path.read_bytes())
        return path
    if not revision:
        raise FileNotFoundError(f"{name} is missing. Restore the local file or specify a public revision.")
    data = public_bytes(name, revision)
    destination.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(data)
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", help="Public commit for missing files only")
    parser.add_argument("--file", choices=sorted(CATALOG), help="Check just one file")
    parser.add_argument("--destination", type=Path, default=ROOT / "data")
    args = parser.parse_args()
    for filename in ([args.file] if args.file else CATALOG):
        result = restore(filename, args.revision, args.destination)
        print(result.name, CATALOG[filename]["sha256"])
