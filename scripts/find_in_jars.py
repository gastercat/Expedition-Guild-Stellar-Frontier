#!/usr/bin/env python3
"""在 pack 用到的 mod jar 裡查 class、data 與 assets，給寫 KubeJS／任務前查證用。

jar 從本機找，不需要網路：packwiz 快取（~/Library/Caches/packwiz/cache）、
每個 Prism instance 的 minecraft/mods/、/smoke 或 /kubejs 的 server mods 資料夾
（--search）。只採用 hash 和 mods/*.pw.toml 一致的檔案，所以查到的一定是 pack
現在鎖的版本。找到的 jar 複製到 ~/Library/Caches/egsf-jars/，下次直接用。
這些 jar 只在本機查證用，不要放進 repo 或分享。

用法（在 repo 根目錄）：
  python3 scripts/find_in_jars.py <regex>                 # 所有 jar 的檔案路徑
  python3 scripts/find_in_jars.py <regex> --mod invasion  # 只查名稱含 invasion 的 mod
  python3 scripts/find_in_jars.py <regex> --text          # 也搜 json/toml/lang 等文字檔內容
  python3 scripts/find_in_jars.py --show <路徑> --mod tacz  # 印出 jar 內某個文字檔
  python3 scripts/find_in_jars.py --javap com.invasion.nexus.WorldNexusStorage --mod invasion
                                                          # 方法簽名；加 --code 看 bytecode
  python3 scripts/find_in_jars.py --where                 # 列出每個 mod 的 jar 位置與缺少的
"""

from pathlib import Path
import argparse
import hashlib
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import tomllib
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
HOME = Path.home()
JAR_CACHE = HOME / "Library/Caches/egsf-jars"
PACKWIZ_CACHE = HOME / "Library/Caches/packwiz/cache"
PRISM_INSTANCES = HOME / "Library/Application Support/PrismLauncher/instances"
TEXT_SUFFIXES = {".json", ".toml", ".lang", ".mcmeta", ".txt", ".cfg", ".js", ".snbt", ".properties", ".mcfunction"}


def file_hash(path, algo):
    h = hashlib.new(algo)
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_mods():
    mods = []
    for p in sorted((ROOT / "mods").glob("*.pw.toml")):
        data = tomllib.loads(p.read_text(encoding="utf-8"))
        dl = data["download"]
        mods.append({
            "slug": p.name[: -len(".pw.toml")],
            "name": data.get("name", p.stem),
            "filename": data["filename"],
            "algo": dl["hash-format"],
            "hash": dl["hash"].lower(),
            "url": dl.get("url"),
        })
    return mods


def candidate_files(extra_dirs):
    """(路徑, 只在檔名相同時才算 hash) 的清單。packwiz 快取的檔名是 hash，要全部算。"""
    out = []
    dirs = list(extra_dirs)
    if PRISM_INSTANCES.is_dir():
        dirs += [d / "minecraft/mods" for d in PRISM_INSTANCES.iterdir()]
    for d in dirs:
        d = Path(d)
        if d.is_dir():
            out += [(f, True) for f in d.glob("*.jar")]
    if PACKWIZ_CACHE.is_dir():
        for root, _, files in os.walk(PACKWIZ_CACHE):
            out += [(Path(root) / f, False) for f in files if f != "index.json"]
    return out


def resolve(mods, extra_dirs, download):
    """回傳 {slug: jar 路徑}，以及缺少的 mod。"""
    JAR_CACHE.mkdir(parents=True, exist_ok=True)
    found, missing = {}, []
    for m in mods:
        cached = JAR_CACHE / m["filename"]
        if cached.is_file() and file_hash(cached, m["algo"]) == m["hash"]:
            found[m["slug"]] = cached
        else:
            missing.append(m)
    if not missing:
        return found, []

    by_name = {}
    for m in missing:
        by_name.setdefault(m["filename"], []).append(m)
    wanted = {(m["algo"], m["hash"]): m for m in missing}
    algos = {m["algo"] for m in missing}
    for path, name_only in candidate_files(extra_dirs):
        if not wanted:
            break
        if name_only and path.name not in by_name:
            continue
        for algo in algos:
            m = wanted.pop((algo, file_hash(path, algo)), None)
            if m:
                shutil.copyfile(path, JAR_CACHE / m["filename"])
                found[m["slug"]] = JAR_CACHE / m["filename"]
                break

    still = [m for m in wanted.values()]
    if download:
        for m in list(still):
            if not m["url"]:
                continue
            dest = JAR_CACHE / m["filename"]
            print(f"下載 {m['filename']} …", file=sys.stderr)
            urllib.request.urlretrieve(m["url"], dest)
            if file_hash(dest, m["algo"]) != m["hash"]:
                dest.unlink()
                print(f"  hash 不符，已刪除：{m['filename']}", file=sys.stderr)
                continue
            found[m["slug"]] = dest
            still.remove(m)
    return found, still


