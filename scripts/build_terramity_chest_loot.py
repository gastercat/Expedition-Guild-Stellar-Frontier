#!/usr/bin/env python3
"""從 Terramity 的 jar 產生拿掉強力戰利品的主世界箱子表，寫進 kubejs/data/terramity/loot_tables/。

2026-12-09 Project Maintainer 決定：Ch0 就到得了的主世界結構，箱子不能開出

- 「+」系列飾品、淚石戒指、獵頭護符、抗投射物護符、焦慮護符（DROP_ITEMS），
- 遠古殘骸、獄髓碎片（獄髓應該等到 Ch3 下界之後）。

基本款戒指、墜飾和其他材料照原檔，留著當探索獎勵。

對 TABLES 裡的每個箱子表，拿掉 name 在 DROP_ITEMS 裡的 entry，其他照原檔。
拿掉後跟原檔一樣的表不寫檔。

不動的表：
- 冥府地牢、冥府裂隙（chthonic_dungeon_loot、chthonian_breach_loot）：在下界，Ch3 之後才到得了。
- 試煉尖塔（blocks/trial_spire_chest_loot）：結構已經不生成（見 README）。
- power_table：樂譜的注入表，不是結構箱子。

升級 Terramity 後重跑：

    python3 scripts/build_terramity_chest_loot.py <terramity jar>

`--check` 只比對、不寫檔，跟 repo 裡的檔案對不上就 exit 1。
"""

from __future__ import annotations

import argparse
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "kubejs" / "data" / "terramity" / "loot_tables" / "chests"

TABLES = [
    "ancient_outcrop_loot",
    "catacombs_loot",
    "fire_lookout_tower_loot",
    "infested_lab_loot",
    "mudhut_loot",
    "overgrown_facility_loot",
    "snow_fort_loot",
    "subterranean_shrine_loot",
    "suspicious_shrine_loot",
]

DROP_ITEMS = {
    "terramity:anxiety_amulet",
    "terramity:headhunter_talisman",
    "terramity:projectile_defense_talisman",
    "terramity:tearstone_ring",
    "minecraft:ancient_debris",
    "minecraft:netherite_scrap",
}


def dropped(name: str | None) -> bool:
    if not name:
        return False
    return name in DROP_ITEMS or (name.startswith("terramity:") and name.endswith("_plus"))


def build(jar: Path) -> dict[Path, str]:
    files: dict[Path, str] = {}
    with zipfile.ZipFile(jar) as z:
        for t in TABLES:
            d = json.loads(z.read(f"data/terramity/loot_tables/chests/{t}.json"))
            removed = []
            for p in d["pools"]:
                keep = [e for e in p["entries"] if not dropped(e.get("name"))]
                removed += [e["name"] for e in p["entries"] if dropped(e.get("name"))]
                if not keep:
                    sys.exit(f"{t}: a pool would be empty")
                p["entries"] = keep
            if not removed:
                print(f"skip {t}: nothing to remove")
                continue
            print(f"{t}: -{', '.join(sorted(set(removed)))}")
            files[OUT / f"{t}.json"] = json.dumps(d, indent=2, ensure_ascii=False) + "\n"
    return files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("jar", type=Path)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    files = build(a.jar)
    bad = [p for p, s in files.items() if not p.exists() or p.read_text() != s]
    if a.check:
        for p in bad:
            print(f"out of date: {p.relative_to(ROOT)}")
        sys.exit(1 if bad else 0)
    for p, s in files.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(s)
    print(f"wrote {len(files)} file(s)")


if __name__ == "__main__":
    main()
