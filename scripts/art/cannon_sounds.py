"""The sounds of 墜星, made from nothing but sums. Used by build_falling_star.py.
Needs numpy, and ffmpeg to write OGG.

What makes it large: very low notes with overtones added, so that small speakers
still suggest them; near silence before the shot; and a hall that rings for
seconds. TIMES says at which tick of charge_motion.py each one starts.

- open:    the magic circle: a chord swells out of nothing.
- emerge:  the hull comes through: a long groan of steel over a falling bass.
- unfold:  the barrel comes out in five tubes, each with a lock, the last the heaviest.
- stow:    put away: the tubes run back in, faster and faster, and the circle shuts.
- wings:   six motors, each ending in a lock that slams home.
- spin:    the wheel runs up like a turbine.
- hum:     charged. ROUND ticks long and overlapping itself, so it can repeat.
- inhale:  everything is sucked in, then nothing.
- fire:    crack, blast, the beam's roar for as long as it is seen, the echo.
- cool:    steam, and metal settling.

Stereo: Minecraft plays stereo as loud everywhere, so distance is up to the
command that plays it. The random numbers have fixed seeds.
"""
import subprocess

import numpy as np

RATE = 44100
TIMES = {'open': 0, 'emerge': 18, 'wings': 42, 'spin': 60, 'hum': 144, 'inhale': 144, 'fire': 156, 'cool': 207}
BURN = 3                           # seconds until the held beam's sound comes round
UNFOLD = 'unfold', 'stow'              # only the gun does this: eg_falling_star.js says when
HELD = ('strike', 'burn', 'fade')  # for a beam that lasts as long as it is held: its start, its middle, its end
SHOT_ONLY = ('inhale', 'fire', 'cool')
LOUD = {'open': .3, 'emerge': .44, 'unfold': .6, 'stow': .5, 'wings': .5, 'spin': .4, 'hum': .22, 'inhale': .42, 'fire': .97, 'cool': .5, 'strike': .95, 'burn': .6, 'fade': .55}     # peak: the shot is far above the rest
DENSE = {'emerge': 1.6, 'unfold': 1.8, 'stow': 1.8, 'wings': 1.8, 'spin': 1.5, 'fire': 4.5, 'strike': 4, 'burn': 1.8, 'fade': 3}      # how much the quiet parts are pulled up


def clock(seconds):
    return np.arange(int(seconds * RATE)) / RATE


def noise(n, seed):
    return np.random.default_rng(seed).standard_normal(n)


def band(x, low, high):
    """Only what lies between two frequencies, with soft edges."""
    f = np.fft.rfftfreq(len(x), 1 / RATE)
    keep = 1 / (1 + (low / np.maximum(f, 1e-3)) ** 4) / (1 + (f / high) ** 4)
    return np.fft.irfft(np.fft.rfft(x) * keep, len(x))


def sweep(f):
    """A tone whose frequency is given for every sample."""
    return np.sin(2 * np.pi * np.cumsum(f) / RATE)


def env(t, *points):
    """Straight lines through (second, level)."""
    return np.interp(t, *zip(*points))


def drive(x, k):
    return np.tanh(x * k) / np.tanh(k)


def hall(x, seconds, wet, seed, dark=2600, late=.02):
    """x in a large hall, as left and right; the tail is added to the length."""
    t = clock(seconds)
    n = len(x) + len(t)
    out = []
    for side in (0, 1):
        ring = band(noise(len(t), seed + side), 45, dark) * np.exp(-t * 6.2 / seconds) * np.clip(t / late, 0, 1)
        ring /= np.sqrt((ring ** 2).sum())
        out.append(np.pad(x, (0, len(t))) + wet * np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ring, n), n))
    return np.stack(out, 1)


def clank(size, seed, seconds=1.1):
    """A slab of metal that is struck: tones that do not fit together. size 1 is about a door."""
    t, rng = clock(seconds), np.random.default_rng(seed)
    out = np.zeros(len(t))
    for k, ratio in enumerate((1, 1.52, 2.31, 2.89, 3.77, 5.12, 6.63)):
        f = 150 / size * ratio * rng.uniform(.98, 1.02)
        out += np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t * (3.2 + 1.7 * k)) / (1 + .45 * k)
    thud = sweep(38 + 75 * np.exp(-t * 26)) * np.exp(-t * 7)
    hit = band(noise(len(t), seed), 350, 6500) * np.exp(-t * 60)
    return out * .5 + thud * 1.5 + hit * 1.1