def report_missing(missing):
    if not missing:
        return
    print(f"\n找不到 {len(missing)} 個 mod 的 jar（hash 和 pw.toml 一致的）：", file=sys.stderr)
    for m in missing:
        how = "可以加 --download" if m["url"] else "CurseForge：匯入 Prism 後會自動找到，或跑 /smoke 後加 --search <WORK_DIR>/mods"
        print(f"  {m['slug']}: {m['filename']}（{how}）", file=sys.stderr)


def pick(mods, found, mod_filter):
    out = []
    for m in mods:
        if m["slug"] not in found:
            continue
        if mod_filter and mod_filter.lower() not in (m["slug"] + " " + m["name"] + " " + m["filename"]).lower():
            continue
        out.append((m, found[m["slug"]]))
    return out


def search(targets, pattern, text):
    rx = re.compile(pattern)
    hits = 0
    for m, jar in targets:
        with zipfile.ZipFile(jar) as z:
            for name in z.namelist():
                if rx.search(name):
                    print(f"{m['slug']}: {name}")
                    hits += 1
                if text and Path(name).suffix in TEXT_SUFFIXES:
                    try:
                        content = z.read(name).decode("utf-8", errors="replace")
                    except (KeyError, zipfile.BadZipFile):
                        continue
                    for i, line in enumerate(content.splitlines(), 1):
                        if rx.search(line):
                            print(f"{m['slug']}: {name}:{i}: {line.strip()[:200]}")
                            hits += 1
    return hits


def show(targets, entry):
    for m, jar in targets:
        with zipfile.ZipFile(jar) as z:
            if entry in z.namelist():
                print(f"== {m['slug']}: {entry}")
                print(z.read(entry).decode("utf-8", errors="replace"))
                return 1
    return 0


def javap(targets, cls, code):
    entry = cls.replace(".", "/") + ".class"
    for m, jar in targets:
        with zipfile.ZipFile(jar) as z:
            if entry not in z.namelist():
                continue
            print(f"== {m['slug']}: {m['filename']}")
            with tempfile.TemporaryDirectory() as tmp:
                z.extract(entry, tmp)
                args = ["javap", "-p"] + (["-c"] if code else []) + [str(Path(tmp) / entry)]
                subprocess.run(args, check=False)
            return 1
    return 0


def main():
    # 輸出接 head 時直接結束，不印 BrokenPipeError。
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pattern", nargs="?", help="regex，比對 jar 內的檔案路徑（加 --text 也比對內容）")
    ap.add_argument("--mod", help="只查名稱、slug 或檔名含這段文字的 mod")
    ap.add_argument("--text", action="store_true", help="也搜尋文字檔的內容")
    ap.add_argument("--show", metavar="ENTRY", help="印出 jar 內的文字檔，例如 data/create/recipes/mixing/tea.json")
    ap.add_argument("--javap", metavar="CLASS", help="印出 class 的欄位與方法簽名")
    ap.add_argument("--code", action="store_true", help="配合 --javap，連 bytecode 一起印")
    ap.add_argument("--search", action="append", default=[], metavar="DIR", help="額外找 jar 的資料夾，可重複")
    ap.add_argument("--download", action="store_true", help="本機找不到時，從 pw.toml 的網址下載（Modrinth 才有）")
    ap.add_argument("--where", action="store_true", help="列出每個 mod 的 jar 位置")
    args = ap.parse_args()
    if not (args.pattern or args.show or args.javap or args.where):
        ap.error("要給 pattern，或 --show／--javap／--where 其中一個")

    mods = load_mods()
    found, missing = resolve(mods, args.search, args.download)
    targets = pick(mods, found, args.mod)
    if args.mod and not targets:
        print(f"--mod {args.mod} 沒有對到任何 mod（比對 mods/*.pw.toml 的檔名、name 與 jar 檔名）", file=sys.stderr)
        return 1

    if args.where:
        for m in mods:
            print(f"{m['slug']}: {found.get(m['slug'], '（缺少）')}")
    elif args.show:
        if not show(targets, args.show):
            print(f"找不到 {args.show}", file=sys.stderr)
    elif args.javap:
        if not javap(targets, args.javap, args.code):
            print(f"找不到 class {args.javap}", file=sys.stderr)
    else:
        if not search(targets, args.pattern, args.text):
            print("沒有符合的結果", file=sys.stderr)

    report_missing([m for m in missing if not args.mod or args.mod.lower() in (m["slug"] + m["name"] + m["filename"]).lower()])
    return 0


if __name__ == "__main__":
    sys.exit(main())
