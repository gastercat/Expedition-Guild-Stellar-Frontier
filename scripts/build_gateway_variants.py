#!/usr/bin/env python3
"""產生公會討伐令的小隊版與滿隊版。

`kubejs/data/egsf/gateways/<id>.json` 是單人版，也是唯一要手改的檔案。
這個 script 從它產生 `<id>_squad.json`（2–3 人）和 `<id>_full.json`（4 人以上）：

- 每一波數量 2 隻以上的怪乘上倍率（四捨五入）。只有 1 隻的不動，
  那是 Boss 或龍的傳令官，多一隻會讓戰鬥變質。
- 有怪被加量的那一波，`max_wave_time` 乘上 TIME_SCALE；全是單隻的那一波
  （例如火龍那一波，時限是打龍用的）不動。
- 每一波的獎勵和門的完成獎勵（物品數量、經驗）乘上倍率。龍血例外，
  照 PARTY_ITEM_FACTORS 依人數給（Project Maintainer 2026-12-09 決定：
  單人 2、小隊 4、滿隊 6 瓶）。

改過單人版之後重跑：

    python3 scripts/build_gateway_variants.py

`--check` 只比對、不寫檔，產生的檔案跟單人版對不上就 exit 1。
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GATE_DIR = ROOT / "kubejs" / "data" / "egsf" / "gateways"

# 單人版的檔名（不含 .json）。新的討伐令加在這裡。
BASE_GATES = [
    "ch4_dead_king",
    "ch5_scorched_vanguard",
    "ch5_fire_dragon",
    "ch6_ice_dragon",
    "ch6_ignis",
    "ch6_netherite_monstrosity",
    "ch6_lightning_dragon",
    "ch5_affix_bounty",
    "ch6_affix_bounty",
    "ch5_stolen_arms",
    "ch6_stolen_arms",
]

# 後綴 -> (怪與獎勵的倍率, 時限倍率)。Project Maintainer 2026-12-08 決定。
VARIANTS = {
    "squad": (1.5, 1.25),
    "full": (2.0, 1.5),
}


# 不照一般倍率的物品：後綴 -> 倍率。
DRAGON_BLOOD_FACTORS = {"squad": 2.0, "full": 3.0}
PARTY_ITEM_FACTORS = {
    "iceandfire:fire_dragon_blood": DRAGON_BLOOD_FACTORS,
    "iceandfire:ice_dragon_blood": DRAGON_BLOOD_FACTORS,
    "iceandfire:lightning_dragon_blood": DRAGON_BLOOD_FACTORS,
}


def scaled(value: float, factor: float) -> int:
    return int(math.floor(value * factor + 0.5))


def scale_rewards(rewards: list, factor: float, suffix: str) -> None:
    for reward in rewards:
        stack = reward.get("stack")
        if isinstance(stack, dict) and "count" in stack:
            item_factor = PARTY_ITEM_FACTORS.get(stack.get("item"), {}).get(suffix, factor)
            stack["count"] = scaled(stack["count"], item_factor)
        if "experience" in reward:
            reward["experience"] = scaled(reward["experience"], factor)
        # loot table 獎勵（例如詞綴裝備、寶石）照人數多抽幾次：單人 1、小隊與滿隊 2。
        if reward.get("type") == "gateways:loot_table" and "rolls" in reward:
            reward["rolls"] = scaled(reward["rolls"], factor)


def build_variant(base: dict, suffix: str, factor: float, time_factor: float) -> dict:
    gate = copy.deepcopy(base)
    for wave in gate["waves"]:
        grew = False
        for entity in wave.get("entities", []):
            count = entity.get("count", 1)
            if count >= 2:
                entity["count"] = scaled(count, factor)
                grew = True
        if grew and "max_wave_time" in wave:
            wave["max_wave_time"] = scaled(wave["max_wave_time"], time_factor)
        scale_rewards(wave.get("rewards", []), factor, suffix)
    scale_rewards(gate.get("rewards", []), factor, suffix)
    return gate


def render(gate: dict) -> str:
    return json.dumps(gate, ensure_ascii=False, indent=2) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="只比對，不寫檔")
    args = parser.parse_args()

    stale = []
    for name in BASE_GATES:
        base = json.loads((GATE_DIR / f"{name}.json").read_text(encoding="utf-8"))
        for suffix, (factor, time_factor) in VARIANTS.items():
            path = GATE_DIR / f"{name}_{suffix}.json"
            text = render(build_variant(base, suffix, factor, time_factor))
            current = path.read_text(encoding="utf-8") if path.exists() else None
            if current == text:
                continue
            if args.check:
                stale.append(path.name)
            else:
                path.write_text(text, encoding="utf-8")
                print(f"wrote {path.relative_to(ROOT)}")

    if stale:
        print("過期的討伐令（跑 python3 scripts/build_gateway_variants.py）：" + ", ".join(stale))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
