"""The sounds of 紫電神諭: the guns 霆鳴 and 天罰, and the bow 雷弦.

    python3 scripts/art/thunder_sounds.py <daffas_arsenal jar> [reel.wav]

Guns: each keeps a real recording as its body (scarhahaha and wawan2000 of Daffa's
Arsenal, CC BY-NC 4.0, may be changed, see credits.txt) and gets lightning on top.
霆鳴 fires ten times a second, so its spark is short; behind 天罰 the thunder rolls
away. Reloading keeps Daffa's own clicks and adds the current: it breaks off with
the old magazine, runs up with the new one and jumps over with the bolt.

Bow: nothing but sums, after what a compound bow does within a third of a second:
the release clicks, the string slaps into its stop, cams and limbs thump, the cables
buzz, and the arrow hisses away. Three takes, so no two shots are the same.

Stereo for whoever holds the gun; *_3p and the bow are mono, because the game only
makes mono sounds quieter with distance. Needs numpy, ffmpeg and libsndfile.
"""
import json
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np

from cannon_sounds import RATE, band, clock, drive, env, hall, noise, put, sweep
from gun_sounds import DAFFA, pitched, read, wide, write

ROOT = Path(__file__).resolve().parents[2]
GUNS = ROOT / 'tacz/egsf_armory/assets/egsf/tacz_sounds'
HOME = ROOT / 'kubejs/assets/egsf'
BODY = {'thunder_assault': ('scarhahaha/daffas_scar_hahahahahahahahahahahahahahahahahahahahahahahahahahahahahahahaahahahahahhaahaha', .95, 1.3, .33),
        'thunder_marksman': ('wawan2000/daffas_wawan2000_shoot', .9, 3.2, .42)}      # recording, pitch, seconds, level of the first quarter second


def crackle(n, rate, seed, low=1500, high=11000, decay=900):
    """Sparks: short bursts at random moments. rate: how many a second, a number or one for every sample."""
    rng = np.random.default_rng(seed)
    hit = (rng.random(n) < np.broadcast_to(rate, n) / RATE) * rng.uniform(.25, 1, n) ** 2 * rng.choice([-1, 1], n)
    t = np.arange(int(.03 * RATE)) / RATE
    burst = rng.standard_normal(len(t)) * np.exp(-t * decay)
    return band(np.convolve(hit, burst)[:n], low, high)


def zap(t, high, low, fast, seed):
    """An arc that jumps: a buzzing tone that falls, torn by noise."""
    f = low + (high - low) * np.exp(-t * fast)
    tone = drive(sweep(f) + .6 * sweep(f * 1.51), 3)
    tear = np.clip(band(noise(len(t), seed), 40, 700) * .9 + .7, 0, 2)
    return band(tone * tear, 250, 12000)


def rumble(t, seed, slow=1.5):
    """Thunder rolling away."""
    lumps = np.clip(1 + 1.3 * band(noise(len(t), seed + 1), .5, 5) / max(1e-9, np.abs(band(noise(len(t), seed + 1), .5, 5)).max()), .1, 2)
    x = band(noise(len(t), seed), 32, 240)
    return x / np.abs(x).max() * lumps * np.exp(-t * slow)


def thunder(name, t, soft):
    n = len(t)
    if name == 'thunder_assault':
        spark = zap(t, 5200, 420, 34, 1) * np.exp(-t * 30) + crackle(n, 900 * np.exp(-t * 14), 2) * 1.2
        low = drive(sweep(48 + 110 * np.exp(-t * 34)) * np.exp(-t * 15), 1.8) + rumble(t, 3, 5.5) * .25
        return wide(spark * (.13 if soft else .26) + low * (.1 if soft else .36))
    clap = drive(band(noise(n, 5), 500, 9000), 1.4) * np.exp(-t * 26) + zap(t, 7000, 180, 13, 6) * np.exp(-t * 8) * .8
    sparks = crackle(n, 1500 * np.exp(-t * 5.5), 7) * 1.4
    low = drive(sweep(34 + 130 * np.exp(-t * 20)) * np.exp(-t * 5), 2)
    dry = clap * (.12 if soft else .32) + sparks * (.09 if soft else .24) + low * (.12 if soft else .42)
    return hall(dry, 2.2, .3, 8, 5200)[:n] + wide(rumble(t, 9, 1.5) * env(t, (0, 0), (.12, 1), (9, 1)) * (.07 if soft else .3), .011)


