"""The sandwich shop: back wall, counter, and the little things that move."""
import numpy as np
from PIL import Image
import iso
import layers
from iso import INK, Piece, noise, ramp, render, rgb, slab
from px import JERSEY, TINY, Px, c4

W, H = 224, 250
COUNTER_Y = 160          # back edge of the counter top
BOARD = (138, 162)       # back corner of the chopping board on the counter

BRICK = ['#5b2620', '#763224', '#8c3f29', '#a04c30']
WOOD = ['#2f1517', '#4a221b', '#6b3420', '#8d4a28', '#b0643090'[:7], '#cf8440']
NIGHT = ['#141c3c', '#1d2b55', '#2a4070', '#3d5f8c', '#5e8bab']


def ceiling(p):
    p.rect(0, 0, W, 34, '#24110f')
    for y in range(0, 34, 7):
        p.rect(0, y, W, 6, '#31181600'[:7])
        p.rect(0, y + 6, W, 1, '#1b0c0d')
        for x in range((y * 13) % 41, W, 57):
            p.rect(x, y, 1, 6, '#1b0c0d')
            p.rect(x + 9, y + 2, 7, 1, '#3d1f1a')
    for x in (20, 112, 204):                       # rafters
        p.rect(x - 5, 0, 10, 30, '#1b0c0d')
        p.rect(x - 4, 0, 8, 30, '#4a221b')
        p.rect(x - 4, 0, 2, 30, '#6b3420')
        p.rect(x + 3, 0, 1, 30, '#32161500'[:7])
    p.rect(0, 28, W, 9, INK)                        # main beam
    p.rect(0, 29, W, 6, '#6b3420')
    p.rect(0, 29, W, 1, '#8d4a28')
    p.rect(0, 33, W, 2, '#4a221b')
    for x in range(6, W, 23):
        p.rect(x, 31, 9, 1, '#5a2b1d')


def bricks(p):
    p.rect(0, 37, W, 90, BRICK[0])
    for j, y in enumerate(range(37, 127, 6)):
        for x in range(-6 + (j % 2) * 7, W, 14):
            n = noise(np.float64(x), np.float64(y), 3)
            c = BRICK[1] if n < .30 else BRICK[2] if n < .88 else BRICK[3]
            p.rect(x, y, 13, 5, c)
            p.rect(x, y, 13, 1, BRICK[3] if c != BRICK[1] else BRICK[2])
            if n > .55:
                p.rect(x + 4, y + 3, 3, 1, BRICK[1])
    p.rect(0, 37, W, 3, '#3c1a1a')                  # shadow under the beam


def wainscot(p):
    """Green panelling behind the counter - keeps the sandwich readable."""
    p.rect(0, 116, W, 46, '#173328')
    for x in range(-3, W, 11):
        p.rect(x, 121, 10, 40, '#24513b')
        p.rect(x, 121, 1, 40, '#33694a')
        p.rect(x + 9, 121, 1, 40, '#1c4231')
    p.rect(0, 114, W, 7, INK)
    p.rect(0, 115, W, 5, '#2f6446')
    p.rect(0, 115, W, 1, '#4c8a5c')
    p.rect(0, 119, W, 1, '#24513b')
    p.rect(0, 121, W, 2, '#173328')
    p.rect(0, 146, W, 14, '#1c4231')
    for x in range(-3, W, 11):
        p.rect(x + 9, 146, 1, 14, '#153026')


