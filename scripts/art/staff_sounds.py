"""The sounds of 蒼穹聖扉 · 緘默之翼, made from sums like those of 墜星. Used by
build_broken_staff.py; the tools are cannon_sounds.py's. Needs numpy and ffmpeg.

- shut:    a gate as tall as a cathedral falls shut: stone on stone, the bar
           dropping home, a great bell that is struck by it, a choir in the echo.
- draw:    the lanterns write a circle: glass that is stroked, four notes upwards.
- release: the circle is let go: one bright stroke, and air.
- wake:    taken in the hand: wings beat open, the rings run up, glass upwards, a breath of choir.
- sleep:   put away: glass downwards, the wings fold, and a small bar falls to.
"""
import numpy as np

from cannon_sounds import RATE, band, chord, clank, clock, drive, env, hall, noise, put, sweep

LOUD = {'shut': .97, 'draw': .3, 'release': .42, 'wake': .5, 'sleep': .42}


def bell(f, seconds, seed=0):
    """A church bell with its hum note, its minor third and its slow beating."""
    t, out = clock(seconds), 0
    for k, (ratio, level, decay) in enumerate(((.5, .8, .5), (1, 1, .75), (1.19, .6, 1), (1.5, .45, 1.3), (2, .7, 1.5), (2.52, .3, 2.2), (3.01, .28, 2.8), (4.17, .2, 3.8), (5.43, .14, 5.2))):
        for off in (0, .0016):
            out = out + level * np.sin(2 * np.pi * f * ratio * (1 + off) * t + k + seed) * np.exp(-t * decay)
    return out / 4 + band(noise(len(t), 200 + seed), 900, 7000) * np.exp(-t * 55) * .35


def glass(f, seconds, seed=0):
    t = clock(seconds)
    return sum(level * np.sin(2 * np.pi * f * r * t + seed) * np.exp(-t * d) for r, level, d in ((1, 1, 3), (2.76, .4, 5), (5.4, .18, 8))) * np.clip(t / .006, 0, 1)


def make_shut():
    t = clock(4.6)
    stone = drive(band(noise(len(t), 210), 28, 320) * np.exp(-t * 6), 2.6) * 1.5
    sub = drive(sweep(26 + 92 * np.exp(-t * 11)) * np.exp(-t * 1.5) * 1.5, 2.4) * 1.5
    crack = band(noise(len(t), 211), 700, 8000) * np.exp(-t * 42) * 1.1
    x = stone + sub + crack
    put(x, clank(5.5, 212, 2) * 1.1, .015)
    put(x, clank(3.4, 213, 1.6) * .75, .3)                                   # the bar
    put(x, bell(98, 4.5) * 1.15, .03)
    put(x, bell(196, 3.5, 1) * .35, .05)
    x = x + chord(t, 214, (98, 146.8, 196, 246.9, 293.7, 392, 587.3)) * env(t, (0, 0), (.5, .1), (1.3, .5), (2.6, .4), (4.6, 0))
    for k, (f, at) in enumerate(((1174.7, .5), (1568, .68), (1975.5, .86), (2349.3, 1.1))):
        put(x, glass(f, 1.6, k) * .07, at)
    return drive(hall(x, 5.5, 1, 215, 3800, .04) * .5, 1.8)


def make_draw():
    x = np.zeros(int(1.5 * RATE))
    for k, f in enumerate((587.3, 740, 880, 1174.7)):
        put(x, glass(f, 1, k) * (.6 + .12 * k), .17 * k)
    t = clock(1.5)
    x = x + band(noise(len(t), 220), 2200, 8000) * env(t, (0, 0), (.6, .1), (.9, 0), (1.5, 0))
    return hall(x, 1.8, .8, 221, 6500)


def make_release():
    t = clock(1.3)
    air = band(noise(len(t), 230), 500, 6000) * env(t, (0, 0), (.02, 1), (.28, .25), (1.3, 0)) ** 1.4 * .8
    x = air + sweep(90 + 120 * np.exp(-t * 14)) * np.exp(-t * 7) * .7
    for k, f in enumerate((1174.7, 1480, 1760, 2349.3)):
        put(x, glass(f, 1.1, k) * .3, .012 * k)
    return hall(x, 2, .7, 231, 6500)


def flap(seconds, seed, low=180, high=2600):
    """One beat of a large wing."""
    t = clock(seconds)
    u = t / seconds
    return band(noise(len(t), seed), low, high) * np.sin(np.pi * u ** .6) ** 2 + sweep(48 + 40 * (1 - u)) * np.sin(np.pi * u) ** 2 * .5


def make_wake():
    x = np.zeros(int(2.2 * RATE))
    put(x, flap(.42, 240) * .9, 0)
    put(x, flap(.34, 241, 300, 4200) * .5, .24)
    for k, (f, at) in enumerate(((440, .1), (587.3, .2), (740, .3), (880, .4), (1174.7, .52), (1480, .66))):
        put(x, glass(f, 1.2, k) * (.3 + .05 * k), at)
    t = clock(2.2)
    spin = sweep(70 + 150 * np.clip(t / .7, 0, 1) ** 2) * env(t, (0, 0), (.5, .22), (.8, .1), (1.4, 0), (2.2, 0))
    x = x + spin + chord(t, 242, (293.7, 440, 587.3, 740)) * env(t, (0, 0), (.6, .1), (1, .42), (2.2, 0))
    put(x, clank(.7, 243, .5) * .16, .62)                                    # the crown settles
    return hall(x, 2.2, .7, 244, 6000)


def make_sleep():
    x = np.zeros(int(1.4 * RATE))
    for k, (f, at) in enumerate(((1174.7, 0), (880, .09), (740, .18), (587.3, .28), (440, .38))):
        put(x, glass(f, .8, k) * (.42 - .04 * k), at)
    put(x, flap(.4, 250, 160, 2000) * .8, .16)
    put(x, clank(1.5, 251, .8) * .5, .5)
    return hall(x, 1.6, .55, 252, 4200)


def sounds():
    out = {}
    for name, loud in LOUD.items():
        x = globals()[f'make_{name}']()
        x = loud * x / np.abs(x).max()
        n = int(.03 * RATE)
        x[-n:] *= np.linspace(1, 0, n)[:, None]
        out[name] = x
    return out
