"""Sandwich layers: bread slices and every filling, drawn with iso.py."""
import numpy as np
from iso import (Piece, S, absent, disc, noise, ramp, render, seg_dist, slab, smooth_noise)

# ---- bread ---------------------------------------------------------------------
CRUST = ramp('#6b2f1a', '#8e4220', '#b2602b', '#cf8240', '#e2a05a')
BREADS = {
    'white':     dict(crust=CRUST, crumb=ramp('#e0aa6a', '#efca92', '#f9e4bd', '#fdf3da', '#fffaeb'), spots=.16),
    'wheat':     dict(crust=ramp('#4f2614', '#70381a', '#91512a', '#ad6c39', '#c78a50'),
                      crumb=ramp('#a86a38', '#c48a50', '#d9a86c', '#e5bd85', '#efd0a0'), spots=.26),
    'rye':       dict(crust=ramp('#2c1512', '#42201a', '#5a2f22', '#73402c', '#8c543a'),
                      crumb=ramp('#5c3222', '#75452e', '#8d5a3c', '#a2704c', '#b7875f'), spots=.30),
    'sourdough': dict(crust=ramp('#54230f', '#7e3a16', '#a95a20', '#c97c33', '#dd9b50'),
                      crumb=ramp('#c98f4c', '#e3b878', '#f2d6a0', '#f8e6bf', '#fdf2d8'), spots=.10, holes=True),
    'grilled':   dict(crust=CRUST, crumb=ramp('#a3571f', '#d18f45', '#e9b566', '#f2ca80', '#f9dfa2'), spots=.10, grill=True),
    'seeded':    dict(crust=ramp('#5a2510', '#833a16', '#a9551f', '#c6722d', '#dc9145'),
                      crumb=ramp('#8a3f18', '#b0601f', '#c97a30', '#d98f42', '#e6a75a'), spots=.0, seeds=True),
}
BREAD_THICK = 8


def bread(kind, top_slice=False):
    b = BREADS[kind]
    t, bo, sd = slab(0, 0, S, S, 6, 0, BREAD_THICK, dome=1.6 if top_slice else 0.6)
    seed = 7 if top_slice else 3

    def paint(x, y, z, is_top, tone):
        d = sd(x, y)
        which = np.zeros(len(x), int)
        # crust sides: lit band up top, burnt band at the bottom, faint vertical baking marks
        along = np.where(y > x, x, y)
        side = tone + (z / BREAD_THICK - .5) * .34 - (noise(np.floor(along / 5), 1, seed) > .72) * .12
        crumb = is_top & (d < -2.6)
        rim = is_top & ~crumb
        gx, gy = np.floor((x - y) / 2), np.floor((x + y) / 2)
        n = noise(gx, gy, seed)
        c = np.full(len(x), .86)
        c = np.where(d > -5.2, .66, c)
        c = np.where((n < b['spots']) & (d < -4), .5, c)
        c = np.where((n < b['spots'] * .28) & (d < -4), .28, c)
        c = np.where((smooth_noise(x, y, 9, seed) > .62) & (c > .8), .72, c)
        if b.get('holes'):
            h = smooth_noise(x, y, 3.4, seed + 4)
            c = np.where((h > .80) & (d < -4), .30, np.where((h > .72) & (d < -4), .5, c))
        if b.get('grill'):
            g = np.mod(x + y * .0 + 1, 8)
            c = np.where((g < 2.4) & (d < -3.4), .1, np.where((g < 3.4) & (d < -3.4), .3, c))
        if b.get('seeds'):
            c = np.where(smooth_noise(x, y, 8, seed) > .55, .7, .5) + (tone - .84) * .8
            c = np.where(d > -5, .3, c)
        tone = np.where(crumb, c, np.where(rim, .78 - .2 * (d > -1), side))
        which = np.where(crumb, 1, 0)
        if b.get('seeds'):
            sx, sy = np.floor((x - y) / 5), np.floor(((x + y) / 2 + (sx_odd(x, y)) * 2) / 4)
            inx, iny = np.mod(x - y, 5), np.mod((x + y) / 2 + sx_odd(x, y) * 2, 4)
            jx, jy = np.floor(noise(sx, sy, 11) * 3), np.floor(noise(sx, sy, 12) * 3)
            seedpx = is_top & (noise(sx, sy, 5) > .22) & (inx >= jx) & (inx < jx + 2) & (iny >= jy) & (iny < jy + 1) & (d < -2)
            which = np.where(seedpx, 2, which)
            tone = np.where(seedpx, .9, tone)
        return tone, which
    ramps = [b['crumb'], ramp('#b98142', '#fbeec2')]
    return [Piece(t, bo, b['crust'], paint, ramps)], BREAD_THICK


