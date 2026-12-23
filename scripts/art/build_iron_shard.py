#!/usr/bin/env python3
"""畫「看不懂的鐵片」的物品圖示（16×16）。

    python3 scripts/art/build_iron_shard.py
"""
from pathlib import Path

from PIL import Image

OUT = Path("kubejs/assets/egsf/textures/item/iron_shard.png")
# 斷掉的半塊鐵片：o 外框、a 亮面、b 中間、c 暗面、r 鏽、g 刻痕（三個一樣的字）
ROWS = [
    "................",
    ".....oooooo.....",
    "...ooaaaaabo....",
    "..oaaaaabbbbo...",
    "..oagagabbbbo...",
    "..oaaggabbbo....",
    "..oabgabbbbbo...",
    "..oabbbbbgbgbo..",
    "...oabbbbbggco..",
    "...oabrbbbgcco..",
    "..oabrrbbbbccco.",
    "..oabbgbgbbcco..",
    "...obbbggbcco...",
    "....obbgcco.....",
    ".....oooo.......",
    "................",
]
COLORS = {"o": "#2B2D33", "a": "#A9AEB5", "b": "#7F858D", "c": "#5B6068", "r": "#8A5236", "g": "#34373E"}

img = Image.new("RGBA", (16, 16))
for y, row in enumerate(ROWS):
    for x, key in enumerate(row):
        if key != ".":
            img.putpixel((x, y), tuple(bytes.fromhex(COLORS[key][1:])) + (255,))
OUT.parent.mkdir(parents=True, exist_ok=True)
img.save(OUT)
print(f"wrote {OUT}")
