"""畫 egsf:incomplete_extended_mag 的 16x16 材質（2026-12-18）。

序列組裝中的半成品彈匣：深藍鋼的彈匣本體只組到一半，上緣露出黃銅子彈，
右下角還沒裝上的部分只畫外框。顏色照公會軍械部的黃銅與深藍鋼（`11` §8 提案）。
用法（repo 根目錄）：python3 scripts/art/build_incomplete_mag.py
"""
from pathlib import Path

from PIL import Image

OUT = Path("kubejs/assets/egsf/textures/item/incomplete_extended_mag.png")

# 每一列 16 個字元：. 透明、O 外框、S 鋼、L 鋼的亮面、B 黃銅、b 黃銅暗面、- 未完成的虛線
ROWS = [
    "................",
    "......BB........",
    ".....BbbB.......",
    ".....OBBO.......",
    ".....OLSSO......",
    ".....OLSSO......",
    "......OLSSO.....",
    "......OLSSO.....",
    "......OLSSO.....",
    ".......OLSSO....",
    ".......OLS-.....",
    ".......OL..-....",
    "........O...-...",
    "........-.......",
    ".........-.-....",
    "................",
]
COLORS = {
    "O": (28, 34, 52, 255),
    "S": (58, 72, 104, 255),
    "L": (96, 116, 158, 255),
    "B": (214, 170, 82, 255),
    "b": (156, 112, 46, 255),
    "-": (96, 116, 158, 150),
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