def sx_odd(x, y):
    return np.mod(np.floor((x - y) / 5), 2)


# ---- helpers for soft sheets ---------------------------------------------------

def sheet(z, amp, over, drop, thick, seed, wave=1.0, cx=S / 2, cy=S / 2, half=S / 2, fold=None):
    """A floppy sheet: ruffled outline, hangs down once it passes the bread's edge."""
    def edge(x, y):
        a = np.arctan2(y - cy, x - cx)
        m = np.maximum(np.abs(x - cx), np.abs(y - cy)) * .72 + np.hypot(x - cx, y - cy) * .28
        lim = half + over + wave * (np.sin(a * 9 + seed) + .7 * np.sin(a * 17 + seed * 2.3))
        return m - lim

    def top(x, y):
        d = edge(x, y)
        out = np.maximum(np.maximum(x - (S - .5), y - (S - .5)), 0)
        a = np.arctan2(y - cy, x - cx)
        r = np.hypot(x - cx, y - cy) / half
        ruff = amp * np.sin(a * 11 + seed * 1.7) * np.clip(r - .45, 0, 1) * 1.6
        base = z + ruff + (smooth_noise(x, y, 7, seed) - .5) * amp * 1.4
        if fold is not None:
            base = base + fold(x, y)
        return absent(d <= 0, base - out * drop)
    return top, (lambda x, y: top(x, y) - thick), edge


# ---- veg -----------------------------------------------------------------------
GREEN = ramp('#1d4a1f', '#2f7a28', '#4fa52c', '#7cc93c', '#b4e35a', '#dcf58c')


def lettuce():
    t, b, ed = sheet(3.2, 1.5, 2.9, 1.0, 2.4, 1.3, wave=1.4)

    def paint(x, y, z, top, tone):
        a = np.arctan2(y - S / 2, x - S / 2)
        r = np.hypot(x - S / 2, y - S / 2)
        rib = (np.abs(np.mod(a * 9 / np.pi + .5, 1) - .5) < .10) & (r > 4)
        t2 = tone + (smooth_noise(x, y, 4, 9) - .5) * .5 - .06
        t2 = np.where(rib & top, .9, t2)
        t2 = np.where((ed(x, y) > -1.3) & top, t2 + .22, t2)
        return t2, np.zeros(len(x), int)
    t2, b2, ed2 = sheet(1.4, 1.3, 3.6, 1.1, 2.0, 4.1, wave=1.5)

    def paint2(x, y, z, top, tone):
        return tone - .22 + (smooth_noise(x, y, 4, 2) - .5) * .4, np.zeros(len(x), int)
    return [Piece(t, b, GREEN, paint), Piece(t2, b2, GREEN, paint2)], 4


TOMATO = ramp('#7d1220', '#b81c26', '#dc3329', '#f0563a', '#fb8a5c')
FLESH = ramp('#c92a28', '#e8483a', '#f76f54', '#ff9f7c', '#ffd49a')


