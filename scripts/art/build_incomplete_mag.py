"""畫 egsf:incomplete_extended_mag 的 16x16 材質（2026-12-18，2026-12-21 重畫）。

序列組裝中的半成品彈匣。2026-12-21 照 Project Maintainer 給的 GPT 設計圖重畫
（`.claude/art-briefs/incomplete_mag_gpt.webp`，不放進 repo）：深藍鋼本體、上緣黃銅子彈、
金色夾臂、中間青色水晶、下方玻璃窗。直接縮圖到 16x16 會糊掉，所以照它手繪。
再畫得「更半成品」（Project Maintainer）：只裝了一顆子彈，另一格空著；
右邊夾臂還沒鎖上、斜斜掛著；下方的玻璃窗外殼還沒裝，只有半透明虛線外框。

用法（repo 根目錄）：python3 scripts/art/build_incomplete_mag.py
"""
from pathlib import Path

from PIL import Image

OUT = Path("kubejs/assets/egsf/textures/item/incomplete_extended_mag.png")

# 每一列 16 個字元：. 透明、O 外框、S 鋼、L 鋼的亮面、D 鋼的暗面、
# B 黃銅、b 黃銅暗面、G 金夾臂、g 金夾臂暗面、C 水晶、c 水晶暗面、e 空的彈位、- 未完成外框
ROWS = [
    "................",
    ".....BB..ee.....",
    "....BBbb.e.e....",
    "....OBbOOeeO....",
    "...OLSSSSSSDO...",
    "...OLSSbSSSDO...",
    ".GgOLSGCCGSDO...",
    ".GgOLSGCcGSDOg..",
    "..GOLSGCcGSDO.gG",
    "..GOLSgCcgSDO..g",
    "...OLSSggSSDO...",
    "...ODDDDDDDDO...",
    "...-.c.c.c.-....",
    "....c.c.c.c.-...",
    "...-.......-....",
    "....-.-.-.-.....",
]
COLORS = {
    "O": (22, 24, 40, 255),
    "S": (66, 74, 104, 255),
    "L": (118, 130, 170, 255),
    "D": (42, 46, 70, 255),
    "B": (236, 190, 92, 255),
    "b": (166, 112, 44, 255),
    "G": (222, 168, 70, 255),
    "g": (150, 98, 36, 255),
    "C": (120, 232, 244, 255),
    "c": (40, 150, 186, 255),
    "e": (60, 64, 90, 160),
    "-": (150, 166, 204, 140),
}


def main() -> None:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(ROWS):
        assert len(row) == 16, (y, row)
        for x, ch in enumerate(row):
            if ch in COLORS:
                img.putpixel((x, y), COLORS[ch])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
