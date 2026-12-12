#!/usr/bin/env python3
"""Draws the 16x16 icons of the two Ch6 boss spells, pixel by pixel.

Usage: python3 scripts/art/build_boss_spell_icons.py
"""
from pathlib import Path

from PIL import Image

OUT = Path(__file__).resolve().parents[2] / 'kubejs/assets/egsf/textures/gui/spell_icons'

# Four flame pillars, growing towards the viewer, over a dark city.
BURNING_CITY = (
    (' #1c0a0e', '.#34121a', 'r#8c1c14', 'R#c9341a', 'o#f0701c', 'y#ffb52e', 'Y#ffe36b', 'w#fff8d6', 'b#0f0608'),
    '''
              R 
             rRr
   .     .   RoR
  ..  . ..r  RyR
  ..  ..rR  RoyR
 ... ...RoR RyYo
 ......rRyR RyYo
 ..r...RoyR oYwy
...Rr..RyYo oYwy
..RoR.roYwo yYwy
.rRyRrRoYwyRyYwY
brRYorRyYwyoyYwY
browyRoyYwyoYwwY
broYyRoYwYyoYwwY
bRoyoRoyYyoRyYYy
bbRRrbRRooRbRooR''')
# A stomp: broken dark plates thrown outwards, magma in the cracks.
HELL_QUAKE = (
    (' #1a1214', '.#2a1d1f', 'd#41302f', 'D#5f4844', 'L#86685e', 'r#9c2413', 'o#ee6a1b', 'y#ffc23c', 'w#fff3c4'),
    '''
   LL      LL   
  LDDd    LDDd  
  DDdd .. DDdd  
   dd ....  d   
 L  .  ..  .  L 
LDd . .oo. . LDd
Ddd  r.yy.r  Ddd
 d  .royyor.  d 
  .r.oywwyo.r.  
 .royyywwyyyor. 
LDro.oywwyo.orLD
DDdr.royyor.rDDd
dd .rL.oo.Lr. dd
 .r.LDdrrLDd.r. 
 r..Ddd..Ddd..r 
...  d .. d  ...''')


def draw(name, palette, art):
    colours = {p[0]: tuple(int(p[2 + i:4 + i], 16) for i in (0, 2, 4)) + (255,) for p in palette}
    rows = art.strip('\n').split('\n')
    assert len(rows) == 16 and all(len(r) <= 16 for r in rows), name
    image = Image.new('RGBA', (16, 16))
    for y, row in enumerate(rows):
        for x, char in enumerate(row.ljust(16)):
            image.putpixel((x, y), colours[char])
    image.save(OUT / f'{name}.png')


if __name__ == '__main__':
    draw('burning_city', *BURNING_CITY)
    draw('hell_quake', *HELL_QUAKE)