def tomato():
    out = []
    spec = [(10, 10, 0), (31, 10, .6), (10, 31, .6), (30.5, 30.5, 1.4)]
    for i, (cx, cy, z) in enumerate(spec):
        t, b = disc(cx, cy, 11.6, z, z + 3.4)

        def paint(x, y, zz, top, tone, cx=cx, cy=cy, i=i):
            r = np.hypot(x - cx, y - cy)
            a = np.arctan2(y - cy, x - cx) + i
            w = np.where(top & (r < 10.2), 1, 0)
            seg = np.mod(a * 5 / (2 * np.pi), 1)
            chamber = (r > 3.2) & (r < 8.2) & (seg > .2) & (seg < .8)
            seed = chamber & (np.abs(r - 6) < 1.3) & (np.abs(np.mod(seg, .3) - .15) < .07)
            tn = np.where(chamber, .30, .70)
            tn = np.where(seed, .95, tn)
            tn = np.where((r < 2), .8, tn)
            return np.where(w == 1, tn, np.where(top, .75, tone)), w
        out.append(Piece(t, b, TOMATO, paint, [FLESH]))
    return out, 4


def cucumber():
    skin = ramp('#143f24', '#1f6130', '#35873a', '#57ab48')
    fl = ramp('#7fbf5a', '#a9d878', '#cfeda0', '#e9f9c8', '#f7ffe4')
    out = []
    pts = [(7, 7), (20, 5), (33, 7), (6, 20), (20, 20), (34.5, 19), (7, 33.5), (19, 34.5), (33, 33)]
    for i, (cx, cy) in enumerate(pts):
        z = .3 * (i % 3) + (.8 if i == 4 else 0)
        t, b = disc(cx, cy, 7.6, z, z + 2.8)

        def paint(x, y, zz, top, tone, cx=cx, cy=cy, i=i):
            r = np.hypot(x - cx, y - cy)
            a = np.arctan2(y - cy, x - cx) + i * .4
            w = np.where(top & (r < 6.4), 1, 0)
            tn = np.where(r < 4.3, .5, .85)
            tn = np.where((np.abs(r - 3) < .9) & (np.cos(a * 6) > .3), .15, tn)
            return np.where(w == 1, tn, np.where(top, .6, tone)), w
        out.append(Piece(t, b, skin, paint, [fl]))
    return out, 3


def pickles():
    skin = ramp('#33401a', '#4f6420', '#728a2a', '#93a93a')
    fl = ramp('#8a9a34', '#a9b848', '#c6d062', '#dde286', '#eef0b0')
    out = []
    pts = [(6, 7), (20, 5.5), (34, 7), (5.5, 21), (19, 19), (33, 21), (8, 34.5), (22, 34), (35, 35)]
    for i, (cx, cy) in enumerate(pts):
        z = .5 * (i % 2)
        rr = 7.2

        def top(x, y, cx=cx, cy=cy, z=z):
            a = np.arctan2(y - cy, x - cx)
            return absent(np.hypot(x - cx, y - cy) <= rr + .5 * np.cos(a * 9), z + 2.8)

        def paint(x, y, zz, top_, tone, cx=cx, cy=cy, i=i):
            r = np.hypot(x - cx, y - cy)
            a = np.arctan2(y - cy, x - cx) + i
            w = np.where(top_ & (r < 5.9), 1, 0)
            tn = np.where(r < 3.9, .45, .75)
            tn = np.where((np.abs(r - 2.4) < .8) & (np.cos(a * 5) > .3), .95, tn)
            return np.where(w == 1, tn, np.where(top_, .5, tone)), w
        out.append(Piece(top, lambda x, y, z=z: np.full_like(x, z), skin, paint, [fl]))
    return out, 3