def put(into, x, at):
    i = int(at * RATE)
    n = min(len(x), len(into) - i)
    into[i:i + n] += x[:n]


def chord(t, seed, notes=(36.7, 55, 73.4, 110, 146.8, 220)):
    """A slow choir of slightly mistuned tones."""
    rng = np.random.default_rng(seed)
    out = np.zeros(len(t))
    for k, f in enumerate(notes):
        for off in (-.35, 0, .4):
            out += np.sin(2 * np.pi * (f + off * (1 + k * .4)) * t + rng.uniform(0, 6)) / (1 + .55 * k)
    return out / 6


def make_open():
    t = clock(2.6)
    swell = chord(t, 1) * env(t, (0, 0), (.9, 1), (1.5, .8), (2.6, 0))
    air = band(noise(len(t), 2), 900, 5000) * env(t, (0, 0), (.75, .22), (.95, .05), (2.6, 0))
    bells = sum(np.sin(2 * np.pi * f * t) * np.exp(-np.clip(t - s, 0, None) * 2.6) * (t > s) * .1 for f, s in ((587.3, .35), (880, .5), (1174.7, .68), (1760, .86)))
    return hall(drive(swell, 1.6) + air + bells, 2.2, .9, 10, 5200)


def make_emerge():
    t = clock(2.4)
    f = 31 + 46 * np.exp(-t * 1.5)
    bass = drive(sweep(f) + .5 * sweep(2 * f) + .25 * sweep(3.01 * f), 2.2) * env(t, (0, 0), (.12, 1), (1.4, .7), (2.4, 0))
    wobble = 1 + .035 * np.interp(t, np.linspace(0, 2.4, 40), noise(40, 21))
    groan = sum(sweep(b * wobble * (1 + .12 * t)) / (1 + .5 * k) for k, b in enumerate((86, 131, 203, 322))) * .42
    grit = band(noise(len(t), 22), 200, 1800) * (.5 + .5 * np.abs(sweep(np.full(len(t), 11.)))) * .3
    x = bass + (groan + grit) * env(t, (0, 0), (.3, 1), (1.7, .7), (2.4, 0))
    put(x, clank(2.6, 23), 1.2)                                              # it stops
    return hall(x, 2.6, .7, 24, 3000)


def make_unfold():
    x = np.zeros(int(3 * RATE))
    for i in range(5):                                                       # as in eg_falling_star.js: 7 ticks each
        t = clock(.5)
        f = 58 + 9 * i + 60 * np.clip(t / .35, 0, 1)
        slide = band(drive(sum(sweep(f * k) / k for k in range(1, 9)), 1.6), 60, 1700) * env(t, (0, 0), (.04, 1), (.3, .8), (.36, 0), (.5, 0)) * .4
        slide += band(noise(len(t), 25 + i), 500, 3800) * env(t, (0, 0), (.1, .22), (.33, 0), (.5, 0))
        put(x, slide, .35 * i)
        put(x, clank(1.5 + .25 * i, 60 + i) * (.7 + .15 * i), .35 * i + .3)
    return hall(x, 2.6, .55, 28, 3600)


def make_stow():
    x = np.zeros(int(2 * RATE))
    t = clock(1.2)
    f = 150 - 90 * np.clip(t / 1.05, 0, 1)
    put(x, band(drive(sum(sweep(f * k) / k for k in range(1, 9)), 1.6), 60, 1700) * env(t, (0, 0), (.05, .7), (.95, 1), (1.05, 0), (1.2, 0)) * .4, 0)
    for i in range(5):                                                       # as in eg_falling_star.js: 7 ticks each, 3.4 times as fast
        put(x, clank(1.9 - .15 * i, 70 + i, .6) * .6, .52 + .103 * i)
    put(x, clank(2.8, 76) * 1.2, 1.08)                                       # shut
    u = np.clip((t - .75) / .45, 0, 1)
    put(x, band(noise(len(t), 77), 700, 6000) * u ** 2 * (u < 1) * .35, .35)     # and the light is drawn in
    return hall(x, 2.2, .55, 78, 3400)


