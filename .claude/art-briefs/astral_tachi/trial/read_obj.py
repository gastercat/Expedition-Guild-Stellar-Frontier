"""Reads a tachi OBJ; a face belongs to 'glow' if tachi_glow.png is lit in its middle."""
import numpy as np
from PIL import Image
def read(folder, f, tier=0):
    own = folder / f'tachi_glow_{tier}.png'
    g = np.array(Image.open(own if own.exists() else folder / 'tachi_glow.png').convert('RGBA')).astype(float); lit = g[..., 3] / 255 * (g[..., :3].max(2) > 40)
    V, T, N, F = [], [], [], []
    for l in (folder / f'{f}.obj').read_text().splitlines():
        w = l.split()
        if not w or w[0] == '#': continue
        if w[0] == 'o': part = w[1]
        elif w[0] == 'v': V.append(np.array(w[1:4], float))
        elif w[0] == 'vt': T.append(np.array(w[1:3], float))
        elif w[0] == 'vn': N.append(np.array(w[1:4], float))
        elif w[0] == 'f':
            i = [list(map(int, k.split('/'))) for k in w[1:]]
            uv = np.array([T[k[1] - 1] for k in i]); u, v = uv.mean(0); h, wd = lit.shape
            glow = lit[min(h - 1, int((1 - v) * h)), min(wd - 1, int(u * wd))] > .5
            F.append((part, np.array([V[k[0] - 1] for k in i]), np.array([N[k[2] - 1] for k in i]), uv, glow))
    return F