def onion():
    r1 = ramp('#5c1f56', '#8a3379', '#b7569c', '#dc8fc4', '#f5c3e0')
    r2 = ramp('#b98ab4', '#dcb8d6', '#f1dcee', '#fcf3fb')
    out = []
    spec = [(11, 11, 0), (30, 9, .4), (9, 30, .4), (29.5, 29.5, 1)]
    for i, (cx, cy, z) in enumerate(spec):
        for k, (ro, ri) in enumerate([(11.4, 8.6), (7.4, 5), (3.6, 0)]):
            def top(x, y, cx=cx, cy=cy, ro=ro, ri=ri, z=z, k=k):
                r = np.hypot(x - cx, y - cy)
                return absent((r <= ro) & (r >= ri), z + 3.2 - .6 * k)

            def paint(x, y, zz, top_, tone, cx=cx, cy=cy, ro=ro):
                r = np.hypot(x - cx, y - cy)
                w = np.where(top_ & (r < ro - 1.1), 1, 0)
                return np.where(w == 1, .82, np.where(top_, .72, tone)), w
            out.append(Piece(top, lambda x, y, z=z: np.full_like(x, z), r1, paint, [r2]))
    return out, 3


def avocado():
    skin = ramp('#1f3318', '#2f5220', '#47752a', '#669a35')
    fl = ramp('#7fae3c', '#a5cc50', '#c9e06c', '#e4ee90', '#f6f6b8')
    out = []
    for i in range(5):
        c = 3.5 + i * 8.6

        def top(x, y, c=c, i=i):
            u = (x - 20) / 23.5
            bow = 3.2 * u * u
            v = (y - c + bow) / 6.6
            r = u * u + v * v
            return absent(r <= 1, 2.4 + (y - c + bow) * -.28 + i * .25)

        def paint(x, y, z, top_, tone, c=c):
            u = (x - 20) / 23.5
            v = (y - c + 3.2 * u * u) / 6.6
            r = np.sqrt(u * u + v * v)
            w = np.where(top_ & (r < .86), 1, 0)
            tn = np.where(v > .35, .42, np.where(v > -.1, .66, .92))
            tn = np.where(r > .72, .2, tn)
            return np.where(w == 1, tn, np.where(top_, .55, tone)), w
        out.append(Piece(top, lambda x, y, i=i: np.full_like(x, -.4 + i * .25), skin, paint, [fl]))
    return out, 4


# ---- mains ---------------------------------------------------------------------

def folded(r, fat, seeds, z=3.6, over=2.2, drop=1.2, lift=5):
    """Two ruffled slices of deli meat."""
    out = []
    for j, sd in enumerate(seeds):
        ang = .8 + j * .9

        def fold(x, y, ang=ang, sd=sd):
            u = (x - 20) * np.cos(ang) + (y - 20) * np.sin(ang)
            w = (x - 20) * -np.sin(ang) + (y - 20) * np.cos(ang)
            return 1.5 * np.sin(u * .55 + 1.2 * np.sin(w * .16 + sd))
        t, b, ed = sheet(z - j * 2.3, .7, over + j * 1.2, drop, 2.2, sd, wave=1.3, fold=fold)

        def paint(x, y, zz, top_, tone, ed=ed, fold=fold, j=j):
            tn = .52 + fold(x, y) * .19 - j * .12
            tn = np.where(top_, tn, tone - .02)
            rim = ed(x, y) > -1.5
            return np.where(rim, .75 - .25 * (~top_), tn), np.where(rim, 1, 0)
        out.append(Piece(t, b, r, paint, [fat]))
    return out, lift


def ham():
    return folded(ramp('#a03a4a', '#cc5c66', '#e87f82', '#f5a19c', '#fcc3b8', '#ffdcd0'),
                  ramp('#c06a62', '#f0b0a2', '#ffdccb'), (2.6, 5.1), over=1.8)


def turkey():
    return folded(ramp('#a8704a', '#cf9a6c', '#e6bb8e', '#f2d3ac', '#fae6c8', '#fff3de'),
                  ramp('#8a4a24', '#b56b35', '#d08c4c'), (3.4, .7), over=1.6, drop=.9)


