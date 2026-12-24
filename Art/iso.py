"""Tiny isometric sprite renderer.

Every sandwich layer is described as a handful of *pieces* - heightfields with a
bottom - on a 40 x 40 slice of bread. Each screen pixel is ray-marched once, then
shaded from a short colour ramp, so the output is true 1:1 pixel art: no
anti-aliasing, no resampling, a small fixed palette, and correct overlaps.

Screen mapping (classic 2:1 iso):  sx = CX + (x - y)    sy = BY + (x + y) / 2 - z
"""
from dataclasses import dataclass, field
from typing import Callable
import numpy as np
from PIL import Image

W, H = 112, 96          # canvas for every full-size layer
CX, BY = 56, 42         # screen position of the slice's back corner at z = 0
S = 40                  # slice size in world units
INK = (42, 18, 22)      # outline


def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ramp(*hexes):
    """Colours from darkest to lightest."""
    return [rgb(h) for h in hexes]


@dataclass
class Piece:
    top: Callable            # (x, y) -> height of the upper surface, -99 where absent
    bot: Callable            # (x, y) -> height of the lower surface
    ramp: list               # default colour ramp
    paint: Callable = None   # (x, y, z, is_top, tone) -> (tone, ramp_index) overrides
    ramps: list = field(default_factory=list)  # extra ramps selectable from paint
    line: tuple = None       # colour of the line drawn where it meets another piece


def noise(ix, iy, seed=0):
    n = np.sin(ix * 127.1 + iy * 311.7 + seed * 74.7) * 43758.5453
    return n - np.floor(n)


def smooth_noise(x, y, scale, seed=0):
    gx, gy = x / scale, y / scale
    ix, iy = np.floor(gx), np.floor(gy)
    fx, fy = gx - ix, gy - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = noise(ix, iy, seed) * (1 - fx) + noise(ix + 1, iy, seed) * fx
    b = noise(ix, iy + 1, seed) * (1 - fx) + noise(ix + 1, iy + 1, seed) * fx
    return a * (1 - fy) + b * fy


def render(pieces, zmax=26, zmin=-14, step=0.25, outline=INK, w=W, h=H, cx=CX, by=BY, scale=1.0):
    """scale > 1 shrinks the subject (world units per pixel)."""
    py, px = np.mgrid[0:h, 0:w]
    X = (px + 0.5 - cx) * scale
    Y = (py + 0.5 - by) * scale
    hit = np.zeros((h, w), bool)
    pid = np.full((h, w), -1)
    hx, hy, hz = (np.zeros((h, w)) for _ in range(3))
    for z in np.arange(zmax, zmin, -step):
        s = 2 * (Y + z)
        x, y = (s + X) / 2, (s - X) / 2
        for i, p in enumerate(pieces):
            t = p.top(x, y)
            inside = (z <= t) & (z >= p.bot(x, y)) & (t > -90) & ~hit
            hit |= inside
            pid[inside] = i
            hx[inside], hy[inside], hz[inside] = x[inside], y[inside], z
    out = np.zeros((h, w, 4), np.uint8)
    for i, p in enumerate(pieces):
        m = pid == i
        if not m.any():
            continue
        x, y, z = hx[m], hy[m], hz[m]
        t = p.top(x, y)
        is_top = z >= t - 0.8
        e = 0.6
        def safe(v):
            return np.where(v < -90, t - 2, v)
        dx = (safe(p.top(x + e, y)) - safe(p.top(x - e, y))) / (2 * e)
        dy = (safe(p.top(x, y + e)) - safe(p.top(x, y - e))) / (2 * e)
        n = np.stack([-dx, -dy, np.ones_like(dx)])
        n /= np.linalg.norm(n, axis=0)
        L = np.array([-0.45, 0.10, 0.88])
        light = np.clip((n * L[:, None]).sum(0), 0, 1)
        # side faces: the one facing lower-left (+y) is lit, lower-right (+x) is in shade
        ex = p.top(x + 1.2, y) < z
        ey = p.top(x, y + 1.2) < z
        side = np.where(ey & ~ex, 0.52, np.where(ex & ~ey, 0.30, 0.40))
        tone = np.where(is_top, 0.35 + 0.55 * light, side)
        which = np.zeros(len(x), int)
        if p.paint:
            tone, which = p.paint(x, y, z, is_top, tone)
        ramps = [p.ramp] + p.ramps
        col = np.zeros((len(x), 3), np.uint8)
        for r, rr in enumerate(ramps):
            k = which == r
            idx = np.clip(np.floor(tone[k] * len(rr)).astype(int), 0, len(rr) - 1)
            col[k] = np.array(rr, np.uint8)[idx]
        out[m, :3] = col
        out[m, 3] = 255
    # inner lines: the farther pixel darkens where a different piece starts in front of it
    depth = np.where(hit, hx + hy + hz, -999)
    lines = np.zeros((h, w), bool)
    for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)):
        other = shift(pid, sh, ax, -1)
        od = shift(depth, sh, ax, -999)
        lines |= hit & (other >= 0) & (other != pid) & (od > depth + 0.01)
    for i, p in enumerate(pieces):
        k = lines & (pid == i)
        out[k, :3] = p.line or p.ramp[0]
    # outer outline, one pixel outside the silhouette
    if outline is not None:
        edge = np.zeros_like(hit)
        for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)):
            edge |= shift(hit, sh, ax, False)
        edge &= ~hit
        out[edge] = (*outline, 255)
    return Image.fromarray(out, 'RGBA')


def shift(a, n, axis, fill):
    b = np.roll(a, n, axis)
    sl = [slice(None)] * a.ndim
    sl[axis] = slice(0, n) if n > 0 else slice(n, None)
    b[tuple(sl)] = fill
    return b


# ---- shape helpers -------------------------------------------------------------

def absent(cond, z):
    return np.where(cond, z, -99.0)


def slab(x0, y0, x1, y1, r, z0, z1, dome=0.0):
    """Rounded square slab. Returns (top, bot)."""
    cx, cy, hw, hh = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2

    def sd(x, y):
        qx, qy = np.abs(x - cx) - hw + r, np.abs(y - cy) - hh + r
        return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r

    def top(x, y):
        d = sd(x, y)
        lift = dome * (1 - np.clip(1 + d / 6, 0, 1) ** 2) if dome else 0
        return absent(d <= 0, z1 + lift)
    return top, (lambda x, y: np.full_like(x, z0)), sd


def disc(cx, cy, r, z0, z1, tx=0.0, ty=0.0):
    def top(x, y):
        return absent(np.hypot(x - cx, y - cy) <= r, z1 + (x - cx) * tx + (y - cy) * ty)

    def bot(x, y):
        return z0 + (x - cx) * tx + (y - cy) * ty
    return top, bot


def seg_dist(x, y, pts):
    d = np.full_like(x, 1e9)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        vx, vy = bx - ax, by - ay
        t = np.clip(((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy + 1e-9), 0, 1)
        d = np.minimum(d, np.hypot(x - ax - t * vx, y - ay - t * vy))
    return d
