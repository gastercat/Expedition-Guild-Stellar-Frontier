#!/usr/bin/env python3
"""Draw the spare core and the seat of the orrery in the outpost on the moon.

    python3 scripts/art/build_orrery_seat.py

The spare core is the broken clockwork core (textures/item/clockwork_core.png) in cold steel: it
was never used. The seat is a brass cup of boxes in the niche of the foot, with the core standing
in it once it is lit. docs/design/12_EGSF_Chapter_Content.md §3 "C 級的台詞".
"""
import colorsys
import json
import os

from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../kubejs/assets/egsf")


def spare():
    old = Image.open(os.path.join(ROOT, "textures/item/clockwork_core_glowing.png")).convert("RGBA")
    new = Image.new("RGBA", old.size)
    for x in range(old.width):
        for y in range(old.height):
            r, g, b, a = old.getpixel((x, y))
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if h < 0.2 or h > 0.9:                      # the brass
                h, s = 0.58, s * 0.35
            new.putpixel((x, y), tuple(round(c * 255) for c in colorsys.hsv_to_rgb(h, s, v)) + (a,))
    new.save(os.path.join(ROOT, "textures/item/spare_core.png"))


def box(a, b, texture, **more):
    return {"from": a, "to": b, **more, "faces": {side: {"texture": texture} for side in ("north", "east", "south", "west", "up", "down")}}


def seat(lit):
    parts = [box([2, 0, 2], [14, 2, 14], "#dark"), box([4, 2, 4], [12, 4, 12], "#brass")]
    for x in (3, 11):
        for z in (3, 11):
            parts.append(box([x, 2, z], [x + 2, 7 if z == 3 else 5, z + 2], "#brass"))
    if lit:
        plane = {"north": {"texture": "#core", "uv": [0, 0, 16, 16]}, "south": {"texture": "#core", "uv": [0, 0, 16, 16]}}
        for angle in (-22.5, 22.5):
            parts.append({"from": [3, 4, 8], "to": [13, 14, 8], "shade": False, "rotation": {"origin": [8, 8, 8], "axis": "y", "angle": angle}, "faces": plane,
                          "forge_data": {"block_light": 15, "sky_light": 15}})
    model = {"credit": "Expedition Guild", "parent": "minecraft:block/block", "render_type": "minecraft:cutout",
             "textures": {"particle": "create:block/brass_block", "brass": "create:block/brass_block", "dark": "minecraft:block/deepslate_bricks", "core": "egsf:item/spare_core"}, "elements": parts}
    with open(os.path.join(ROOT, f"models/block/orrery_seat_{'on' if lit else 'off'}.json"), "w") as f:
        json.dump(model, f, indent=1)
        f.write("\n")


spare()
seat(False)
seat(True)