def lox():
    r = ramp('#b83a1c', '#e05a2a', '#f37a3c', '#fb9a58', '#ffb87c')
    fat = ramp('#ffcfa0', '#ffe3c4')
    out = []
    for j, (cx, cy, z) in enumerate([(10, 20, 2.6), (22, 20, 3.0), (33, 21, 3.4)]):
        def top(x, y, cx=cx, cy=cy, z=z, j=j):
            u, v = (x - cx) / 9.0, (y - cy) / (22.5 - (j == 1) * 1)
            r = np.abs(u) ** 2.6 + np.abs(v) ** 3.4
            out_ = np.maximum(np.maximum(y - 39.5, x - 39.5), 0)
            return absent(r <= 1, z - 1.6 * u * u + .8 * np.sin(y * .5 + j) - out_ * 1.2)

        def paint(x, y, zz, top_, tone, cx=cx, cy=cy, j=j):
            v = (y - cy) + .11 * (x - cx) ** 2
            stripe = np.mod(v + j * 2, 6.2) < 1.3
            tn = np.where(top_, .62 - .02 * (x - cx) + .10 * np.sin(y * .5 + j), tone)
            return np.where(stripe & top_, .8, tn), np.where(stripe, 1, 0) * top_
        out.append(Piece(top, lambda x, y, f=top: f(x, y) - 2.8, r, paint, [fat]))
    return out, 4


def bacon():
    r = ramp('#4f1212', '#7c1f1a', '#a93524', '#cc5532', '#e27a4a')
    fat = ramp('#c77a52', '#eeb287', '#fbd6ae', '#ffeccf')
    out = []
    for j in range(4):
        c = 4.5 + j * 10.4

        def top(x, y, c=c, j=j):
            wob = 1.1 * np.sin(x * .33 + j * 2)
            ok = (np.abs(y - c - wob) < 4.5) & (x > -3.5 + j % 2) & (x < 43.5 - (j % 2) * 1.5)
            return absent(ok, 2.7 + 1.7 * np.sin(x * .52 + j * 1.4) - np.maximum(x - 40, 0) * .8)

        def paint(x, y, zz, top_, tone, c=c, j=j):
            v = y - c - 1.1 * np.sin(x * .33 + j * 2) + .5 * np.sin(x * .9 + j)
            isfat = (np.abs(v + 1.7) < 1.0) | (np.abs(v - 2.3) < .8) | (v < -3.9)
            tn = .46 + .22 * np.sin(x * .52 + j * 1.4)
            tn = np.where(top_, tn, tone - .1)
            return np.where(isfat, tn + .15, tn), np.where(isfat, 1, 0)
        out.append(Piece(top, lambda x, y, f=top: f(x, y) - 2.0, r, paint, [fat]))
    return out, 4


def egg():
    white = ramp('#c9a98c', '#e8d3b8', '#fbf0dc', '#ffffff')
    yolk = ramp('#c9560e', '#ee8413', '#fba91f', '#ffcf45', '#fff0a0')
    def ed(x, y):
        a = np.arctan2(y - 20, x - 20)
        m = np.maximum(np.abs(x - 20), np.abs(y - 20)) * .6 + np.hypot(x - 20, y - 20) * .4
        return m - (21.4 + 1.5 * np.sin(a * 3 + 1) + 1.1 * np.sin(a * 5 + 4))

    def t(x, y):
        o = np.maximum(np.maximum(x - 40, y - 40), 0)
        return absent(ed(x, y) <= 0, 2.2 + .5 * np.sin(x * .3) - o * 2.6)

    def b(x, y):
        return t(x, y) - 2.4
    yc = (21.5, 21.5)

    def paint(x, y, z, top_, tone):
        r = np.hypot(x - yc[0], y - yc[1])
        tn = np.where(top_, .84, .42)
        tn = np.where(top_ & (ed(x, y) > -2.2), .62, tn)
        tn = np.where(top_ & (r < 12) & (x + y > 43), .6, tn)
        tn = np.where((ed(x, y) > -1) & (noise(np.floor(x / 3), np.floor(y / 3), 4) > .55), .1, tn)
        return tn, np.zeros(len(x), int)

    def dome(x, y):
        r = np.hypot(x - yc[0], y - yc[1]) / 9.2
        return absent(r <= 1, 1.8 + 5.4 * np.sqrt(np.clip(1 - r * r, 0, 1)))

    def ypaint(x, y, z, top_, tone):
        dx, dy = x - yc[0], y - yc[1]
        tn = .55 - .035 * (dx + dy) + .015 * (dy - dx)
        shine = (np.abs((x - y) + 5) < 3) & (np.abs((x + y) / 2 - z - 11.2) < 1.2)
        return np.where(shine, .95, np.clip(tn, .05, .79)), np.zeros(len(x), int)
    return [Piece(t, b, white, paint), Piece(dome, lambda x, y: np.full_like(x, 1.0), yolk, ypaint)], 4