def make_wings():
    x = np.zeros(int(2.6 * RATE))
    for i in range(6):                                                       # as in charge_motion.py: 3 ticks apart, 18 long
        t = clock(.8)
        f = 62 + 34 * np.clip(t / .5, 0, 1) + 5 * i
        saw = sum(sweep(f * k) / k for k in range(1, 9))
        motor = band(drive(saw, 1.4), 60, 1500) * env(t, (0, 0), (.06, 1), (.55, .9), (.66, 0), (.8, 0)) * .3
        put(x, motor, .15 * i)
        put(x, clank(1.5 + .16 * i, 30 + i), .15 * i + .62)
    return hall(x, 2, .45, 40, 3000)


def make_spin():
    t = clock(4.6)
    u = np.clip((t - 0) / 4, 0, 1)
    f = 24 + 86 * u ** 2.2
    blades = drive(sweep(f) + .6 * sweep(f * 2.01) + .35 * sweep(f * 3) + .2 * sweep(f * 7.02), 1.8)
    beat = .72 + .28 * sweep(2 + 9 * u ** 2)                                 # blades passing by
    wind = band(noise(len(t), 50), 150, 2400) * u ** 1.5 * .5
    rise = (sweep(110 * 2 ** (2 * u)) + sweep(110.9 * 2 ** (2 * u))) * u ** 3 * .16
    x = (blades * (.25 + .75 * u) + wind) * beat + rise
    return hall(x * env(t, (0, 0), (.4, .6), (4, 1), (4.2, .75), (4.6, 0)), 1.4, .4, 51, 3200)


def make_hum(seconds=6, over=.5):
    """The end fades while the next one begins; every wave fits into seconds."""
    t = clock(seconds + over)
    whole = lambda f: round(f * seconds) / seconds
    tone = sum(np.sin(2 * np.pi * whole(f) * t + k) / (1 + .5 * k) for k, f in enumerate((36.7, 55.2, 73.4, 110.2, 146.6, 220.3)))
    beat = .78 + .22 * np.sin(2 * np.pi * whole(4) * t)
    pulse = (np.sin(2 * np.pi * whole(2 / 3) * t - np.pi / 2) * .5 + .5) ** 3
    crackle = band(noise(int(seconds * RATE), 60), 1800, 6500)
    crackle = np.concatenate([crackle, crackle[:len(t) - len(crackle)]])
    x = drive(tone * .5, 1.5) * beat + crackle * (.03 + .06 * pulse)
    x = x * np.sqrt(np.clip(np.minimum(t / over, (t[-1] - t) / over), 0, 1))
    late = int(.011 * RATE)
    return np.stack([x, np.roll(x, late) * (t > .011)], 1)


def make_inhale():
    t = clock(.6)
    u = t / .6
    x = band(noise(len(t), 70), 200, 6000) * u ** 3 + drive(sweep(60 * 2 ** (3 * u)), 2) * u ** 2 * .6
    return np.stack([x, x[::1]], 1) * env(t, (0, 0), (.5, 1), (.53, 0), (.6, 0))[:, None]


def make_fire():
    t = clock(6)
    crack = band(noise(len(t), 80), 500, 9000) * np.exp(-t * 38) * 1.5
    blast = drive(sweep(27 + 150 * np.exp(-t * 13)) * np.exp(-t * 1.5) * 1.6, 3) * 1.5
    punch = drive(band(noise(len(t), 81), 40, 420) * np.exp(-t * 5.5), 2.5) * 1.1
    on = env(t, (0, 0), (.04, 1), (1.7, .9), (2.4, 0), (6, 0))               # the beam is there for 48 ticks
    tear = band(noise(len(t), 82), 160, 3200) * (.7 + .3 * sweep(27 + 6 * np.sin(5 * t)))
    core = drive(sum(sweep(f * (1 - .1 * t / 2.4) + 1.5 * np.sin(2 * np.pi * 9 * t)) / (1 + .4 * k) for k, f in enumerate((49, 73.6, 98.4, 147.5, 294, 441))), 2.4)
    hiss = band(noise(len(t), 83), 2500, 9000) * .3
    x = crack + blast + punch + (tear * 1.5 + core * .7 + hiss) * on
    for at, level in ((.42, .5), (.93, .33), (1.7, .24), (2.75, .19), (4.1, .13)):      # it comes back from the hills
        put(x, band(blast + punch, 25, 380)[:int(1.6 * RATE)] * level, at)
    return hall(drive(x * .55, 1.5), 8.5, 1.35, 84, 2600, .05)


