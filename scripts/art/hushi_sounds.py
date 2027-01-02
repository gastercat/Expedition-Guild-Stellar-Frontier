"""What 弧矢 sounds like.

    python3 scripts/art/hushi_sounds.py <daffas_arsenal jar> [reel.wav]

- shoot: ten of them a second, so each is short and high: a beam that falls in an eighth of a second over the dry
  crack of a real rifle (gun_sounds.py: a shot made from sums alone sounds like a toy).
- heavy: on top of it when the marksman's form fires (startup_scripts/eg_hushi.js): all the heat leaves at once, a deep
  blow, a tear and a long chord. In kubejs/assets, as the gun pack knows only one shot for both forms.
- change: the barrel runs out. Three pieces, three latches, and a tone that climbs until the last one holds.

The crack is from Daffa's Arsenal (CC BY-NC 4.0), see credits.txt; the rest is made here.
"""
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np

import gun_sounds as gs
from cannon_sounds import RATE, band, drive, env, hall, noise, put, sweep

ROOT = Path(__file__).resolve().parents[2]
PACK, KUBE = ROOT / 'tacz/egsf_armory/assets/egsf/tacz_sounds/hushi', ROOT / 'kubejs/assets/egsf/sounds/hushi'
time = lambda s: np.arange(int(s * RATE)) / RATE


def level(x, want):
    """As loud as wanted in its first quarter second, and never over the top."""
    first = lambda y: np.sqrt((y[:RATE // 4] ** 2).mean())
    k = want / first(x)
    for _ in range(12):
        k *= want / first(np.tanh(x * k))
    x = np.tanh(x * k) * .98
    fade = int(.25 * len(x))
    x[-fade:] *= (np.linspace(1, 0, fade) ** 2)[:, None]
    return x


def shoot(body, soft):
    t = time(.42 if soft else .6)
    crack = gs.pitched(body, 1.35, len(t))
    crack = crack / np.sqrt((crack[:RATE // 4] ** 2).mean()) * .11
    beam = drive(sweep(620 + 3900 * np.exp(-t * 26)) + .45 * sweep(934 + 5200 * np.exp(-t * 30)), 1.5) * np.exp(-t * 19)
    hum = np.sin(2 * np.pi * 311 * t) * np.exp(-t * 22)
    ring = gs.ping(t, (1864.7, 2793.8, 3729.3), 13, 11) * env(t, (0, 0), (.015, 1), (9, 1))
    k = .45 if soft else 1
    return level(crack * k + gs.wide(beam * .3 + hum * .22 * k + ring * .035), .2 if soft else .27)


def heavy():
    t = time(2.6)
    blow = drive(sweep(34 + 130 * np.exp(-t * 20)) * np.exp(-t * 5), 2)
    tear = drive(sweep(180 + 5200 * np.exp(-t * 11)) + .5 * sweep(182 + 3300 * np.exp(-t * 9)), 1.8) * np.exp(-t * 6.5)
    chord = gs.ping(t, (466.2, 698.5, 932.3, 1396.9, 1864.7, 2793.8), 1.9, 5) * env(t, (0, 0), (.05, 1), (9, 1))
    air = band(noise(len(t), 9), 900, 9000) * np.exp(-t * 12)
    return level(hall(blow * .5 + tear * .3 + chord * .09 + air * .16, 2.6, .5, 3, 5200)[:len(t)], .34)


def change():
    t = time(.95)
    out = np.zeros((len(t), 2))
    slide = band(noise(len(t), 4), 700, 5200) * env(t, (0, 0), (.14, .2), (.2, 1), (.66, .8), (.72, 0), (9, 0))
    climb = np.sin(2 * np.pi * np.cumsum(260 + 620 * np.clip(t / .72, 0, 1) ** 2) / RATE) * env(t, (0, 0), (.1, .4), (.68, 1), (.8, 0), (9, 0))
    wing = band(noise(len(t), 6), 250, 1800) * env(t, (0, 0), (.05, 1), (.22, 0), (9, 0))
    out += gs.wide(slide * .16 + climb * .1 + wing * .3)
    for at, f, loud in ((.3, 1500, .5), (.5, 1750, .6), (.7, 2100, 1)):       # the latches
        s = time(.22)
        latch = (band(noise(len(s), int(f)), 1200, 9000) * np.exp(-s * 90) * .7 + gs.ping(s, (f, f * 1.52, f * 2.31), 26, int(f)) * .3) * loud
        put(out, gs.wide(latch * .45), at)
    last = time(.25)
    put(out, gs.wide(gs.ping(last, (1864.7, 2793.8), 12, 3) * .12), .7)
    return np.tanh(out * 1.5) * .8


def mono(x):
    one = x.mean(1, keepdims=True)
    return np.tanh(one * np.sqrt((x ** 2).mean() / (one ** 2).mean())) * .95


def main():
    jar = zipfile.ZipFile(sys.argv[1])
    read = lambda p: gs.read(jar.read(f'{gs.DAFFA}{p}.ogg'))
    loud, soft = shoot(read('hk416/daffas_hk4162'), False), shoot(read('supressor/daffas_rifle'), True)
    big, run = heavy(), change()
    for name, x in (('shoot', loud), ('silence', soft)):
        gs.write(PACK / f'{name}.ogg', x)
        gs.write(PACK / f'{name}_3p.ogg', mono(x))
    gs.write(PACK / 'change.ogg', run)
    gs.write(KUBE / 'heavy.ogg', mono(big))                 # one channel: heard from where it was fired
    if len(sys.argv) > 2:
        reel = np.zeros((int(9 * RATE), 2))
        for i in range(14):
            put(reel, loud, .3 + i * .1)
        put(reel, run, 2.3)
        for at in (3.6, 5.6):
            put(reel, loud, at)
            put(reel, big * .9, at)
        raw = (np.clip(reel * .8, -1, 1) * 32767).astype('<i2').tobytes()
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(RATE), '-ac', '2', '-i', '-', sys.argv[2]], input=raw, check=True)
    print({n: (round(float(np.abs(x).max()), 2), round(float(np.sqrt((x[:RATE // 4] ** 2).mean())), 2), round(len(x) / RATE, 2)) for n, x in (('shoot', loud), ('silence', soft), ('heavy', big), ('change', run))})


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main()