def katsu():
    r = ramp('#5e2a10', '#8a4515', '#b5651f', '#d6892f', '#ecae4e', '#f8d080')
    meat = ramp('#b87a5c', '#e2ab8a', '#f5cfb0', '#fde6cf')
    t0, b, sd = slab(-1, -1, 41, 41, 5, 0, 7)

    def top(x, y):
        v = t0(x, y)
        return np.where(v > -90, v + (noise(np.floor(x / 1.7), np.floor(y / 1.7), 3) - .5) * 1.5, v)

    def paint(x, y, z, top_, tone):
        n = noise(np.floor((x - y) / 3), np.floor((x + y) / 2 - z), 8)
        cut = ~top_ & (z > 1.8) & (z < 5.0) & (sd(x, y) > -2)
        base = np.where(top_, .58, tone + .06)
        tn = np.where(n > .80, base + .26, np.where(n < .18, base - .2, np.where(n < .34, base - .1, base)))
        m = np.where(noise(np.floor((x - y) / 3), np.floor(z / 1.5), 2) > .7, .55, .8) - (x > y) * .16
        return np.where(cut, m, tn), np.where(cut, 1, 0)
    return [Piece(top, b, r, paint, [meat])], 7


# ---- cheese --------------------------------------------------------------------

def cheese_slice(r, spec=None, flaps=((20, 8), (17, 9)), drips=()):
    """Square slice with a folded corner hanging over each front face of the bread."""
    t0, _, sd = slab(-.8, -.8, 40.8, 40.8, 2.5, 0, 2)
    DROP = 5.0

    def top(x, y):
        v = t0(x, y)
        ox, oy = x - 40.8, y - 40.8
        for (c, half), along, out_ in ((flaps[0], y, ox), (flaps[1], x, oy)):
            k = (out_ > -1) & (out_ < 2.1) & (np.abs(along - c) < half * (1 - np.clip(out_, 0, 9) / 2.1))
            v = np.where(k, 2 - np.clip(out_, 0, 9) * DROP, v)
        for face, c, half, ln in drips:
            along, out_ = (y, ox) if face == 'x' else (x, oy)
            k = (out_ > -1) & (out_ < ln) & (np.abs(along - c) < half * np.sqrt(np.clip(1 - np.clip(out_, 0, 9) / ln, 0, 1)) + .4)
            v = np.where(k, 2 - np.clip(out_, 0, 9) * DROP, v)
        return v

    def bot(x, y):
        o = np.maximum(np.maximum(x - 40.8, y - 40.8), 0)
        return np.where(o > 0, 2 - o * DROP - 3.5, 0)

    def paint(x, y, z, top_, tone):
        over = (np.maximum(x, y) > 40.0) | (z < 1.0)
        tn = np.where(over, np.where(y > x, .60, .38), .80)
        w = np.zeros(len(x), int)
        if spec:
            tn, w = spec(x, y, z, ~over, tn, over)
        return tn, w
    return [Piece(top, bot, r, paint)]


