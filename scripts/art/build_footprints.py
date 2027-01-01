#!/usr/bin/env python3
"""Draw the footprints on the moon: a pair of boots pressed into the dust, seven years old.

    python3 scripts/art/build_footprints.py

Two pictures (left foot first, right foot first), flat on top of the ground. Placed by
kubejs/server_scripts/eg_harbinger_site.js. docs/design/12_EGSF_Chapter_Content.md §3 "先驅者與終章".
"""
import json
import os

from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../kubejs/assets/egsf")
DARK, TREAD, EDGE = (16, 17, 22, 240), (44, 45, 52, 235), (186, 188, 199, 200)
SOLE = ["..####..", ".######.", "########", "########", "########", ".######.", ".######.", "..####..", "..####..", ".######.", ".######.", ".######.", "..####.."]


def foot(image, x0, y0):
    inside = {(x, y) for y, row in enumerate(SOLE) for x, c in enumerate(row) if c == "#"}
    for x, y in inside:
        image.putpixel((x0 + x, y0 + y), TREAD if y % 3 == 1 else DARK)
    for x, y in {(x + a, y + b) for x, y in inside for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))} - inside:      # the dust pushed up round it
        if 0 <= x0 + x < 32 and 0 <= y0 + y < 32:
            image.putpixel((x0 + x, y0 + y), EDGE)


def main():
    for name, places in (("a", ((3, 1), (20, 17))), ("b", ((20, 1), (3, 17)))):
        image = Image.new("RGBA", (32, 32))
        for x, y in places:
            foot(image, x, y)
        image.save(os.path.join(ROOT, f"textures/block/old_footprints_{name}.png"))
        model = {"credit": "Expedition Guild", "ambientocclusion": False, "render_type": "minecraft:translucent", "textures": {"particle": "ad_astra:block/moon_sand", "top": f"egsf:block/old_footprints_{name}"},
                 "elements": [{"from": [0, 0.15, 0], "to": [16, 0.15, 16], "shade": False, "faces": {"up": {"texture": "#top", "uv": [0, 0, 16, 16]}}}]}
        with open(os.path.join(ROOT, f"models/block/old_footprints_{name}.json"), "w") as f:
            json.dump(model, f, indent=1)
            f.write("\n")


main()
