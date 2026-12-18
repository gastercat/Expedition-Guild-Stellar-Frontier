"""畫三種修補包的 16x16 材質（2026-12-18）。

一個帆布工具包，上面綁一條帶子，扣環的顏色分階級：鐵（Ch1–3）、裂隙紫（Ch4）、
龍骨白（Ch5–6）。用法（repo 根目錄）：python3 scripts/art/build_repair_kits.py
"""
from pathlib import Path

from PIL import Image

OUT_DIR = Path("kubejs/assets/egsf/textures/item")

# . 透明、O 外框、C 帆布、c 帆布暗面、S 帶子、K 扣環、k 扣環暗面、W 板手
ROWS = [
    "................",
    "................",
    ".......WW.......",
    "......W..W......",
    "...OOOOWWOOOO...",
    "..OCCCCCCCCCCO..",
    "..OCCCCCCCCCcO..",
    "..OSSSSKKSSSSO..",
    "..OSSSSKkSSSSO..",
    "..OCCCCCCCCCcO..",
    "..OCCCCCCCCCcO..",
    "..OccCCCCCCccO..",
    "..OcccccccccccO.",
    "...OOOOOOOOOOO..",
    "................",
    "................",
]
BASE = {
    "O": (46, 36, 28, 255),
    "C": (150, 120, 82, 255),
    "c": (112, 88, 60, 255),
    "S": (70, 54, 40, 255),
    "W": (150, 156, 168, 255),
}
TIERS = {
    "repair_kit_iron": ((200, 204, 212, 255), (128, 132, 140, 255)),
    "repair_kit_rift": ((176, 102, 230, 255), (104, 52, 150, 255)),
    "repair_kit_dragon": ((236, 228, 206, 255), (168, 156, 128, 255)),
}


def main() -> None:
    for name, (buckle, buckle_dark) in TIERS.items():
        colors = dict(BASE, K=buckle, k=buckle_dark)
        img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        for y, row in enumerate(ROWS):
            assert len(row) == 16, (y, row)
            for x, ch in enumerate(row):
                if ch in colors:
                    img.putpixel((x, y), colors[ch])
        out = OUT_DIR / f"{name}.png"
        img.save(out)
        print("wrote", out)


if __name__ == "__main__":
    main()