def cheddar():
    r = ramp('#a84e0c', '#d8760f', '#f39a1e', '#fdbb38', '#ffd366', '#ffe694')

    def spec(x, y, z, top_, tn, over):
        sheen = np.mod(x + y * .15, 26)
        return np.where(top_ & (sheen > 7) & (sheen < 10), .95, np.where(top_, .72, tn)), np.zeros(len(x), int)
    return cheese_slice(r, spec, flaps=((21, 11), (15, 10))), 2


def swiss():
    r = ramp('#a98428', '#d2b040', '#efd262', '#fbe88e', '#fff4b8')
    holes = [(11, 13, 3.4), (27, 9, 2.6), (30, 27, 3.8), (13, 30, 3.2), (20, 20, 2.2)]

    def spec(x, y, z, top_, tn, over):
        for hx, hy, hr in holes:
            d = np.hypot(x - hx, y - hy)
            tn = np.where((d < hr) & top_, np.where((x + y) < hx + hy + .6, .12, .42), tn)
        for c, face in ((19, x > y), (16, x < y)):
            al = np.where(x > y, y, x)
            tn = np.where(over & face & (np.hypot(al - c, z + 1.2) < 1.9), .05, tn)
        return tn, np.zeros(len(x), int)
    return cheese_slice(r, spec, flaps=((19, 10), (17, 12))), 2


def pepperjack():
    r = ramp('#b3946e', '#dcc298', '#f3e2be', '#fdf4dc', '#fffbee')

    def spec(x, y, z, top_, tn, over):
        n = noise(np.floor((x - y) / 3), np.floor((x + y) / 2 - z), 6)
        big = np.mod(x - y, 3) < 2
        red, grn = (n > .90) & big, (n < .08) & big
        return np.where(red | grn, .5, tn), np.where(red, 1, np.where(grn, 2, 0))
    p = cheese_slice(r, spec, flaps=((18, 9), (22, 11)))
    p[0].ramps = [ramp('#c8342a'), ramp('#4c8f34')]
    return p, 2


def mozza():
    r = ramp('#b9a48e', '#dccbb4', '#f3e8d6', '#fffaf0', '#ffffff')
    out = []
    for i, (cx, cy, z) in enumerate([(11, 11, 0), (30, 11, .5), (11, 30, .5), (29.5, 29.5, 1.3)]):
        t, b = disc(cx, cy, 11.2, z, z + 3.6)

        def paint(x, y, zz, top_, tone, cx=cx, cy=cy):
            d = np.hypot(x - cx, y - cy)
            tn = np.where(d > 9.2, .62, .85)
            tn = np.where((x + y) - cx - cy > 8.5, .5, tn)
            tn = np.where((smooth_noise(x, y, 4, 3 + cx) > .62) & (d < 8), .62, tn)
            return np.where(top_, tn, tone), np.zeros(len(x), int)
        out.append(Piece(t, b, r, paint))
    return out, 4


def brie():
    r = ramp('#c08a3c', '#e4b95e', '#f7d988', '#fdeaae', '#fff6d2')
    rind = ramp('#b8a898', '#e2d8c8', '#fbf6ea')
    out = []
    for i in range(4):
        c = 4 + i * 10.7
        t, b, sd = slab(-1.8 + i % 2, c - 4.6, 42 - i % 2, c + 4.6, 2, 0, 4)

        def paint(x, y, z, top_, tone, c=c, sd=sd):
            rim = (top_ & (np.abs(y - c) > 3.2)) | (~top_ & (y > c + 3.4))
            tn = np.where(top_, .74 - .22 * (smooth_noise(x, y, 5, 2) > .6), tone + .1)
            return np.where(rim, np.where(top_, .8, .5), tn), np.where(rim, 1, 0)
        out.append(Piece(t, b, r, paint, [rind]))
    return out, 4


