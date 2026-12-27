"""Turn a packwiz-exported .mrpack into an offline .mrpack.

A normal .mrpack lists most mods under `files` with download URLs, so the
launcher has to fetch them. This script finds each of those jars on this
machine, checks it against the sha512 in modrinth.index.json, copies it into
overrides/<same path> (mods/ for jars, tacz/ for TaCZ gun pack zips, resourcepacks/) and
empties `files`. The result imports without downloading any mod. Only for local testing: it bundles third-party jars, so never share it.

Usage:
  python3 -I build_offline_mrpack.py <src.mrpack> [--out <dst.mrpack>]
                                     [--search <dir>]... [--download]

Search order: every --search dir, the packwiz cache, then the mods folder of
every Prism Launcher instance. A jar is used only if its sha512 matches, so a
file with the same name but a different version is never picked up.
--download fetches whatever is still missing from the URL in the index (also
sha512-checked). Without it, missing jars are listed and the script exits 1.
"""

import argparse
import hashlib
import json
import os
import sys
import tempfile
import urllib.request
import zipfile

HOME = os.path.expanduser("~")
PACKWIZ_CACHE = os.path.join(HOME, "Library/Caches/packwiz/cache")
PRISM_INSTANCES = os.path.join(HOME, "Library/Application Support/PrismLauncher/instances")


def sha512(path):
    h = hashlib.sha512()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def candidate_dirs(extra):
    dirs = list(extra)
    if os.path.isdir(PRISM_INSTANCES):
        for name in sorted(os.listdir(PRISM_INSTANCES)):
            mods = os.path.join(PRISM_INSTANCES, name, "minecraft", "mods")
            if os.path.isdir(mods):
                dirs.append(mods)
    return dirs


def find_local(wanted, search_dirs):
    """wanted: {filename: sha512}. Returns {filename: path} for verified hits."""
    found = {}
    by_hash = {h: n for n, h in wanted.items()}

    # Mods folders: only hash files whose name matches, so a big Prism library
    # stays cheap to scan.
    for d in search_dirs:
        for name in wanted:
            if name in found:
                continue
            path = os.path.join(d, name)
            if os.path.isfile(path) and sha512(path) == wanted[name]:
                found[name] = path

    # packwiz cache: files are named by sha256, which the .mrpack does not
    # record, so hash every cached file once.
    if len(found) < len(wanted) and os.path.isdir(PACKWIZ_CACHE):
        for root, _, files in os.walk(PACKWIZ_CACHE):
            for f in files:
                path = os.path.join(root, f)
                name = by_hash.get(sha512(path))
                if name and name not in found:
                    found[name] = path
    return found


def download(url, expected, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "egsf-offline-pack"})
    with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
        f.write(r.read())
    if sha512(dest) != expected:
        os.remove(dest)
        raise ValueError("sha512 mismatch")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--out")
    ap.add_argument("--search", action="append", default=[])
    ap.add_argument("--download", action="store_true")
    args = ap.parse_args()

    src = os.path.abspath(args.src)
    out = os.path.abspath(args.out or src[: -len(".mrpack")] + "-offline.mrpack")

    with zipfile.ZipFile(src) as z:
        index = json.loads(z.read("modrinth.index.json"))
        entries = [i for i in z.infolist() if i.filename != "modrinth.index.json"]

    wanted, urls, dest_path = {}, {}, {}
    for f in index["files"]:
        # mods/ for jars; tacz/ for TaCZ gun pack zips (packwiz --meta-folder tacz);
        # resourcepacks/ for resource packs
        if not f["path"].startswith(("mods/", "tacz/", "resourcepacks/")):
            sys.exit(f"unexpected download outside mods/, tacz/ and resourcepacks/: {f['path']}")
        name = os.path.basename(f["path"])
        wanted[name] = f["hashes"]["sha512"]
        urls[name] = f["downloads"][0]
        dest_path[name] = f["path"]

    found = find_local(wanted, candidate_dirs(args.search))
    missing = sorted(set(wanted) - set(found))

    tmp = tempfile.mkdtemp(prefix="egsf-offline-")
    if missing and args.download:
        for name in list(missing):
            dest = os.path.join(tmp, name)
            try:
                download(urls[name], wanted[name], dest)
                found[name] = dest
                missing.remove(name)
                print(f"downloaded {name}")
            except Exception as e:  # report and keep going
                print(f"download failed {name}: {e}")

    print(f"to embed: {len(wanted)}, found locally or downloaded: {len(found)}")
    if missing:
        print("MISSING (rerun with --download, or --search <dir>):")
        for name in missing:
            print(f"  {name}  {urls[name]}")
        sys.exit(1)

    index["files"] = []
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        zout.writestr("modrinth.index.json", json.dumps(index, indent=1, ensure_ascii=False))
        for e in entries:
            zout.writestr(e, zin.read(e.filename))
        for name in sorted(found):
            # Jars are already compressed; storing them keeps the build fast.
            zout.write(found[name], f"overrides/{dest_path[name]}", compress_type=zipfile.ZIP_STORED)

    with zipfile.ZipFile(out) as z:
        mods = [n for n in z.namelist() if n.startswith("overrides/mods/") and n.endswith(".jar")]
        packs = [n for n in z.namelist() if n.startswith("overrides/tacz/") and n.endswith(".zip")]
        left = len(json.loads(z.read("modrinth.index.json"))["files"])
    print(f"wrote {out}")
    print(f"size: {os.path.getsize(out) / 1e6:.0f} MB, jars in overrides/mods: {len(mods)}, "
          f"gun pack zips in overrides/tacz: {len(packs)}, "
          f"files to download: {left}, dependencies: {index['dependencies']}")


if __name__ == "__main__":
    main()
