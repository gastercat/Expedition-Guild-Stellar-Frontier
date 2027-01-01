"""The guild's metal: nine alloys, and the one way light lies on them.

rena took it out of the Vanguard's tachi 斷潮 (.claude/art-briefs/astral_tachi/duanchao_metals,
2027-01-02), and the Project Maintainer wants it for all that is made from Chapter 7 on
(docs/design/ART_STYLE.md §5). An alloy is three colours, dark, middle and bright. A broad soft band
of glare leans across it, with a dark edge behind, and it is a little brighter towards the ground.

metal() is rena's, for a flat picture: u and v from 0 to 1, v downwards. alloyed() is the same light
in space, for mesh_paint.paint(alloys=...): the bands run on from part to part.
"""
import numpy as np

ALLOYS = {
    'steel': ('657892', 'c7d8ee', 'ffffff'),        # a blade's flat
    'edge': ('9bb0d1', 'e6f9ff', 'ffffff'),
    'navy': ('061127', '143568', '4776ab'),
    'shell': ('52617a', 'd6e4f4', 'ffffff'),        # the white of the guild's machines
    'black': ('080e1a', '233148', '405670'),
    'gun': ('202939', '485871', '92a9c6'),
    'gold': ('975625', 'ecaa43', 'ffedaf'),
    'blue': ('0a1b34', '214476', '5998ce'),
    'lip': ('40556e', '869ebc', 'cce5ff'),
}
LEAN = np.array([.62, .7, .36])                     # across the bands, in blocks
OFTEN = 2.1                                         # bands a block
MOST = 5                                            # on one thing: more of them are a zebra


def light(alloy, d, v, up=0):
    """d: where on the band, 0 to 1 and round again; v: 0 at the top, 1 at the ground; up: how far it faces the sky."""
    lo, mid, hi = (np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], float) for c in ALLOYS[alloy])
    mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[..., None]
    d = np.asarray(d, float) % 1
    v = np.broadcast_to(v, d.shape)
    body = mix(lo, mid, .54 + .19 * np.sin((d - .18) * 2 * np.pi) + .22 * v + .22 * up - .31 * np.exp(-((d - .66) / .064) ** 2))
    return mix(body, hi, .89 * np.exp(-((d - .48) / .13) ** 2) + .16 * v * v + .1 * np.clip(up, 0, 1))


def metal(alloy, width, height, repeat=2, tilt=.15):
    u, v = np.meshgrid(np.linspace(0, 1, width), np.linspace(0, 1, height))
    return light(alloy, u * repeat + tilt * v + .11, v).round().astype('uint8')


def alloyed(alloy, points, normals, every):
    """points in blocks; every: those of the whole thing, which say where it stands and how large it is."""
    low, high, across = every[:, 1].min(), every[:, 1].max(), every @ LEAN
    often = min(OFTEN, MOST / max(np.ptp(across), 1e-6))
    return light(alloy, points @ LEAN * often + .11, (high - points[:, 1]) / max(high - low, 1e-6), normals @ np.array([.12, .92, -.3]))