def window(p, x=10, y=48, w=74, h=62):
    p.rect(x - 1, y - 1, w + 2, h + 2, INK)
    p.rect(x, y, w, h, '#6b3420')
    p.rect(x, y, w, 1, '#8d4a28')
    ix, iy, iw, ih = x + 3, y + 3, w - 6, h - 6
    p.rect(ix, iy, iw, ih, NIGHT[1])
    p.rect(ix, iy, iw, 16, NIGHT[0])
    p.rect(ix, iy + 34, iw, ih - 34, NIGHT[2])
    for k in range(ix, ix + iw, 2):                 # dithered sky bands
        p.dot(k, iy + 16, NIGHT[0]); p.dot(k + (1 if k + 1 < ix + iw else 0), iy + 33, NIGHT[2])
    p.ell(ix + 6, iy + 2, 10, 10, '#fbeccb')         # moon
    p.ell(ix + 9, iy + 1, 9, 9, NIGHT[0])
    for sx, sy in ((3, 20), (20, 4), (27, 9), (33, 10), (43, 6), (46, 17), (8, 20), (28, 19)):
        p.dot(ix + sx, iy + sy, '#b9d3e0')
    # skyline
    b = [(0, 26, 10), (10, 18, 9), (19, 30, 7), (26, 22, 11), (37, 33, 8), (45, 25, 10), (55, 35, 13)]
    for bx, by, bw in b:
        p.rect(ix + bx, iy + by, bw, ih - by, '#101630')
        p.rect(ix + bx, iy + by, bw, 1, NIGHT[2])
        for wy in range(by + 3, ih - 2, 4):
            for wx in range(bx + 2, bx + bw - 2, 3):
                if noise(np.float64(wx), np.float64(wy), 9) > .52:
                    p.rect(ix + wx, iy + wy, 2, 2, '#f5b73d' if noise(np.float64(wx), np.float64(wy), 2) > .35 else '#e8743c')
    p.rect(ix + 30, iy + 16, 1, 6, '#101630')       # antenna
    p.dot(ix + 30, iy + 15, '#e8432e')
    # mullions
    for mx in (ix + iw // 3, ix + 2 * iw // 3):
        p.rect(mx - 1, iy, 3, ih, INK); p.rect(mx, iy, 1, ih, '#8d4a28')
    p.rect(ix, iy + 13, iw, 3, INK); p.rect(ix, iy + 14, iw, 1, '#8d4a28')
    # sill
    p.rect(x - 4, y + h, w + 8, 5, INK)
    p.rect(x - 3, y + h, w + 6, 4, '#b06430'); p.rect(x - 3, y + h, w + 6, 1, '#e09a50')
    p.rect(x - 3, y + h + 3, w + 6, 1, '#6b3420')


def loaf(p, x, y, w, c=('#6b2f1a', '#a9551f', '#cf8240', '#efb56a')):
    p.rect(x + 1, y, w - 2, 7, INK); p.rect(x, y + 1, w, 6, INK)
    p.rect(x + 2, y + 1, w - 4, 5, c[2]); p.rect(x + 1, y + 2, w - 2, 5, c[1])
    p.rect(x + 2, y + 1, w - 4, 2, c[2]); p.rect(x + 3, y + 1, w - 7, 1, c[3])
    for k in range(x + 3, x + w - 2, 4):
        p.line([(k, y + 3), (k + 1, y + 1)], c[0])


def jar(p, x, y, w, h, body, hi, lid='#d9b070'):
    p.rect(x, y + 2, w, h - 2, INK); p.rect(x + 1, y, w - 2, 3, INK)
    p.rect(x + 1, y + 1, w - 2, 2, lid)
    p.rect(x + 1, y + 4, w - 2, h - 5, body); p.rect(x + 1, y + 4, 1, h - 5, hi)
    p.rect(x + 2, y + 4, w - 4, 1, '#f2dfa9')


def bottle(p, x, y, h, c, hi):
    p.rect(x + 1, y, 3, 4, INK); p.dot(x + 2, y + 1, '#f2dfa9'); p.dot(x + 2, y + 2, c)
    p.rect(x, y + 4, 5, h - 4, INK); p.rect(x + 1, y + 4, 3, h - 5, c); p.rect(x + 1, y + 5, 1, h - 7, hi)
    p.rect(x + 1, y + h - 6, 3, 3, '#fbeccb')


def shelves(p, x=92, y=64, w=62, h=48):
    p.rect(x - 1, y - 1, w + 2, h + 2, INK)
    p.rect(x, y, w, h, '#8d4a28'); p.rect(x, y, w, 1, '#b06430')
    p.rect(x + 2, y + 2, w - 4, h - 4, '#4a221b')
    # warm light on the back panel
    p.rect(x + 2, y + 2, w - 4, 9, '#8a4a22'); p.rect(x + 2, y + 25, w - 4, 8, '#7a3f20')
    for k in range(x + 2, x + w - 2, 2):
        p.dot(k, y + 11, '#8a4a22'); p.dot(k, y + 33, '#7a3f20')
    for sy in (y + 21, y + 43):
        p.rect(x, sy, w, 4, INK); p.rect(x + 1, sy, w - 2, 3, '#cf8440'); p.rect(x + 1, sy, w - 2, 1, '#efae62')
        p.rect(x + 1, sy + 2, w - 2, 1, '#8d4a28')
    # upper shelf: loaves stacked in a basket, bottles
    loaf(p, x + 4, y + 14, 19); loaf(p, x + 24, y + 14, 15, ('#42201a', '#5a2f22', '#8c543a', '#a2704c'))
    loaf(p, x + 12, y + 8, 18)
    bottle(p, x + 42, y + 7, 14, '#2f6446', '#5da06c'); bottle(p, x + 47, y + 6, 15, '#a93524', '#e8743c')
    bottle(p, x + 52, y + 8, 13, '#d99a2a', '#ffd970')
    # lower shelf: jars
    jar(p, x + 4, y + 31, 9, 12, '#728a2a', '#a9b848'); jar(p, x + 14, y + 33, 8, 10, '#b81c26', '#f0563a', '#fbf0dc')
    jar(p, x + 23, y + 31, 9, 12, '#e8a13a', '#ffd970', '#2f6d92'); jar(p, x + 33, y + 34, 8, 9, '#8a3379', '#dc8fc4')
    for k in range(3):                              # cups
        p.rect(x + 43, y + 40 - k * 3, 9, 3, INK); p.rect(x + 44, y + 40 - k * 3, 7, 2, '#fbeccb')
        p.rect(x + 49, y + 40 - k * 3, 2, 2, '#d6bfa0')
    p.rect(x + 54, y + 36, 5, 7, INK); p.rect(x + 55, y + 37, 3, 5, '#5b8ca6')


def chalkboard(p, x=162, y=60, w=50, h=51):
    p.rect(x + 11, y - 8, 1, 8, INK); p.rect(x + w - 12, y - 8, 1, 8, INK)
    p.rect(x - 1, y - 1, w + 2, h + 2, INK)
    p.rect(x, y, w, h, '#b06430'); p.rect(x, y, w, 1, '#e09a50'); p.rect(x + w - 1, y, 1, h, '#7d4020')
    p.rect(x + 3, y + 3, w - 6, h - 6, '#1c3a30'); p.rect(x + 3, y + 3, w - 6, 1, '#122620')
    for k in range(8):
        p.rect(x + 5 + (k * 17) % 34, y + 7 + (k * 11) % 36, 5, 1, '#24483c')
    chalk, yel, red = '#e9efd9', '#f5c95a', '#ef8f6a'
    p.text(x + 7, y + 3, 'TODAY', yel)
    # doodle sandwich
    dx, dy = x + 8, y + 15
    p.line([(dx + 2, dy), (dx + 13, dy)], chalk); p.line([(dx, dy + 2), (dx + 15, dy + 2)], chalk)
    p.dot(dx + 1, dy + 1, chalk); p.dot(dx + 14, dy + 1, chalk)
    for k in range(0, 16, 2):
        p.dot(dx + k, dy + 4, '#8fce5a'); p.dot(dx + k + 1, dy + 5, '#8fce5a')
    p.rect(dx + 1, dy + 7, 14, 1, red)
    p.line([(dx, dy + 9), (dx + 15, dy + 9)], chalk); p.line([(dx + 1, dy + 11), (dx + 14, dy + 11)], chalk)
    p.dot(dx, dy + 10, chalk); p.dot(dx + 15, dy + 10, chalk)
    p.text(x + 27, y + 14, '$5', chalk); p.text(x + 27, y + 21, 'UP!', yel)
    for k, (a, b) in enumerate([(22, 7), (17, 7), (25, 5)]):
        p.rect(x + 7, y + 32 + k * 4, a, 1, chalk if k != 1 else '#a9c3ae'); p.rect(x + w - 8 - b, y + 32 + k * 4, b, 1, yel)
    p.rect(x + 6, y + h - 3, 8, 1, '#fbf6ea')      # chalk stub


def sign(p, cx=112, y=41):
    s = 'SANDO SHOP'
    tw = int(p.d.textlength(s, font=JERSEY))
    w = tw + 16
    x = cx - w // 2
    for k in (x + 8, x + w - 9):
        for yy in range(35, y, 2):
            p.dot(k, yy, '#d9b070'); p.dot(k, yy + 1, '#8a6a34')
    p.rect(x + 1, y, w - 2, 20, INK); p.rect(x, y + 1, w, 18, INK)
    p.rect(x + 1, y + 1, w - 2, 18, '#fbeccb')
    p.rect(x + 1, y + 1, w - 2, 1, '#fffaf0'); p.rect(x + 1, y + 17, w - 2, 2, '#e0b878')
    p.rect(x + 3, y + 3, w - 6, 1, '#d9552e'); p.rect(x + 3, y + 15, w - 6, 1, '#d9552e')
    p.rect(x + 3, y + 3, 1, 13, '#d9552e'); p.rect(x + w - 4, y + 3, 1, 13, '#d9552e')
    p.text(x + 8, y - 1, s, '#4a1b17', JERSEY)


def lamp(p, x, y=52):
    p.rect(x, 35, 1, y - 35, INK)
    p.rect(x - 2, y, 5, 3, INK); p.rect(x - 1, y + 1, 3, 1, '#d9b070')
    p.poly([(x - 4, y + 3), (x + 4, y + 3), (x + 9, y + 10), (x - 9, y + 10)], INK)
    p.poly([(x - 3, y + 4), (x + 3, y + 4), (x + 7, y + 9), (x - 7, y + 9)], '#c2432a')
    p.line([(x - 3, y + 4), (x - 7, y + 9)], '#ef7a45'); p.line([(x - 2, y + 4), (x - 5, y + 9)], '#ef7a45')
    p.rect(x - 8, y + 10, 17, 1, INK)
    p.rect(x - 4, y + 10, 9, 2, '#ffd970'); p.rect(x - 3, y + 12, 7, 1, '#fff6d2')


def glow(im, spots):
    """Lamp light: brighten in two hard steps with a checkered edge, no soft gradients."""
    a = np.array(im).astype(float)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    lvl = np.zeros(a.shape[:2])
    for x, y, r in spots:
        d = np.hypot((xx - x) * .85, (yy - y)) / r
        chk = ((xx + yy) % 2) * .07
        lvl = np.maximum(lvl, np.where(d + chk < .5, 2, np.where(d + chk < 1, 1, 0)))
    for k, f in ((1, (1.14, 1.10, 1.02)), (2, (1.32, 1.24, 1.08))):
        m = lvl == k
        a[m, :3] = np.clip(a[m, :3] * np.array(f), 0, 255)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


def back_counter(p):
    """Low back bench behind the chef: toaster and coffee machine."""
    # coffee machine
    x, y = 134, 125
    p.rect(x, y, 34, 34, INK)
    p.rect(x + 1, y + 1, 32, 9, '#8f9aa0'); p.rect(x + 1, y + 1, 32, 2, '#c9d2d2'); p.rect(x + 1, y + 9, 32, 1, '#5d676e')
    p.rect(x + 4, y + 4, 4, 4, INK); p.rect(x + 5, y + 5, 2, 2, '#f5b73d')
    p.rect(x + 11, y + 5, 2, 2, '#e8432e'); p.rect(x + 15, y + 5, 2, 2, '#8fce5a')
    p.rect(x + 22, y + 4, 8, 3, '#3a4248')
    p.rect(x + 1, y + 10, 32, 15, '#3a4248'); p.rect(x + 1, y + 10, 4, 15, '#5d676e'); p.rect(x + 29, y + 10, 4, 15, '#2a3036')
    p.rect(x + 13, y + 10, 8, 4, INK); p.rect(x + 14, y + 10, 6, 3, '#c9d2d2'); p.rect(x + 20, y + 12, 5, 2, INK)
    p.rect(x + 1, y + 25, 32, 8, '#8f9aa0'); p.rect(x + 1, y + 25, 32, 1, '#c9d2d2'); p.rect(x + 1, y + 30, 32, 3, '#5d676e')
    # cup under the spout
    p.rect(x + 12, y + 17, 10, 8, INK); p.rect(x + 13, y + 18, 8, 6, '#fbeccb'); p.rect(x + 13, y + 18, 8, 1, '#6b3420')
    p.rect(x + 19, y + 19, 2, 5, '#d6bfa0'); p.rect(x + 22, y + 19, 2, 4, INK)
    # knives on a magnetic strip
    p.rect(98, 126, 30, 3, INK); p.rect(99, 127, 28, 1, '#8f9aa0')
    for kx, kl in ((101, 11), (108, 9), (115, 12), (122, 8)):
        p.rect(kx, 127, 4, kl + 1, INK); p.rect(kx + 1, 127, 2, kl, '#c9d2d2'); p.rect(kx + 1, 127, 1, kl, '#eef2ee')
        p.rect(kx, 127 + kl, 4, 6, INK); p.rect(kx + 1, 128 + kl, 2, 4, '#8d4a28')
    # recipe notes
    for nx, ny, c, d in ((178, 125, '#f5d66a', '#c99a2e'), (190, 128, '#f2dfa9', '#c9a86a'), (202, 124, '#ef9a86', '#b85c4a')):
        p.rect(nx, ny, 9, 10, '#153026'); p.rect(nx, ny, 8, 9, c); p.rect(nx, ny + 8, 8, 1, d)
        p.rect(nx + 3, ny - 1, 2, 2, '#e8432e')
        for k in range(2):
            p.rect(nx + 1, ny + 3 + k * 2, 5 - k * 2, 1, d)


def counter(p):
    y0, y1 = COUNTER_Y, 219
    p.rect(0, y0 - 1, W, y1 - y0 + 2, INK)
    p.rect(0, y0, W, y1 - y0, '#cf7f3a')
    # boards run left to right, getting deeper towards the viewer
    ys = [y0, y0 + 9, y0 + 20, y0 + 33, y0 + 47, y1]
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        base = ['#c67434', '#d08040', '#c87836', '#d68745', '#cd7d3b'][i]
        p.rect(0, a, W, b - a, base)
        p.rect(0, a, W, 1, '#e59c56'); p.rect(0, b - 1, W, 1, '#9c5426')
        for k in range(16):
            n = noise(np.float64(k), np.float64(i), 5)
            gx, gy = int(n * W), a + 2 + int(noise(np.float64(k), np.float64(i), 8) * max(b - a - 4, 1))
            p.rect(gx, gy, 6 + int(n * 40) % 15, 1, '#b2652c' if k % 3 else '#e09650')
        for jx in range((i * 67 + 31) % 97, W, 97):
            p.rect(jx, a, 1, b - a, '#9c5426'); p.rect(jx + 1, a + 1, 1, b - a - 2, '#e59c56')
    p.rect(0, y0, W, 2, '#8e4a22')                    # contact shadow at the back
    # front lip and panels
    p.rect(0, y1, W, 7, INK); p.rect(0, y1 + 1, W, 5, '#b2602b')
    p.rect(0, y1 + 1, W, 1, '#f0ac66'); p.rect(0, y1 + 4, W, 2, '#7d3d1e')
    p.rect(0, y1 + 7, W, H - y1 - 7, '#3a1a18')
    for x in range(-8, W, 27):
        p.rect(x, y1 + 9, 24, 30, '#5a2a1e'); p.rect(x, y1 + 9, 24, 1, '#7d3d22'); p.rect(x + 23, y1 + 9, 1, 30, '#45201b')


def props(p):
    # napkin box
    x, y = 13, 172
    p.rect(x, y + 4, 20, 15, INK); p.rect(x + 1, y + 5, 18, 13, '#c2432a'); p.rect(x + 1, y + 5, 18, 2, '#ef7a45')
    p.rect(x + 1, y + 15, 18, 3, '#8c2a20')
    p.poly([(x + 4, y + 5), (x + 7, y - 2), (x + 11, y + 1), (x + 15, y - 1), (x + 16, y + 5)], INK)
    p.poly([(x + 5, y + 5), (x + 8, y), (x + 11, y + 3), (x + 14, y + 1), (x + 15, y + 5)], '#fffaf0')
    p.rect(x + 5, y + 9, 10, 4, '#fbeccb'); p.rect(x + 7, y + 10, 6, 2, '#c2432a')
    p.rect(186, 171, 22, 2, '#9c5426')               # under the cat
    # shadow on counter
    p.rect(x + 1, y + 19, 21, 2, '#9c5426')


def board():
    """Chopping board, same projection as the bread."""
    r = ramp('#8a5426', '#b07a3c', '#d3a05a', '#eec482', '#f8dca4')
    t, b, sd = slab(-7, -7, 47, 47, 4, -3, 0)

    def paint(x, y, z, top_, tone):
        g = noise(np.floor(y / 1.7), np.floor(x / 13), 3)
        groove = np.abs(sd(x, y) + 3) < .7
        shade = (np.maximum(np.abs(x - 22), np.abs(y - 21)) < 21.5) & top_     # the sandwich's shadow
        tn = np.where(top_, np.where(g > .8, .62, np.where(g < .1, .95, .78)), np.where(y > x, .42, .22))
        tn = np.where(shade, tn - .36, tn)
        return np.where(groove & top_, .42, tn), np.zeros(len(x), int)
    top = render([Piece(t, b, r, paint)], zmax=1, zmin=-4, w=116, h=72, cx=56, by=11)
    out = Image.new('RGBA', top.size)                   # hard shadow on the counter, offset down-right
    solid = Image.new('RGBA', top.size, c4('#8e4a22'))
    out.paste(solid, (3, 3), top.getchannel('A'))
    out.alpha_composite(top)
    return out


def bell(pressed=False):
    p = Px(18, 14)
    o = 1 if pressed else 0
    p.rect(3, 10, 12, 3, '#6b3420'); p.rect(3, 10, 12, 1, '#b06430')
    p.ell(3, 3, 12, 13, '#e0a02e'); p.rect(0, 10, 18, 4, (0, 0, 0, 0)); p.rect(2, 10, 14, 3, '#6b3420'); p.rect(2, 10, 14, 1, '#b06430')
    p.rect(5, 5, 2, 3, '#fff0a0'); p.rect(12, 5, 2, 4, '#b06f16'); p.rect(4, 9, 10, 1, '#b06f16')
    p.rect(8, 1 + o, 2, 2, '#fbeccb')
    p.outline()
    return p.im


CAT = [
    "....k......k......",
    "...kok....kok.....",
    "...kook..kook.....",
    "...koookkooook....",
    "..kooooooooooOk...",
    "..kooooooooooOk...",
    "..kooEooooEooOk...",
    "..kooEooooEooOk...",
    "..kopooNNoopoOk...",
    "..kwwwwmmwwwwOk...",
    "...kwwwwwwwwOk....",
    "....kkwwwwkk......",
    "...kowwwwwwOk.....",
    "..kooowwwwooOk....",
    "..koooowwoooOOk...",
    ".kooooowwooooOk...",
    ".kooooowwooooOOk..",
    ".kooooowwoooooOk..",
    ".koooooooooooOOk..",
    ".kooOkooooOkoOOk..",
    ".kwwkkwwwwkkwwOk..",
    "..kkkkkkkkkkkkk...",
]


def cat(frame):
    """0 idle, 1 blink, 2 tail flick"""
    p = Px(28, 24)
    k = {'k': INK, 'o': '#e8903c', 'O': '#b8602a', 'w': '#fbeccb', 'E': INK, 'N': '#c2432a', 'm': '#8c4a3a', 'p': '#f0a08a'}
    tail = {0: [(17, 18), (21, 18), (22, 15), (22, 12)], 1: [(17, 18), (21, 18), (22, 15), (22, 12)], 2: [(17, 18), (21, 17), (24, 14), (24, 10)]}[frame]
    p.line(tail, '#e8903c', 3)
    p.outline()
    p.map(0, 1, CAT, k)
    for y in (5, 7):                                   # tabby stripes
        p.rect(7, y - 1, 1, 2, '#b8602a')
    p.rect(9, 4, 1, 2, '#b8602a')
    for y in (15, 17):
        p.rect(2, y + 1, 3, 1, '#b8602a'); p.rect(11, y + 1, 2, 1, '#b8602a')
    if frame == 1:
        p.rect(5, 7, 1, 1, '#e8903c'); p.rect(10, 7, 1, 1, '#e8903c')
        p.rect(4, 8, 3, 1, INK); p.rect(9, 8, 3, 1, INK)
    p.dot(tail[-1][0], tail[-1][1] - 1, '#fbeccb')
    return p.im


BULB_X = [4, 20, 36, 52, 68, 84, 100, 116, 132, 148, 164, 180, 196, 212]


def bulbs(frame):
    """String lights along the beam; two frames that alternate."""
    p = Px(W, 14)
    prev = None
    for i in range(W):
        sag = int(round(3 * np.sin((i % 32) / 32 * np.pi)))
        p.dot(i, 1 + sag, INK)
    cols = ['#ffd970', '#ef7a45', '#8fce5a', '#7cc3dc']
    dim = ['#a8782e', '#8c3a24', '#47752a', '#3d6f8c']
    for i, x in enumerate(BULB_X):
        sag = int(round(3 * np.sin((x % 32) / 32 * np.pi)))
        on = (i + frame) % 2 == 0
        c = cols[i % 4] if on else dim[i % 4]
        p.rect(x - 1, 2 + sag, 3, 1, INK); p.rect(x - 2, 3 + sag, 5, 3, INK); p.rect(x - 1, 6 + sag, 3, 1, INK)
        p.rect(x - 1, 3 + sag, 3, 3, c)
        if on:
            p.dot(x - 1, 3 + sag, '#fffaf0')
    p.rect(66, 7, 92, 7, (0, 0, 0, 0))               # the shop sign hangs in front
    return p.im


LOFT = 44               # extra rows of ceiling for tall phones


def loft():
    p = Px(W, LOFT, '#1b0c0d')
    for y in range(-5, LOFT, 7):
        p.rect(0, y, W, 6, '#2a1416')
        for x in range((y * 13) % 41, W, 57):
            p.rect(x, y, 1, 6, '#1b0c0d'); p.rect(x + 9, y + 2, 7, 1, '#341a18')
    for x in (20, 112, 204):
        p.rect(x - 5, 0, 10, LOFT, '#1b0c0d'); p.rect(x - 4, 0, 8, LOFT, '#4a221b')
        p.rect(x - 4, 0, 2, LOFT, '#6b3420'); p.rect(x + 3, 0, 1, LOFT, '#321615')
    return p.im


def backdrop():
    """Everything that never moves, with the loft on top."""
    im = Image.new('RGBA', (W, H + LOFT))
    im.paste(loft(), (0, 0))
    im.paste(shop(), (0, LOFT))
    return im


def shop():
    p = Px(W, H, '#24110f')
    ceiling(p); bricks(p); wainscot(p); window(p); shelves(p); chalkboard(p); back_counter(p)
    im = glow(p.im, [(48, 66, 46), (190, 62, 40), (123, 72, 34)])
    q = Px(W, H)
    q.paste(im)
    counter(q); props(q)
    sign(q)
    lamp(q, 48, 46); lamp(q, 186, 42)
    return q.im
