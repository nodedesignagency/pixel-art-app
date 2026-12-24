"""Small card icons (44 x 30). Food uses the iso renderer; sauces are hand-placed pixels."""
import numpy as np
from PIL import Image
import iso
import layers
from iso import INK, Piece, disc, ramp, render, slab, noise, absent

IW, IH = 44, 30


def small(pieces, scale, by, cx=22):
    return render(pieces, zmax=30, zmin=-14, step=.4, w=IW, h=IH, cx=cx, by=by, scale=scale)


def over(*ims):
    out = Image.new('RGBA', (IW, IH))
    for im, dx, dy in ims:
        t = Image.new('RGBA', (IW, IH))
        t.paste(im, (dx, dy))
        out.alpha_composite(t)
    return out


def bread_icon(kind):
    p, _ = layers.bread(kind)
    im = small(p, 2.35, 7)
    return over((im, 0, 6), (im, 0, 0))


BOTTLE = [
    "......oo......",
    ".....oTTo.....",
    ".....oTTo.....",
    "....oTTtto....",
    "....oTTtto....",
    "...oooooooo...",
    "..ohMMMMMdDo..",
    "..ohMMMMMdDo..",
    ".ohMMMMMMMdDo.",
    ".ohMMMMMMMdDo.",
    ".oLLLLLLLLlLo.",
    ".oLLLLLLLLlLo.",
    ".oLLLSSSLLlLo.",
    ".oLLSSSSSLlLo.",
    ".oLLSSSSSLlLo.",
    ".oLLLSSSLLlLo.",
    ".oLLLLLLLLlLo.",
    ".ohMMMMMMMdDo.",
    ".ohMMMMMMMdDo.",
    ".ohMMMMMMMdDo.",
    ".ohMMMMMMMdDo.",
    ".odMMMMMMddDo.",
    "..odddddddDo..",
    "...oooooooo...",
]
JAR = [
    "..oooooooooo..",
    ".oTTTTTTTTtto.",
    ".oTTTTTTTTtto.",
    ".otttttttttto.",
    "..oooooooooo..",
    "..oGGGGGGGgo..",
    ".ohMMMMMMMdDo.",
    "ohMMMMMMMMMdDo",
    "ohMMMMMMMMMdDo",
    "oLLLLLLLLLLlLo",
    "oLLLLSSSLLLlLo",
    "oLLLSSSSSLLlLo",
    "oLLLSSSSSLLlLo",
    "oLLLLSSSLLLlLo",
    "oLLLLLLLLLLlLo",
    "ohMMMMMMMMMdDo",
    "ohMMMMMMMMMdDo",
    "ohMMMMMMMMMdDo",
    ".odMMMMMMMdDo.",
    "..oooooooooo..",
]


def sauce_icon(kind):
    r = layers.SAUCES[kind]
    cap = {'mayo': ('#5ba3c4', '#2f6d92'), 'mustard': ('#fdf0c8', '#d9b070'), 'ketchup': ('#fdf6e0', '#d6bfa0'),
           'pesto': ('#e8b54a', '#b07a24'), 'bbq': ('#e08a3c', '#a8541e'), 'sriracha': ('#58a83a', '#2f6e28')}[kind]
    rows = JAR if kind in ('mayo', 'pesto') else BOTTLE
    key = {'o': INK, 'T': iso.rgb(cap[0]), 't': iso.rgb(cap[1]), 'h': r[3], 'M': r[2], 'd': r[1], 'D': r[0],
           'L': iso.rgb('#fbeccb'), 'l': iso.rgb('#e0c493'), 'S': r[1] if kind != 'mayo' else iso.rgb('#e0a848'),
           'G': r[3], 'g': r[1]}
    im = Image.new('RGBA', (IW, IH))
    ox, oy = (IW - len(rows[0])) // 2, IH - len(rows) - (2 if rows is BOTTLE else 3)
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != '.':
                im.putpixel((ox + x, oy + y), (*key[c], 255))
    return im


