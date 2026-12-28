"""The sounds of 元素刃, made from sums like those of 墜星 and 緘默之翼. The tools
are cannon_sounds.py's and staff_sounds.py's. Needs numpy and ffmpeg.

    python3 scripts/art/blade_sounds.py <folder> [--ship]

Writes the OGG files and track.wav, all of them as one strike; with --ship they
also go into kubejs/assets/egsf. When each is played: kubejs/server_scripts/eg_star_mark_blade.js.

- open: the rings of the staff spring apart, the light runs out to its full
        length, and small bells climb until the blade is full (FULL seconds).
- cut:  the first cut: air torn along ten blocks, and glass singing after it.
- back: the second one, lower and heavier.
- hit:  what a cut does to somebody: a dull blow, crystal that cracks, a short ring.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

from cannon_sounds import RATE, band, chord, clank, clock, drive, env, hall, noise, ogg, put, sweep
from staff_sounds import glass

LOUD = {'open': .55, 'cut': .8, 'back': .85, 'hit': .8}
FULL = 1.3                         # EG_STARMARK.blade.charge, in seconds
STRIKE = (0, 'open'), (1.6, 'cut'), (1.6, 'hit'), (2.25, 'back'), (2.25, 'hit')     # for track.wav


def shine(seconds, low, high, seed):
    """A blade that leaves its sheath: tones that slide upwards, a little out of tune."""
    t = clock(seconds)
    f = low + (high - low) * np.clip(t / seconds, 0, 1) ** .55
    return sum(sweep(f * r) * level for r, level in ((1, .5), (1.507, .35), (2.03, .25), (2.71, .16))) + band(noise(len(t), seed), 3200, 11000) * .35


def make_open():
    """Nothing in it is low: a hum under it sounded like the railgun (Yoi, 2026-12-28)."""
    t = clock(2)
    x = np.zeros(len(t))
    for k, f in enumerate((1568, 1975.5, 2637)):                             # three rings let go
        put(x, glass(f, .5, k) * .34, .055 * k)
    out = shine(.5, 900, 3100, 303)
    put(x, out * env(clock(.5), (0, 0), (.05, .3), (.17, 1), (.5, 0)) * .8, .17)
    air = band(noise(len(t), 304), 2600, 11000) * env(t, (0, 0), (.16, .05), (.3, .5), (.6, .1), (FULL, .2), (1.4, 0), (2, 0))
    notes = 587.3, 740, 880, 1174.7, 1480, 1760, 2349.3, 2960                # it fills: a run of little bells, faster and faster
    for k, f in enumerate(notes):
        put(x, glass(f, .8, k) * (.16 + .025 * k), .42 + (FULL - .46) * (1 - (1 - k / len(notes)) ** 1.5))
    pad = chord(t, 305, (587.3, 880, 1174.7, 1760)) * env(t, (0, 0), (.45, .1), (FULL, .5), (1.6, .2), (2, 0))
    x = x + air * .55 + pad * (1 + .15 * sweep(4 + 9 * np.clip(t / FULL, 0, 1)))
    for k, f in enumerate((1174.7, 1760, 2349.3, 3520)):                     # full
        put(x, glass(f, .7, k) * (.5 - .08 * k), FULL + .012 * k)
    return hall(band(x, 420, 16000), 1.3, .5, 306, 8500)


def swing(low, seed, notes):
    """Air is torn: loud at once, brightest as it goes by, then glass."""
    t = clock(1)
    x = np.zeros(len(t))
    rip = sum(band(noise(len(t), seed + k), a, b) * env(t, (0, 0), (p - .035, .25), (p, 1), (p + w, .16), (p + 3.2 * w, 0), (9, 0)) * g
              for k, (a, b, p, w, g) in enumerate(((140 * low, 900 * low, .05, .1, 1.5), (900 * low, 3800, .065, .07, 1.1), (3800, 12000, .08, .05, .55))))
    fall = drive(sweep(60 * low + 240 * low * np.exp(-t * 13)) * np.exp(-t * 9), 1.8) * .9
    x = x + drive(rip, 1.4) + fall
    zing = clock(.34)
    put(x, sum(sweep((f0 + 900 * np.exp(-zing * 9)) * low) for f0 in (900, 1370, 2110)) * np.exp(-zing * 10) * .13, .04)
    for k, f in enumerate(notes):
        put(x, glass(f, .8, k) * .13, .07 + .03 * k)
    return hall(x, 1.1, .5, seed + 9, 5200)


def make_cut():
    return swing(1, 310, (1174.7, 1480, 1975.5))


def make_back():
    return swing(.68, 320, (880, 1174.7, 1480))


def make_hit():
    t = clock(.8)
    blow = drive(sweep(48 + 150 * np.exp(-t * 30)) * np.exp(-t * 11), 2.6) * 1.4
    flesh = band(noise(len(t), 330), 160, 1500) * np.exp(-t * 34) * 1.5
    x = blow + flesh + band(noise(len(t), 331), 1800, 9000) * np.exp(-t * 60) * .9
    rng = np.random.default_rng(332)
    for k in range(9):                                                       # splinters
        put(x, glass(rng.uniform(1700, 5200), .25, k) * np.exp(-clock(.25) * 14) * rng.uniform(.12, .3), .012 + rng.uniform(0, .16))
    put(x, glass(740, .7) * .28, .01)
    return hall(drive(x, 1.3), .7, .35, 333, 5500)


def sounds():
    out = {}
    for name, loud in LOUD.items():
        x = globals()[f'make_{name}']()
        x = x[:np.nonzero(np.abs(x).max(1) > .004 * np.abs(x).max())[0][-1] + 1]
        x = loud * x / np.abs(x).max()
        n = int(.05 * RATE)
        x[-n:] *= np.linspace(1, 0, n)[:, None]
        out[name] = x
    return out


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    made = sounds()
    whole = np.zeros((int(4.6 * RATE), 2))
    for at, n in STRIKE:
        put(whole, made[n] * .75, at)
    raw = (np.clip(whole, -1, 1) * 32767).astype('<i2').tobytes()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(RATE), '-ac', '2', '-i', '-', str(out / 'track.wav')], input=raw, check=True)
    for n, x in made.items():
        first = np.argmax(np.abs(x).max(1) > .5 * np.abs(x).max()) / RATE
        print(f'{n}: {len(x) / RATE:.2f} s, half as loud as it gets at {first:.3f} s, level {np.sqrt((x ** 2).mean()):.3f}')
        (out / f'{n}.ogg').write_bytes(ogg(x))
    if '--ship' in sys.argv:
        home = Path(__file__).parents[2] / 'kubejs/assets/egsf'
        (home / 'sounds/element_blade').mkdir(parents=True, exist_ok=True)
        for n in made:
            (home / f'sounds/element_blade/{n}.ogg').write_bytes((out / f'{n}.ogg').read_bytes())
        listed = json.loads((home / 'sounds.json').read_text())
        listed.update({f'element_blade.{n}': {'sounds': [f'egsf:element_blade/{n}']} for n in made})
        (home / 'sounds.json').write_text(json.dumps(listed, indent=2) + '\n')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
