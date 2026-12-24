"""Hard-edged drawing helpers: everything lands on whole pixels."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from iso import INK, rgb

HERE = os.path.dirname(os.path.abspath(__file__))
TINY = ImageFont.truetype(f'{HERE}/../SandoShop/Fonts/Tiny5-Regular.ttf', 8)
JERSEY = ImageFont.truetype(f'{HERE}/../SandoShop/Fonts/Jersey10-Regular.ttf', 19)


def c4(c):
    c = rgb(c) if isinstance(c, str) else c
    return tuple(c) + (255,) if len(c) == 3 else tuple(c)


class Px:
    def __init__(self, w, h, bg=None):
        self.im = Image.new('RGBA', (w, h), c4(bg) if bg else (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)
        self.d.fontmode = '1'
        self.w, self.h = w, h

    def rect(self, x, y, w, h, c):
        if w > 0 and h > 0:
            self.d.rectangle((x, y, x + w - 1, y + h - 1), fill=c4(c))

    def box(self, x, y, w, h, fill, line=INK, cut=0):
        """Outlined box; cut=1 drops the corner pixels."""
        self.rect(x, y, w, h, line)
        self.rect(x + 1, y + 1, w - 2, h - 2, fill)
        if cut:
            for a, b in ((x, y), (x + w - 1, y), (x, y + h - 1), (x + w - 1, y + h - 1)):
                self.im.putpixel((a, b), (0, 0, 0, 0))

    def poly(self, pts, c):
        self.d.polygon(pts, fill=c4(c))

    def ell(self, x, y, w, h, c):
        self.d.ellipse((x, y, x + w - 1, y + h - 1), fill=c4(c))

    def line(self, pts, c, w=1):
        self.d.line(pts, fill=c4(c), width=w)

    def dot(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.im.putpixel((int(x), int(y)), c4(c))

    def text(self, x, y, s, c, font=TINY):
        self.d.text((x, y), s, font=font, fill=c4(c))

    def map(self, x, y, rows, key):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in key:
                    self.dot(x + i, y + j, key[ch])

    def paste(self, other, x=0, y=0):
        t = Image.new('RGBA', self.im.size)
        t.paste(other.im if isinstance(other, Px) else other, (x, y))
        self.im.alpha_composite(t)
        self.d = ImageDraw.Draw(self.im)
        self.d.fontmode = '1'

    def outline(self, c=INK):
        """One-pixel line around everything drawn so far."""
        a = np.array(self.im)
        m = a[..., 3] > 0
        e = np.zeros_like(m)
        e[1:] |= m[:-1]
        e[:-1] |= m[1:]
        e[:, 1:] |= m[:, :-1]
        e[:, :-1] |= m[:, 1:]
        a[e & ~m] = c4(c)
        self.im = Image.fromarray(a, 'RGBA')
        self.d = ImageDraw.Draw(self.im)
        self.d.fontmode = '1'


def mask_shade(px, mask, ramp, cx, cy, rx, ry, light=(-.55, -.65), bias=0.0, levels=None):
    """Fill a boolean mask as a soft ball lit from the upper left, banded to the ramp."""
    yy, xx = np.mgrid[0:px.h, 0:px.w]
    u, v = (xx - cx) / rx, (yy - cy) / ry
    t = .5 + .5 * (u * light[0] + v * light[1]) + bias
    idx = np.clip(np.floor(t * len(ramp)), 0, len(ramp) - 1).astype(int)
    a = np.array(px.im)
    a[mask] = np.array([c4(c) for c in ramp], np.uint8)[idx[mask]]
    px.im = Image.fromarray(a, 'RGBA')
    px.d = ImageDraw.Draw(px.im)
    px.d.fontmode = '1'