def at(dx, dy):
    """World position whose ground point lands (dx, dy) pixels from the icon origin."""
    return dy + dx / 2, dy - dx / 2


def round_slices(rim, face, spots, r=9, seeds=6, core=None, chamber=.62, thick=3):
    out = []
    for i, (dx, dy, z) in enumerate(spots):
        cx, cy = at(dx, dy)
        t, b = disc(cx, cy, r, z, z + thick)

        def paint(x, y, zz, top, tone, cx=cx, cy=cy, i=i):
            d = np.hypot(x - cx, y - cy)
            a = np.arctan2(y - cy, x - cx) + i * .5 + .4
            w = np.where(top & (d < r - 1.3), 1, 0)
            tn = np.where(d < r * .66, chamber, .85)
            if seeds:
                k = np.cos(a * seeds) > .1
                tn = np.where((d > r * .28) & (d < r * .62) & k, .2, tn)
            if core is not None:
                tn = np.where(d < r * .2, core, tn)
            return np.where(w == 1, tn, np.where(top, .7, tone)), w
        out.append(Piece(t, b, rim, paint, [face]))
    return out


def uv(x, y):
    """Screen-aligned ground axes: u runs right, v runs towards the viewer."""
    return (x - y) / 1.414, (x + y) / 1.414


def wedge(r, spec=None, h=9, ramps=()):
    """Cheese wedge: point on the left, cut face towards the viewer."""
    def top(x, y):
        u, v = uv(x, y)
        ok = (u > -12) & (u < 12) & (v < 3 + (u + 12) * .30) & (v > 3 - (u + 12) * .52)
        return absent(ok, h)

    def paint(x, y, z, top_, tone):
        u, v = uv(x, y)
        tn = np.where(top_, np.where(v > 2 + (u + 12) * .28, .98, .80), np.where(z < 1.4, .22, .45))
        w = np.zeros(len(x), int)
        return spec(x, y, z, top_, tn) if spec else (tn, w)
    return [Piece(top, lambda x, y: np.zeros_like(x), r, paint, list(ramps))]


def holes(x, y, z, top_, tn):
    u, v = uv(x, y)
    for hu, hz, hr in ((-2, 4.4, 1.7), (4, 6.2, 1.3), (8, 3.4, 2.1)):
        tn = np.where(~top_ & (np.hypot(u - hu, z - hz) < hr), .05, tn)
    for hu, hv, hr in ((5, 1.5, 2.6), (9, -3.5, 1.9), (-2, 2, 1.5)):
        tn = np.where(top_ & (np.hypot(u - hu, v - hv) < hr), .42, tn)
    return tn, np.zeros(len(x), int)


def specks(x, y, z, top_, tn):
    n = noise(np.floor((x - y) / 2), np.floor((x + y) / 2 - z), 21)
    return np.where((n > .88) | (n < .09), .5, tn), np.where(n > .88, 1, np.where(n < .09, 2, 0))


def veins(x, y, z, top_, tn):
    n = noise(np.floor((x - y) / 2), np.floor(((x + y) / 2 - z) / 1), 5)
    return np.where(n > .82, .6, tn), np.where(n > .82, 1, 0)


def meat(r, fat, seed):
    out = []
    for j, (dx, dy, z) in enumerate([(-4, 10, 3.5), (5, 14, 1.5)]):
        cx, cy = at(dx, dy)

        def fold(x, y, cx=cx, cy=cy, j=j):
            u = ((x - cx) + (y - cy)) * .7071
            return 1.9 * np.sin(u * .62 + j * 2 + .5 * np.sin((x - y) * .2 + seed))

        def d(x, y, cx=cx, cy=cy, j=j):
            a = np.arctan2(y - cy, x - cx)
            return np.hypot(x - cx, y - cy) - (9.4 + .7 * np.sin(a * 5 + seed + j) + .4 * np.sin(a * 9 + j))

        def top(x, y, d=d, fold=fold, z=z):
            return absent(d(x, y) <= 0, z + fold(x, y))

        def paint(x, y, zz, top_, tone, d=d, fold=fold):
            rim = d(x, y) > -1.4
            return np.where(rim, .8, np.where(top_, .55 + fold(x, y) * .2, tone)), np.where(rim, 1, 0)
        out.append(Piece(top, lambda x, y, t=top: t(x, y) - 2.4, r, paint, [fat]))
    return out