def make_cool():
    t = clock(2.8)
    steam = band(noise(len(t), 90), 1400, 8000) * env(t, (0, 0), (.05, 1), (.7, .5), (2.8, 0)) ** 1.5 * .5
    x = steam + band(noise(len(t), 91), 60, 260) * env(t, (0, 0), (.2, .5), (2.8, 0))
    for at, size, level in ((.35, 2.2, .6), (1.15, 1.3, .3), (1.62, 1.7, .36), (2.1, 1, .16)):
        put(x, clank(size, int(100 * at)) * level, at)
    return hall(x, 2.4, .6, 92, 3000)


def beam(seconds, over):
    """The roar of the beam alone. The end fades while the next one begins."""
    t = clock(seconds + over)
    whole = lambda f: round(f * seconds) / seconds
    tear = band(noise(int(seconds * RATE), 100), 160, 3200)
    hiss = band(noise(int(seconds * RATE), 101), 2500, 9000) * .3
    rough = tear * 1.5 + hiss
    rough = np.concatenate([rough, rough[:len(t) - len(rough)]]) * (.7 + .3 * np.sin(2 * np.pi * whole(27) * t))
    core = drive(sum(np.sin(2 * np.pi * whole(f) * t + k) / (1 + .4 * k) for k, f in enumerate((49, 73.6, 98.4, 147.5, 294, 441))), 2.4)
    x = drive((rough + core * .7) * .55, 1.5) * np.sqrt(np.clip(np.minimum(t / over, (t[-1] - t) / over), 0, 1))
    late = int(.009 * RATE)
    return np.stack([x, np.roll(x, late) * (t > .009)], 1)


def make_strike():
    t = clock(1.6)
    crack = band(noise(len(t), 80), 500, 9000) * np.exp(-t * 38) * 1.5
    blast = drive(sweep(27 + 150 * np.exp(-t * 13)) * np.exp(-t * 1.5) * 1.6, 3) * 1.5
    punch = drive(band(noise(len(t), 81), 40, 420) * np.exp(-t * 5.5), 2.5) * 1.1
    return hall(drive((crack + blast + punch) * .55, 1.5) * env(t, (0, 1), (1.3, 1), (1.6, 0)), 3, .7, 84, 2600, .05)


def make_burn():
    return beam(BURN, .4)


def make_fade():
    x = beam(.5, .1).mean(1)
    return hall(x * np.linspace(1, 0, len(x)), 8, 2.2, 110, 2600, .03)


def sounds():
    out = {}
    for name in (*TIMES, *UNFOLD, *HELD):
        x = globals()[f'make_{name}']()
        x = x / np.abs(x).max()
        x = LOUD[name] * (drive(x, DENSE[name]) if name in DENSE else x)
        n = int(.012 * RATE)
        x[-n:] *= np.linspace(1, 0, n)[:, None]
        out[name] = x
    return out


def ogg(x):
    """Bytes of an OGG Vorbis file, the only kind the game reads."""
    raw = (np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()
    done = subprocess.run(['ffmpeg', '-v', 'error', '-f', 's16le', '-ar', str(RATE), '-ac', '2', '-i', '-', '-map_metadata', '-1', '-fflags', '+bitexact',
                           '-flags:a', '+bitexact', '-c:a', 'vorbis', '-strict', '-2', '-q:a', '8', '-f', 'ogg', '-'], input=raw, capture_output=True, check=True)
    return done.stdout


def track(seconds, shot=True):
    """All of it as it is heard in the game, to listen to without the game."""
    out = np.zeros((int(seconds * RATE), 2))
    made = sounds()
    for name, x in made.items():
        if name in (*UNFOLD, *HELD):
            continue
        starts = [TIMES[name] / 20] + ([TIMES[name] / 20 + 6 * k for k in (1, 2)] if name == 'hum' else [])
        for k, at in enumerate(starts):
            if at < seconds and (shot or name not in SHOT_ONLY):
                y = x
                if name == 'hum' and shot and k == 0:
                    y = x[:int((TIMES['fire'] - 3 - TIMES['hum']) / 20 * RATE)]       # cut off just before the shot
                put(out, y, at)
    return out