def blue():
    r = ramp('#a89a80', '#d6cbb0', '#f0e9d4', '#fbf7ea', '#ffffff')
    veins = ramp('#2e5a78', '#5b8ca6')
    t0, b, sd = slab(-1, -1, 41, 41, 4, 0, 4)

    def top(x, y):
        v = t0(x, y)
        return np.where(v > -90, v + np.floor(smooth_noise(x, y, 5, 8) * 3 - 1), v)

    def paint(x, y, z, top_, tone):
        sx, sy = np.floor((x - y) / 2), np.floor((x + y) / 2 - z)
        wob = 3 * np.sin(sy * .5) + 2 * np.sin(sx * .35 + 1)
        v = (np.mod(sx * 1.0 + wob, 11) < 1.0) & (noise(sx, sy, 2) > .25)
        v |= noise(sx, np.floor(sy / 2), 4) > .95
        return np.where(v, np.where(top_, .7, .3), tone), np.where(v, 1, 0)
    return [Piece(top, b, r, paint, [veins])], 4


# ---- sauces --------------------------------------------------------------------
SAUCES = {
    'mayo':     ramp('#bfa888', '#e8d8b8', '#fdf6e0', '#ffffff'),
    'mustard':  ramp('#a86a08', '#dc9c10', '#f8c824', '#ffe978'),
    'ketchup':  ramp('#7a0f14', '#b81a1c', '#de3426', '#ff8a6a'),
    'pesto':    ramp('#1f4a1a', '#3a7424', '#5e9c30', '#a4d060'),
    'bbq':      ramp('#2e0f0a', '#561d12', '#7e301a', '#c0683a'),
    'sriracha': ramp('#8a1a08', '#cf3410', '#f45a1c', '#ffb070'),
}


def sauce(kind):
    r = SAUCES[kind]
    # one looping squiggle that sweeps left-right across the screen as it comes forward
    q = np.linspace(0, 1, 120)
    s = 12 + q * 58                                   # x + y
    w = (np.minimum(s, 80 - s) - 5) * .92
    d = w * np.clip(np.sin(q * np.pi * 5.5 + .5) * 1.2, -1, 1)
    zig = list(zip((s + d) / 2, (s - d) / 2))
    drips = [('x', 27, 1.5, 1.7), ('x', 12, 1.2, .9), ('y', 24, 1.5, 1.3), ('y', 33, 1.1, .7)]
    R, DROP = 1.7, 5.0

    def top(x, y):
        dd = seg_dist(x, y, zig)
        v = absent(dd <= R, .4 + np.sqrt(np.clip(R * R - dd * dd, 0, None)) * .7)
        for face, c, half, ln in drips:
            along, o = (y, x - 39.8) if face == 'x' else (x, y - 39.8)
            c0 = np.clip(o, 0, 9)
            k = (o > -5) & (o < ln) & (np.abs(along - c) < half * np.sqrt(np.clip(1 - c0 / ln, 0, 1)) + .35)
            v = np.where(k, np.maximum(1.3 - c0 * DROP, -50), v)
        return v

    def bot(x, y):
        o = np.maximum(np.maximum(x - 39.8, y - 39.8), 0)
        return np.where(o > 0, 1.3 - o * DROP - 3, -.6)

    def paint(x, y, z, top_, tone):
        dd = seg_dist(x, y, zig)
        over = np.maximum(x, y) > 39.6
        hi = (dd < .8) & (noise(np.floor((x - y) / 6), np.floor((x + y) / 8), 3) > .4)
        tn = np.where(hi, .9, np.where(dd < 1.4, .62, .4))
        return np.where(over, np.where(y > x, .62, .4), tn), np.zeros(len(x), int)
    return [Piece(top, bot, r, paint)], 1


LAYERS = {
    'ham': ham, 'turkey': turkey, 'bacon': bacon, 'egg': egg, 'lox': lox, 'katsu': katsu,
    'cheddar': cheddar, 'swiss': swiss, 'mozza': mozza, 'brie': brie, 'pepperjack': pepperjack, 'blue': blue,
    'lettuce': lettuce, 'tomato': tomato, 'cucumber': cucumber, 'avocado': avocado, 'onion': onion, 'pickles': pickles,
    **{k: (lambda k=k: sauce(k)) for k in SAUCES},
}