def crop_strips(kind):
    """Bacon and lox: the layer's own strips, cut short."""
    p, _ = layers.LAYERS[kind]()
    if kind == 'bacon':
        out = []
        for q in p[1:3]:
            def top(x, y, q=q):
                return np.where((x > 9) & (x < 31), q.top(x, y), -99.)
            out.append(Piece(top, lambda x, y, f=top: f(x, y) - 2, q.ramp, q.paint, q.ramps))
        return out
    out = []
    for q in p[:2]:
        def top(x, y, q=q):
            return np.where((y > 8) & (y < 31), q.top(x, y), -99.)
        out.append(Piece(top, lambda x, y, f=top: f(x, y) - 2.6, q.ramp, q.paint, q.ramps))
    return out


def avocado_half():
    skin = ramp('#16261a', '#24421f', '#386028', '#548436')
    flesh = ramp('#8fbf45', '#b9d95c', '#dbe97e', '#f3f3a8')
    pit = ramp('#4a2412', '#7a401e', '#a9642f', '#d29a5c')

    def uv(x, y):
        return (x - y) / 1.414, (x + y) / 1.414 - 13

    def d(x, y):
        u, v = uv(x, y)
        wide = 8.6 + np.clip(u, -12, 12) * .17
        return np.sqrt((u / 12.2) ** 2 + (v / wide) ** 2)

    def top(x, y):
        return absent(d(x, y) <= 1, 6.0)

    def bot(x, y):
        return 6 - 6.5 * np.sqrt(np.clip(1 - d(x, y) ** 2, 0, 1))

    def paint(x, y, z, top_, tone):
        r = d(x, y)
        w = np.where(top_ & (r < .88), 1, 0)
        tn = np.where(r > .74, .1, np.where(r > .58, .4, .8))
        return np.where(w == 1, tn, np.where(top_, .8, tone)), w

    def dome(x, y):
        u, v = uv(x, y)
        r = np.hypot(u - 3.2, v) / 4.6
        return absent(r <= 1, 5.8 + 3.8 * np.sqrt(np.clip(1 - r * r, 0, 1)))

    def pp(x, y, z, top_, tone):
        u, v = uv(x, y)
        q = (u - 3.2) * .5 + v * .7 - (z - 6) * .9
        return np.where(q < -2.6, .9, np.where(q < .4, .6, .3)), np.zeros(len(x), int)
    return [Piece(top, bot, skin, paint, [flesh]), Piece(dome, lambda x, y: np.full_like(x, 5.5), pit, pp)]


def onion_icon():
    p = []
    for (dx, dy, z) in ((-6, 9, 0), (6, 13, .6)):
        cx, cy = at(dx, dy)
        for k, (ro, ri) in enumerate([(9.4, 6.6), (5.0, 2.4)]):
            def top(x, y, cx=cx, cy=cy, ro=ro, ri=ri, z=z):
                r = np.hypot(x - cx, y - cy)
                return absent((r <= ro) & (r >= ri), z + 3.4)

            def paint(x, y, zz, top_, tone, cx=cx, cy=cy, ro=ro):
                r = np.hypot(x - cx, y - cy)
                w = np.where(top_ & (r < ro - 1.1), 1, 0)
                return np.where(w == 1, .82, np.where(top_, .72, tone)), w
            p.append(Piece(top, lambda x, y, z=z: np.full_like(x, z),
                           ramp('#5c1f56', '#8a3379', '#b7569c', '#dc8fc4', '#f5c3e0'), paint,
                           [ramp('#b98ab4', '#dcb8d6', '#f1dcee', '#fcf3fb')]))
    return p


