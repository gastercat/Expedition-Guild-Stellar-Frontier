"""The shots of the guild's issue guns.

    python3 scripts/art/gun_sounds.py <daffas_arsenal jar> <helldivers gun pack zip> [reel.wav]

A shot made from nothing but sums sounds like a toy, so each one keeps a real
recording as its body and gets a voice of its own on top, by what drives the gun:

    啟程 setting_out  powder in a brass-bound barrel: heavier, the metal rings after
    疾風 gale         steam: a short puff and a whistle, gone before the next round
    震鳴 resound      a stone that rings: a deep blow, a glassy chord, a hall
    守望 vigil        a blue spark: a snap that falls, a clear overtone
    天衡 equipoise    a ray through crystal: a long falling tear and a shimmering tail

Bodies: Daffa's Arsenal (CC BY-NC 4.0) and the Helldivers pack (CC BY-NC-SA 4.0),
which may be changed and shared on those terms, see credits.txt. Never use the
sounds of TaCZ's own pack: they may not be changed.

shoot, silence: stereo, for whoever fires. shoot_3p, silence_3p: mono, because
the game only makes mono sounds quieter with distance.
Needs numpy, ffmpeg to read and libsndfile to write (ffmpeg writes no mono Vorbis).
"""
import ctypes
import ctypes.util
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np

from cannon_sounds import RATE, band, clock, drive, env, hall, noise, put, sweep

OUT = Path(__file__).resolve().parents[2] / 'tacz/egsf_armory/assets/egsf/tacz_sounds'
DAFFA, ZETA = 'addon/daffas/assets/daffas_arsenal/tacz_sounds/', 'assets/zeta/tacz_sounds/'
BODY = {'setting_out': ('hk45/daffas_hk45_shoot', 'supressor/daffas_smg'), 'gale': ('mp5k/daffas_mp5k_shot', 'supressor/daffas_smg'), 'resound': ('sg8/shoot', 'supressor/daffas_rifle'),
        'vigil': ('hk416/daffas_hk4162', 'supressor/daffas_rifle'), 'equipoise': ('hk416/daffas_hk417s', 'supressor/daffas_rifle')}
PITCH = {'setting_out': .9, 'gale': 1.06, 'resound': .88, 'vigil': 1.03, 'equipoise': .9}
LONG = {'setting_out': 1.7, 'gale': .8, 'resound': 2.6, 'vigil': 1.3, 'equipoise': 2.8}      # seconds
LEVEL = {'setting_out': .28, 'gale': .29, 'resound': .42, 'vigil': .34, 'equipoise': .4}     # root mean square of the first quarter second, between Daffa's guns and TaCZ's own
CRACK = {'resound': 1.3, 'equipoise': .9}                                                    # how much of the recording's upper half is added: heard on small speakers too


def read(data):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', '-', '-f', 'f32le', '-ac', '2', '-ar', str(RATE), '-'], input=data, capture_output=True, check=True).stdout
    x = np.frombuffer(raw, '<f4').reshape(-1, 2).astype(float)
    start = np.argmax(np.abs(x).max(1) > .04)               # the shot comes with the click, not after it
    return x[max(0, start - 60):]


def pitched(x, k, n):
    """Played k times as fast, n samples of it."""
    at = np.arange(n) * k
    return np.stack([np.interp(at, np.arange(len(x)), c, right=0) for c in x.T], 1)


def ping(t, tones, decay, seed):
    rng = np.random.default_rng(seed)
    return sum(np.sin(2 * np.pi * f * rng.uniform(.995, 1.005) * t + rng.uniform(0, 6)) * np.exp(-t * decay * (1 + .35 * k)) / (1 + .6 * k) for k, f in enumerate(tones))


def wide(x, late=.007):
    """Mono to a little width."""
    n = int(late * RATE)
    return np.stack([x, np.concatenate([np.zeros(n), x[:-n]])], 1)


def voice(name, t, soft):
    """What a gun adds to its recording, for t seconds. soft: with a silencer on."""
    n = len(t)
    thump = lambda f, down, decay: drive(sweep(f + down * np.exp(-t * 32)) * np.exp(-t * decay), 1.8)
    if name == 'setting_out':
        ring = ping(t, (1174, 1761, 2637, 3951), 7, 1) * env(t, (0, 0), (.012, 1), (9, 1))
        return wide(thump(52, 90, 12) * (.2 if soft else .55) + ring * (.05 if soft else .085))
    if name == 'gale':
        puff = band(noise(n, 2), 1800, 8000) * env(t, (0, 0), (.02, 1), (.06, .5), (.17, 0), (9, 0))
        whistle = sweep(2350 + 700 * np.exp(-t * 22)) * env(t, (0, 0), (.02, 1), (.13, 0), (9, 0))
        return wide(puff * (.2 if soft else .24) + whistle * .035 + thump(70, 80, 26) * (.1 if soft else .3))
    if name == 'resound':
        blow = thump(36, 120, 5.5)
        glass = ping(t, (523.3, 784, 1046.5, 1568, 2093, 3136), 3.2, 3) * env(t, (0, 0), (.03, 1), (9, 1))
        return hall(blow * (.2 if soft else .4) + glass * (.1 if soft else .2) + band(noise(n, 4), 60, 900) * np.exp(-t * 9) * .5, 1.8, .55, 5, 4200)[:n]
    if name == 'vigil':
        snap = drive(sweep(420 + 3600 * np.exp(-t * 34)), 1.6) * np.exp(-t * 24)
        clear = ping(t, (1318.5, 1976, 2637, 5274), 8, 6) * env(t, (0, 0), (.02, 1), (9, 1))
        return wide(snap * (.16 if soft else .3) + clear * (.04 if soft else .06) + thump(58, 90, 15) * (.12 if soft else .4))
    tear = drive(sweep(150 + 4600 * np.exp(-t * 15)) + .5 * sweep(151 + 3050 * np.exp(-t * 12)), 1.7) * np.exp(-t * 9)
    shimmer = ping(t, (880, 1318.5, 1760, 2217.5, 3520, 4435), 2.1, 7) * (1 + .4 * np.sin(2 * np.pi * 6.5 * t)) * env(t, (0, 0), (.06, 1), (9, 1))
    return hall(tear * (.16 if soft else .4) + shimmer * (.035 if soft else .07) + thump(38, 110, 6) * (.15 if soft else .36), 2.4, .5, 8, 5200)[:n]


