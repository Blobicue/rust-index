#!/usr/bin/env python3
"""update.py -- refresh every piece of data in this repository.

    python tools/update.py [--dump db-dump.tar.gz]

1. Takes the current Awesome Rust list.
2. Rebuilds the index from it (needs cargo).
3. Downloads the crates.io data (about 3 GB, deleted afterwards), or uses the
   file given with --dump.
4. Asks GitHub which projects have moved to a new address. This needs a token
   in GITHUB_TOKEN; without one the known moves are kept as they are.
5. Refreshes everything that comes from crates.io, and the numbers in README.md.

It changes files and nothing else. Run the selftests and read the difference
before committing it. .github/workflows/update.yml does this once a month and
opens a pull request.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIST = "https://raw.githubusercontent.com/rust-unofficial/awesome-rust/main/README.md"
DUMP = "https://static.crates.io/db-dump.tar.gz"
AGENT = {"User-Agent": "rust-index (https://github.com/Blobicue/rust-index)"}


def fetch(url, target):
    request = urllib.request.Request(url, headers=AGENT)
    with urllib.request.urlopen(request, timeout=60) as r, open(target, "wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)
        size = r.headers.get("Content-Length")
        if size and f.tell() != int(size):
            sys.exit("%s: got %d of %s bytes" % (url, f.tell(), size))


def run(*command):
    print("\n$ %s" % " ".join(command), flush=True)
    subprocess.run(command, cwd=ROOT, check=True)


def leads_to(repo, token):
    """Where GitHub sends an old address today, or None when it is gone."""
    request = urllib.request.Request(
        "https://api.github.com/repos/" + repo.split("github.com/")[1],
        headers=dict(AGENT, Authorization="Bearer " + token))
    try:
        with urllib.request.urlopen(request, timeout=30) as r:
            return "https://github.com/" + json.load(r)["full_name"].lower()
    except urllib.error.HTTPError as e:
        if e.code in (404, 451):
            return None
        raise


def check_moves(dump):
    """A crate and a list entry with one name but two addresses may be one
    project that moved, or two projects. Only GitHub can tell."""
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        print("\nGITHUB_TOKEN is not set: the known moves are kept as they are")
        return
    import crates_deps
    path = ROOT / "tools" / "moved.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    candidates = sorted(crates_deps.possible_moves(dump))
    for old, new in candidates:
        if leads_to(old, token) == new:
            data["moved"][old] = new
    data["moved"] = dict(sorted(data["moved"].items()))
    data["checked"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    path.write_text(json.dumps(data, indent=4) + "\n",
                    encoding="utf-8", newline="\n")
    print("\n%d possible moves checked, %d known" % (len(candidates), len(data["moved"])))


def write_numbers(list_date):
    """The numbers README.md quotes sit between <!-- name --> and <!-- / -->."""
    import rustgraph
    nodes, _cats = rustgraph.load()
    listed = sum(1 for n in nodes if not n.get("popular"))
    snapshot = json.loads((ROOT / "index" / "crates-provenance.json").read_text(
        encoding="utf-8"))["dump_snapshot"]
    day = datetime.strptime(snapshot[:10], "%Y-%m-%d")
    values = {
        "listed": "{:,}".format(listed),
        "popular": "{:,}".format(len(nodes) - listed),
        "crates-date": "%s %d, %d" % (day.strftime("%B"), day.day, day.year),
        "list-date": list_date,
    }
    path = ROOT / "README.md"
    text = path.read_text(encoding="utf-8")
    for name, value in values.items():
        text, n = re.subn(r"(<!-- %s -->).*?(<!-- / -->)" % name,
                            lambda m: m.group(1) + value + m.group(2), text)
        if not n:
            sys.exit("README.md has no place for %r" % name)
    path.write_text(text, encoding="utf-8", newline="\n")


def main(argv):
    if len(argv) == 3 and argv[1] == "--dump":
        given = os.path.abspath(argv[2])
    elif len(argv) == 1:
        given = None
    else:
        sys.exit(__doc__)
    sys.path.insert(0, str(ROOT / "tools"))
    now = datetime.now(timezone.utc)
    fetch(LIST, ROOT / "awesome-rust.md")
    run("cargo", "run", "--quiet", "--locked")
    with tempfile.TemporaryDirectory() as tmp:
        dump = given or os.path.join(tmp, "db-dump.tar.gz")
        if not given:
            print("\ndownloading the crates.io data ...", flush=True)
            fetch(DUMP, dump)
        check_moves(dump)
        run(sys.executable, "tools/crates_deps.py", dump)
    run(sys.executable, "tools/rustgraph.py", "dag", "--write")
    write_numbers("%s %d, %d" % (now.strftime("%B"), now.day, now.year))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
