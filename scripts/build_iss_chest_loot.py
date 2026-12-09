#!/usr/bin/env python3
"""從 Iron's Spells 的 jar 產生降級過的箱子與法師類怪物掉落表，寫進 kubejs/data/irons_spellbooks/。

2026-12-09 Project Maintainer 決定：主世界與下界的 Iron's 箱子不能開出稀有以上的墨水，
也不能開出太高等級的法術捲軸，不然奧術師的墨水鎖（eg_iss_gates.js）和捲軸階梯會被繞過。

對 TABLES 裡的每個箱子表，以及 ENTITY_TABLES 裡的每個怪物掉落表：

- 引用 Iron's 墨水池（magic_items/{poor,decent,good,great,reward}_ink）的 entry，
  改成引用 EGSF 自己的池子（只有普通、罕見墨水，見 POOL_MAP）。
- 直接寫稀有、史詩、傳說墨水的 entry，改成罕見墨水。
- 捲軸 `irons_spellbooks:randomize_spell` 的 quality 上下限都夾到 SCROLL_QUALITY_CAP 以下。
- 其他 entry 照原檔。

不動的表：
- 地下墓穴、城塞、古戰場、破冰船殘骸的箱子：這四個結構已經不生成（見 README）。
- additional_end_city_loot：終界 Ch5 之後才開。
- additional_good_loot、additional_treasure_loot、trial_chambers：只注入沒安裝的 mod 或 1.21 的結構。
- 墨水池本身：死者之王（Ch4 討伐令）的掉落也用 reward_ink，那是刻意給的獎勵。

升級 Iron's Spells 後重跑：

    python3 scripts/build_iss_chest_loot.py <irons_spellbooks jar>

`--check` 只比對、不寫檔，跟 repo 裡的檔案對不上就 exit 1。
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "kubejs" / "data" / "irons_spellbooks" / "loot_tables"
EGSF_POOLS = ROOT / "kubejs" / "data" / "egsf" / "loot_tables" / "iss"
SCROLL_QUALITY_CAP = 0.5

TABLES = [
    "additional_ancient_city_loot",
    "additional_generic_loot",
    "additional_library_loot",
    "additional_nether_loot",
    "bookshelf_loot",
    "evoker_fort",
    "filler_storage_loot",
    "generic_magic_treasure",
    "ice_spider_den/dungeon",
    "ice_spider_den/spawner_reward",
    "ice_spider_den/tower",
    "magic_bookshelf_loot",
    "mangrove_hut",
    "mountain_tower/ice_barrel",
    "mountain_tower/mountain_tower",
    "priest_house",
    "pyromancer_tower/burnt_chest",
    "pyromancer_tower/pyromancer_basic_storage",
    "pyromancer_tower/pyromancer_supplies",
]

# 法師類怪物自己的掉落表（2026-12-09 決定，跟箱子同一套規則）。這些 pool 沒有
# killed_by_player 條件，每殺一隻就掉捲軸和 1–3 次高級墨水池。祭司住在原版村莊
# 的祭司小屋，Ch0 就碰得到。死靈法師的捲軸本來就 <= 0.3，死者之王是 Ch4 討伐令的
# 獎勵（另外在 entities/dead_king.json 手動覆寫），都不放進來。
# 喚魔者、烈焰使者偶爾掉的法術書（additional_evoker_loot、additional_blaze_loot）保留。
ENTITY_TABLES = [
    "apothecarist",
    "archevoker",
    "cryomancer",
    "cultist",
    "priest",
    "pyromancer",
]

POOL_MAP = {
    "irons_spellbooks:magic_items/poor_ink": "egsf:iss/poor_ink",
    "irons_spellbooks:magic_items/decent_ink": "egsf:iss/better_ink",
    "irons_spellbooks:magic_items/good_ink": "egsf:iss/better_ink",
    "irons_spellbooks:magic_items/great_ink": "egsf:iss/better_ink",
    "irons_spellbooks:magic_items/reward_ink": "egsf:iss/better_ink",
}
HIGH_INK = {
    "irons_spellbooks:rare_ink",
    "irons_spellbooks:epic_ink",
    "irons_spellbooks:legendary_ink",
}

# 權重照 Iron's 的 poor_ink、decent_ink 拿掉稀有以上之後剩下的值。
EGSF_POOL_FILES = {
    "poor_ink": [("irons_spellbooks:common_ink", 39), ("irons_spellbooks:uncommon_ink", 10)],
    "better_ink": [("irons_spellbooks:common_ink", 20), ("irons_spellbooks:uncommon_ink", 27)],
}


def pool_table(entries):
    # 不寫 type（預設 generic），跟 Iron's 的 magic_items/*_ink 一樣，箱子和怪物掉落都能引用。
    return {
        "pools": [{
            "rolls": 1,
            "entries": [{"type": "minecraft:item", "name": n, "weight": w} for n, w in entries],
        }],
    }


def cap(q):
    if isinstance(q, (int, float)):
        return min(q, SCROLL_QUALITY_CAP)
    q = dict(q)
    for k in ("min", "max"):
        if isinstance(q.get(k), (int, float)):
            q[k] = min(q[k], SCROLL_QUALITY_CAP)
    return q


def walk(node, changes):
    if isinstance(node, list):
        for v in node:
            walk(v, changes)
        return
    if not isinstance(node, dict):
        return
    t, name = node.get("type"), node.get("name")
    if t == "minecraft:loot_table" and name in POOL_MAP:
        node["name"] = POOL_MAP[name]
        changes.append(f"{name} -> {node['name']}")
    if t == "minecraft:item" and name in HIGH_INK:
        node["name"] = "irons_spellbooks:uncommon_ink"
        changes.append(f"{name} -> uncommon_ink")
    if node.get("function") == "irons_spellbooks:randomize_spell" and "quality" in node:
        new = cap(node["quality"])
        if new != node["quality"]:
            changes.append(f"scroll quality {node['quality']} -> {new}")
            node["quality"] = new
    for v in node.values():
        walk(v, changes)


def render(d):
    return json.dumps(d, indent=2, ensure_ascii=False) + "\n"


def build(jar: Path):
    files = {}
    with zipfile.ZipFile(jar) as z:
        for t in [f"chests/{t}" for t in TABLES] + [f"entities/{t}" for t in ENTITY_TABLES]:
            src = json.loads(z.read(f"data/irons_spellbooks/loot_tables/{t}.json"))
            d = copy.deepcopy(src)
            changes = []
            walk(d, changes)
            if not changes:
                print(f"{t}: already within limits, not overridden")
                continue
            files[OUT / f"{t}.json"] = render(d)
            print(f"{t}: {len(changes)} change(s)")
    for n, entries in EGSF_POOL_FILES.items():
        files[EGSF_POOLS / f"{n}.json"] = render(pool_table(entries))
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