def brie_icon():
    rind = ramp('#a89684', '#d8cbb8', '#f6efdf', '#fffdf4')
    paste = ramp('#d2a04a', '#efca70', '#fbe49c', '#fff2c4')

    def spec(x, y, z, top_, tn):
        cut = ~top_ & (z > 1.6) & (z < 6.0)
        return np.where(cut, tn + .1, np.where(top_, .8, tn)), np.where(cut, 1, 0)
    return wedge(rind, spec, h=8, ramps=[paste])


TWO = [(-6, 9, 0), (6, 13, .8)]
THREE = [(-9, 8, 0), (7, 8, .3), (-1, 15, 1)]


def food_pieces(kind):
    r = ramp
    return {
        'ham': lambda: meat(r('#a03a4a', '#cc5c66', '#e87f82', '#f5a19c', '#fcc3b8'), r('#e2978a', '#ffdccb'), 1.0),
        'turkey': lambda: meat(r('#a8704a', '#cf9a6c', '#e6bb8e', '#f2d3ac', '#fae6c8'), r('#a35c2a', '#c47c40'), 3.0),
        'bacon': lambda: crop_strips('bacon'),
        'lox': lambda: crop_strips('lox'),
        'cheddar': lambda: wedge(r('#a84e0c', '#d8760f', '#f39a1e', '#fdbb38', '#ffd366')),
        'swiss': lambda: wedge(r('#a98428', '#d2b040', '#efd262', '#fbe88e', '#fff4b8'), holes),
        'pepperjack': lambda: wedge(r('#b3946e', '#dcc298', '#f3e2be', '#fdf4dc', '#fffbee'), specks,
                                    ramps=[r('#c8342a'), r('#4c8f34')]),
        'blue': lambda: wedge(r('#a89a80', '#d6cbb0', '#f0e9d4', '#fbf7ea', '#ffffff'), veins,
                              ramps=[r('#2e5a78', '#5b8ca6')]),
        'brie': brie_icon,
        'mozza': lambda: round_slices(r('#b9a48e', '#dccbb4', '#f3e8d6', '#fffaf0'),
                                      r('#dccbb4', '#f6eee0', '#fffdf8'), TWO, seeds=0, chamber=.9, thick=4),
        'tomato': lambda: round_slices(layers.TOMATO, layers.FLESH, TWO, r=9.6, seeds=5, core=.9),
        'cucumber': lambda: round_slices(r('#143f24', '#1f6130', '#35873a', '#57ab48'),
                                         r('#7fbf5a', '#a9d878', '#cfeda0', '#e9f9c8'), THREE, r=7.4, seeds=6),
        'pickles': lambda: round_slices(r('#33401a', '#4f6420', '#728a2a', '#93a93a'),
                                        r('#8a9a34', '#a9b848', '#c6d062', '#dde286'), THREE, r=7.4, seeds=5),
        'onion': onion_icon,
        'avocado': avocado_half,
    }.get(kind)


SCALE = {'egg': 2.2, 'katsu': 2.35, 'lettuce': 2.25, 'bacon': 1.25, 'lox': 1.55}


def food_icon(kind):
    f = food_pieces(kind)
    pieces = f() if f else layers.LAYERS[kind]()[0]
    im = render(pieces, zmax=16, zmin=-14, step=.25, w=90, h=80, cx=45, by=20, scale=SCALE.get(kind, 1.0))
    im = im.crop(im.getbbox())
    out = Image.new('RGBA', (IW, IH))
    assert im.width <= IW and im.height <= IH, (kind, im.size)
    out.paste(im, ((IW - im.width) // 2, (IH - im.height + 1) // 2))
    return out


def icon(kind):
    if kind in layers.SAUCES:
        return sauce_icon(kind)
    if kind in layers.BREADS:
        return bread_icon(kind)
    return food_icon(kind)


ALL = list(layers.BREADS) + list(layers.LAYERS)