def shot(name, body, soft):
    n = int((LONG[name] * (.7 if soft else 1)) * RATE)
    t = np.arange(n) / RATE
    x = pitched(body, PITCH[name], n)
    if name in CRACK and not soft:
        x = np.stack([band(c, 60, 16000) + CRACK[name] * band(c, 700, 14000) for c in x.T], 1)
    x = x / np.sqrt((x[:RATE // 4] ** 2).mean()) * .2 + voice(name, t, soft)
    first = lambda y: np.sqrt((y[:RATE // 4] ** 2).mean())
    want = LEVEL[name] * (.75 if soft else 1)
    k = want / first(x)
    for _ in range(12):                                     # louder and still under the ceiling
        k *= want / first(np.tanh(x * k))
    x = np.tanh(x * k) * .98
    fade = int(.25 * n)
    x[-fade:] *= (np.linspace(1, 0, fade) ** 2)[:, None]
    return x


def checksum(page):
    """Of an OGG page: CRC-32, not mirrored, starting at 0."""
    c = 0
    for b in page:
        c = (c << 8 & 0xffffffff) ^ CRC[c >> 24 ^ b]
    return c


CRC = [0] * 256
for n in range(256):
    c = n << 24
    for _ in range(8):
        c = (c << 1 ^ (0x04c11db7 if c & 0x80000000 else 0)) & 0xffffffff
    CRC[n] = c


class Info(ctypes.Structure):
    _fields_ = [('frames', ctypes.c_int64), ('samplerate', ctypes.c_int), ('channels', ctypes.c_int), ('format', ctypes.c_int), ('sections', ctypes.c_int), ('seekable', ctypes.c_int)]


def write(path, x):
    """x: one or two columns."""
    lib = ctypes.CDLL(ctypes.util.find_library('sndfile') or '/opt/homebrew/lib/libsndfile.dylib')
    lib.sf_open.restype, lib.sf_open.argtypes = ctypes.c_void_p, [ctypes.c_char_p, ctypes.c_int, ctypes.POINTER(Info)]
    lib.sf_writef_float.argtypes, lib.sf_writef_float.restype = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int64], ctypes.c_int64
    lib.sf_close.argtypes = [ctypes.c_void_p]
    path.parent.mkdir(parents=True, exist_ok=True)
    f = lib.sf_open(str(path).encode(), 0x20, ctypes.byref(Info(0, RATE, x.shape[1], 0x200000 | 0x60, 0, 0)))      # OGG, Vorbis
    assert f, f'cannot write {path.name}'
    for i in range(0, len(x), 2048):                        # the encoder chokes on big pieces
        part = np.ascontiguousarray(x[i:i + 2048], '<f4')
        assert lib.sf_writef_float(f, part.ctypes.data, len(part)) == len(part)
    lib.sf_close(f)
    pages = path.read_bytes()                               # every OGG stream gets a number at random: a fixed one, so that the same input gives the same file
    out, i = b'', 0
    while i < len(pages):
        n = 27 + pages[i + 26]
        n += sum(pages[i + 27:i + n])
        page = pages[i:i + 14] + b'EGSF' + pages[i + 18:i + 22] + bytes(4) + pages[i + 26:i + n]
        out += page[:22] + checksum(page).to_bytes(4, 'little') + page[26:]
        i += n
    path.write_bytes(out)


def main():
    packs = [zipfile.ZipFile(p) for p in sys.argv[1:3]]
    reel = [np.zeros((RATE // 2, 2))]
    for name, (loud, quiet) in BODY.items():
        for kind, source in (('shoot', loud), ('silence', quiet)):
            at, root = (packs[1], ZETA) if source == 'sg8/shoot' else (packs[0], DAFFA)
            x = shot(name, read(at.read(f'{root}{source}.ogg')), kind == 'silence')
            write(OUT / name / f'{kind}.ogg', x)
            one = x.mean(1, keepdims=True)
            one *= np.sqrt((x[:RATE // 4] ** 2).mean() / (one[:RATE // 4] ** 2).mean())
            write(OUT / name / f'{kind}_3p.ogg', np.tanh(one) * .95)
            if kind == 'shoot':
                gap = {'gale': 60 / 800, 'vigil': .13}.get(name, .75)
                line = np.zeros((int((gap * 4 + LONG[name]) * RATE), 2))
                for i in range(5 if name in ('gale', 'vigil') else 2):
                    put(line, x, i * gap)
                reel += [line, np.zeros((RATE // 2, 2))]
    if len(sys.argv) > 3:
        all_ = np.concatenate(reel)
        raw = (np.clip(all_ * .8, -1, 1) * 32767).astype('<i2').tobytes()
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(RATE), '-ac', '2', '-i', '-', sys.argv[3]], input=raw, check=True)


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main()