def level(x, want):
    first = lambda y: np.sqrt((y[:RATE // 4] ** 2).mean())
    k = want / first(x)
    for _ in range(12):
        k *= want / first(np.tanh(x * k))
    return np.tanh(x * k) * .98


def faded(x, share=.25):
    n = int(share * len(x))
    x[-n:] *= (np.linspace(1, 0, n) ** 2).reshape(-1, *[1] * (x.ndim - 1))
    return x


def shot(name, body, soft):
    _, pitch, long, loud = BODY[name]
    n = int(long * (.7 if soft else 1) * RATE)
    x = pitched(body, pitch, n)
    if not soft:
        x = np.stack([band(c, 55, 16000) + .6 * band(c, 900, 14000) for c in x.T], 1)
    x = x / np.sqrt((x[:RATE // 4] ** 2).mean()) * .2 + thunder(name, np.arange(n) / RATE, soft)
    return faded(level(x, loud * (.75 if soft else 1)))


def handling():
    """What the current does while a hand works on the gun; laid over Daffa's clicks."""
    out = {}
    t = clock(.5)
    out['mag_out'] = zap(t, 900, 60, 9, 20) * np.exp(-t * 8) * .5 + crackle(len(t), 420 * np.exp(-t * 7), 21) + sweep(320 * np.exp(-t * 5) + 40) * np.exp(-t * 6) * .35
    t = clock(.95)
    rise = np.clip(t / .7, 0, 1)
    coil = drive(sweep(110 + 760 * rise ** 1.6) + .5 * sweep(165 + 1140 * rise ** 1.6), 1.6) * env(t, (0, 0), (.06, .35), (.68, .8), (.74, 0), (1, 0))
    out['mag_in'] = band(coil, 90, 5000) * .4 + crackle(len(t), 60 + 700 * rise ** 3 * (t < .74), 22) * .8
    for k in range(5):                                  # the five coils come on, one after the other
        c = clock(.16)
        put(out['mag_in'], (np.sin(2 * np.pi * (740 * 1.19 ** k) * c) + .4 * np.sin(2 * np.pi * (1480 * 1.19 ** k) * c)) * np.exp(-c * 34) * .3, .1 + .13 * k)
    t = clock(.42)
    out['bolt'] = zap(t, 6200, 240, 26, 23) * np.exp(-t * 17) + crackle(len(t), 1300 * np.exp(-t * 12), 24) * 1.3 + drive(sweep(60 + 120 * np.exp(-t * 30)) * np.exp(-t * 18), 2) * .8
    t = clock(1.0)
    out['wake'] = band(drive(sweep(70 + 190 * np.clip(t / .5, 0, 1) ** 2), 2), 60, 2400) * env(t, (0, 0), (.4, .5), (.55, .32), (1, 0)) * .5 + crackle(len(t), 260 * env(t, (0, 0), (.35, 1), (1, .1)), 25)
    return {k: hall(faded(x / np.abs(x).max()), .5, .25, 30, 6000) * loud for (k, x), loud in zip(out.items(), (.4, .42, .5, .32))}


def string(seconds, f, seed, bright=.5, hold=.985):
    """A plucked string (Karplus and Strong), damped like one that hits its stop."""
    n = int(seconds * RATE)
    p = int(RATE / f)
    line = np.random.default_rng(seed).uniform(-1, 1, p)
    out = np.empty(n)
    for i in range(0, n, p):                            # one round of the string at a time
        out[i:i + p] = line[:n - i]
        line = hold * (bright * line + (1 - bright) * np.roll(line, 1))
    return out


def mode(t, f, decay, late=0.):
    s = np.clip(t - late, 0, None)
    return np.sin(2 * np.pi * f * s) * np.exp(-s * decay) * (t >= late)


def release(seed, full):
    """The bow lets go. The slap comes 12 ms after the click: so long the string is on its way."""
    rng = np.random.default_rng(seed)
    t = clock(1.5 if full else .8)
    n, v = len(t), lambda x: x * rng.uniform(.96, 1.04)
    at = lambda s: (t >= s) * np.exp(0 * t)
    x = np.zeros(n)
    click = band(noise(n, seed), 2500, 9000) * np.exp(-t * 700) + mode(t, v(3100), 260) * .3
    s = .012
    u = np.clip(t - s, 0, None)
    slap = band(noise(n, seed + 1), 900, 6500) * np.exp(-u * 190) * at(s) * 1.5 + band(noise(n, seed + 2), 250, 1400) * np.exp(-u * 85) * at(s) * 1.7
    limbs = mode(t, v(92), 24, s) * 1.5 + mode(t, v(171), 34, s) * .9 + mode(t, v(263), 42, s) * .55         # two limbs and the riser they are bolted to
    metal = mode(t, v(618), 60, s) * .3 + mode(t, v(1240), 85, s) * .18 + mode(t, v(2210), 120, s) * .1
    x += click * .35 + slap + drive(limbs, 1.3) * 1.1 + metal
    put(x, string(.3, v(196), seed + 3, .55, .93) * .5, s)
    put(x, string(.4, v(131), seed + 4, .5, .955) * .3, s + .003)               # the cables go on a little longer
    gone = np.clip(t - .02, 0, None)                                            # the arrow: air, higher close by, lower as it leaves
    air = band(noise(n, seed + 5), 1800, 7500) * np.exp(-gone * 16) + band(noise(n, seed + 6), 600, 2600) * np.exp(-gone * 9) * .8
    x += air * np.clip(gone / .025, 0, 1) * (.3 if full else .22)
    if full:                                            # and a spark that runs after it
        x += zap(gone, 5200, 260, 12, seed + 7) * np.exp(-gone * 11) * .28 * at(.02) + crackle(n, 700 * np.exp(-gone * 6) * at(.03), seed + 8) * .5 + rumble(gone, seed + 9, 3.2) * np.clip(gone / .1, 0, 1) * .32
    x = drive(x / np.abs(x).max(), 1.5)
    return faded(x) * (.9 if full else .7)


def bow():
    out = {f'shoot_{k}': release(100 + 20 * k, False) for k in range(3)}
    out |= {f'full_{k}': release(200 + 20 * k, True) for k in range(3)}
    t = clock(.95)                                      # drawn: cams creep round, cables tighten, then they rest in their valley
    share = np.clip(t / .85, 0, 1)
    slip = crackle(len(t), (45 + 130 * share) * (t < .85), 300, 500, 3800, 330) * 1.3
    strain = band(noise(len(t), 301), 240, 1500) * np.sin(np.pi * share) * .12 + sweep(88 + 46 * share) * np.sin(np.pi * share) * .012
    x = slip + strain
    c = clock(.1)
    put(x, (mode(c, 340, 70) + mode(c, 910, 120) * .6 + band(noise(len(c), 302), 1500, 6000) * np.exp(-c * 260)) * .4, .84)
    out['draw'] = faded(x / np.abs(x).max(), .06) * .42
    t = clock(.9)                                       # held at full draw: the current gathers
    x = crackle(len(t), 500 * env(t, (0, 0), (.12, 1), (.9, .1)), 310) + band(drive(sweep(180 + 420 * np.clip(t / .25, 0, 1)), 2), 150, 5000) * env(t, (0, 0), (.2, .4), (.9, 0)) + mode(t, 1865, 6, .1) * .25 + mode(t, 2794, 7, .16) * .18
    out['ready'] = faded(x / np.abs(x).max()) * .4
    t = clock(1.1)
    x = crackle(len(t), 1700 * np.exp(-t * 9), 320) * 1.3 + zap(t, 4200, 120, 18, 321) * np.exp(-t * 13) + drive(sweep(46 + 120 * np.exp(-t * 26)) * np.exp(-t * 11), 2) + rumble(t, 322, 3) * .5
    out['hit'] = faded(x / np.abs(x).max()) * .6
    return out


def main():
    jar = zipfile.ZipFile(sys.argv[1])
    gap = np.zeros((int(.6 * RATE), 2))
    reel = [gap]
    for name, (source, *_) in BODY.items():
        for kind in ('shoot', 'silence'):
            x = shot(name, read(jar.read(f"{DAFFA}{source if kind == 'shoot' else 'supressor/daffas_rifle'}.ogg")), kind == 'silence')
            write(GUNS / name / f'{kind}.ogg', x)
            one = x.mean(1, keepdims=True)
            one *= np.sqrt((x[:RATE // 4] ** 2).mean() / (one[:RATE // 4] ** 2).mean())
            write(GUNS / name / f'{kind}_3p.ogg', np.tanh(one) * .95)
            if kind == 'shoot':
                times = [.1 * k for k in range(7)] if name == 'thunder_assault' else [0, 1.4]
                line = np.zeros((int((times[-1]) * RATE) + len(x), 2))
                for s in times:
                    put(line, x, s)
                reel += [line, gap]
    for name, x in handling().items():
        write(GUNS / 'thunder' / f'{name}.ogg', x)
        reel += [x, gap]
    made = bow()
    for name, x in made.items():
        write(HOME / 'sounds/thunder_bow' / f'{name}.ogg', x[:, None])
    for name in ('draw', 'ready', 'full_0', 'full_1', 'full_2', 'hit', 'shoot_0', 'shoot_1'):
        reel += [np.repeat(made[name][:, None], 2, 1), gap]
    path = HOME / 'sounds.json'
    listed = {k: v for k, v in json.loads(path.read_text()).items() if not k.startswith('thunder_bow.')}
    for name in ('shoot', 'full', 'draw', 'ready', 'hit'):
        listed[f'thunder_bow.{name}'] = {'sounds': [f'egsf:thunder_bow/{f}' for f in made if f == name or f.startswith(name + '_')]}
    path.write_text(json.dumps(listed, indent=2) + '\n')
    if len(sys.argv) > 2:
        raw = (np.clip(np.concatenate(reel) * .85, -1, 1) * 32767).astype('<i2').tobytes()
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(RATE), '-ac', '2', '-i', '-', sys.argv[2]], input=raw, check=True)
        at = 0
        names = ['', '霆鳴 連發', '', '天罰 兩發', '', '退彈匣', '', '插彈匣', '', '上膛', '', '拿出', '', '雷弦 拉弓', '', '拉滿', '', '滿弓 1', '', '滿弓 2', '', '滿弓 3', '', '命中', '', '半拉 1', '', '半拉 2', '']
        for n, x in zip(names, reel):
            if n:
                print(f'{at / RATE:5.1f}s {n}  rms {np.sqrt((x ** 2).mean()):.3f} peak {np.abs(x).max():.2f}')
            at += len(x)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main()
