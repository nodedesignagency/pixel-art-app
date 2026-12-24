"""The shopkeeper, split into parts so the app can pose and bob them."""
import numpy as np
from iso import INK
from px import Px, c4, mask_shade

W, H = 88, 96
SKIN = ['#a2502f', '#cd7a4c', '#eda470', '#fbc592', '#ffdcb4']
SHIRT = ['#a88a78', '#d3bda2', '#f1e2c8', '#fff8ea']
RED = ['#6f1a1c', '#9c2a22', '#c8402c', '#e2603c']
HAIR = ['#2a1416', '#4a261c', '#6f3d26', '#96592f']
CX = 38
COUNTER = 80          # row where the counter hides the body


def grid(p):
    yy, xx = np.mgrid[0:p.h, 0:p.w]
    return xx, yy


def ell(xx, yy, cx, cy, rx, ry, n=2.0):
    return (np.abs((xx - cx) / rx) ** n + np.abs((yy - cy) / ry) ** n) <= 1


def body():
    p = Px(W, H)
    xx, yy = grid(p)
    # shirt: sloped shoulders into a barrel chest
    m = ell(xx, yy, CX, 68, 26.5, 27, 2.6) & (yy > 44)
    mask_shade(p, m, SHIRT, CX - 2, 66, 30, 34, bias=.12)
    for x in range(CX - 24, CX + 26, 5):               # pinstripes
        for y in range(46, H):
            if m[y, x]:
                p.dot(x, y, '#e08a6a' if x < CX + 14 else '#b8644c')
    # apron bib and straps
    p.poly([(CX - 14, 56), (CX + 14, 56), (CX + 20, 95), (CX - 20, 95)], RED[2])
    p.poly([(CX + 8, 56), (CX + 14, 56), (CX + 20, 95), (CX + 11, 95)], RED[1])
    p.rect(CX - 14, 56, 28, 2, RED[3])
    p.line([(CX - 13, 56), (CX - 9, 44)], RED[1], 3)
    p.line([(CX + 13, 56), (CX + 9, 44)], RED[0], 3)
    p.line([(CX - 13, 55), (CX - 9, 44)], RED[3], 1)
    p.rect(CX - 12, 56, 2, 2, '#ffd970'); p.rect(CX + 11, 56, 2, 2, '#f5b73d')
    # little sandwich badge
    p.rect(CX - 5, 66, 11, 9, INK); p.rect(CX - 4, 67, 9, 2, '#efb56a'); p.rect(CX - 4, 69, 9, 1, '#8fce5a')
    p.rect(CX - 4, 70, 9, 1, '#fbeccb'); p.rect(CX - 4, 71, 9, 1, '#e8432e'); p.rect(CX - 4, 72, 9, 2, '#cf8440')
    p.outline()
    # neckerchief sits over the shirt
    q = Px(W, H)
    q.poly([(CX - 12, 43), (CX + 12, 43), (CX + 9, 48), (CX + 1, 54), (CX - 9, 48)], '#f5b73d')
    q.poly([(CX + 2, 45), (CX + 12, 43), (CX + 9, 48), (CX + 1, 54)], '#d08c22')
    q.line([(CX - 11, 43), (CX - 6, 47)], '#ffe28a')
    q.rect(CX - 1, 48, 4, 3, '#e09a28')
    q.outline()
    p.paste(q)
    p.rect(0, COUNTER, W, H - COUNTER, (0, 0, 0, 0))
    return p.im


def head():
    """Face without eyes, so blinking is just a swap."""
    p = Px(W, H)
    xx, yy = grid(p)
    # ears
    for ex in (CX - 16, CX + 16):
        m = ell(xx, yy, ex, 27, 3.6, 4.6)
        mask_shade(p, m, SKIN, ex, 27, 5, 7, bias=.05 if ex < CX else -.15)
        p.rect(ex - (0 if ex < CX else 1), 26, 2, 3, SKIN[1])
    # sideburns / back of the hair
    p.rect(CX - 16, 14, 5, 9, HAIR[1]); p.rect(CX + 12, 14, 5, 9, HAIR[0])
    p.rect(CX - 16, 14, 1, 7, HAIR[2])
    # face: wide jaw
    m = ell(xx, yy, CX, 27, 15.2, 16.6, 2.7) & (yy > 11)
    mask_shade(p, m, SKIN, CX - 1, 24, 19, 23, bias=.20)
    p.outline()
    # shadow under the cap
    for x in range(CX - 13, CX + 14):
        p.dot(x, 14, SKIN[1]); p.dot(x, 15, SKIN[2])
    p.rect(CX - 13, 14, 2, 7, HAIR[1]); p.rect(CX + 12, 14, 2, 7, HAIR[0])
    # cheeks
    p.rect(CX - 11, 29, 5, 2, '#f08a68'); p.rect(CX - 10, 28, 3, 1, '#f49a74')
    p.rect(CX + 9, 29, 4, 2, '#df7656'); p.rect(CX + 9, 28, 3, 1, '#e88a64')
    # nose
    f = 1                                              # looking a touch to the right, at the food
    q = Px(W, H)
    m = ell(xx, yy, CX + f + .5, 28.5, 4.2, 3.6)
    mask_shade(q, m, ['#cd7a4c', '#f0a070', '#fbb98a', '#ffdcb4'], CX + f, 28, 5, 5, bias=.12)
    p.paste(q)
    p.rect(CX + f - 2, 32, 6, 1, SKIN[0])
    # moustache
    q = Px(W, H)
    mus = [
        "......hhhh....hhhh......",
        "...hhHHHHHhhhhHHHHhh....",
        "..hHHhhhhhhhhhhhhhhhhh..",
        "hhHhhhhhhhhhhhhhhhhhhdhd",
        "hhhhhhhhhhd..dhhhhhhhddd",
        ".ddhhhhdd......ddhhhhdd.",
        "...ddd............ddd...",
    ]
    q.map(CX + f - 11, 31, mus, {'h': HAIR[1], 'H': HAIR[3], 'd': HAIR[0]})
    p.paste(q)
    # mouth
    p.rect(CX + f - 2, 37, 5, 1, '#8c2a20'); p.rect(CX + f - 1, 38, 3, 1, '#e8735a')
    # paper cap, tipped to one side
    c = Px(W, H)
    c.poly([(CX - 17, 14), (CX - 13, 3), (CX + 9, 0), (CX + 17, 13)], '#f6ead2')
    c.poly([(CX + 4, 1), (CX + 9, 0), (CX + 17, 13), (CX + 8, 13)], '#d3bda2')
    c.poly([(CX - 13, 4), (CX - 9, 3), (CX - 12, 12), (CX - 16, 12)], '#ffffff')
    c.line([(CX - 13, 3), (CX + 9, 0)], '#ffffff')
    c.poly([(CX - 17, 15), (CX - 16, 10), (CX + 15, 9), (CX + 17, 14)], RED[2])
    c.poly([(CX + 8, 9), (CX + 15, 9), (CX + 17, 14), (CX + 9, 14)], RED[1])
    c.line([(CX - 16, 10), (CX + 14, 9)], RED[3])
    c.outline()
    p.paste(c)
    return p.im


def eyes(kind):
    p = Px(W, H)
    f = 1
    L, R = CX + f - 8, CX + f + 6
    brow = 18 if kind != 'happy' else 17
    for x, w in ((L - 2, 6), (R - 1, 6)):
        p.rect(x, brow, w, 2, HAIR[0]); p.rect(x + 1, brow, w - 3, 1, HAIR[2])
    if kind == 'open':
        for x in (L, R):
            p.rect(x, 22, 3, 5, INK); p.rect(x, 22, 1, 2, '#ffffff'); p.dot(x + 2, 26, '#6f3d26')
    elif kind == 'look':                                # glancing at the sandwich
        for x in (L, R):
            p.rect(x + 1, 22, 3, 5, INK); p.rect(x + 3, 22, 1, 2, '#ffffff'); p.dot(x + 1, 26, '#6f3d26')
    elif kind == 'closed':
        for x in (L, R):
            p.rect(x - 1, 25, 5, 1, INK)
    elif kind == 'happy':
        for x in (L, R):
            p.rect(x, 22, 3, 1, INK); p.dot(x - 1, 23, INK); p.dot(x + 3, 23, INK); p.dot(x - 1, 24, INK); p.dot(x + 3, 24, INK)
    return p.im


def mouth_open():
    p = Px(W, H)
    x = CX + 1
    p.rect(x - 4, 36, 9, 4, INK); p.rect(x - 3, 40, 7, 1, INK)
    p.rect(x - 3, 37, 7, 2, '#8c2a20'); p.rect(x - 3, 36, 7, 1, '#fff8ea'); p.rect(x - 2, 39, 5, 1, '#ef7a5e')
    return p.im


def limb(p, pts, r0, r1, ramp, bias=.1):
    """Tapered tube through pts, lit from the upper left."""
    xx, yy = grid(p)
    a = np.zeros((p.h, p.w), bool)
    best = np.full((p.h, p.w), 1e9)
    nx = np.zeros((p.h, p.w)); ny = np.zeros((p.h, p.w))
    n = len(pts) - 1
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        vx, vy = bx - ax, by - ay
        t = np.clip(((xx - ax) * vx + (yy - ay) * vy) / (vx * vx + vy * vy), 0, 1)
        r = r0 + (r1 - r0) * (i + t) / n
        dx, dy = xx - ax - t * vx, yy - ay - t * vy
        d = np.hypot(dx, dy) / r
        k = d < best
        nx = np.where(k, dx / r, nx); ny = np.where(k, dy / r, ny); best = np.minimum(best, d)
    a = best <= 1
    tone = .5 + .5 * (nx * -.5 + ny * -.7) + bias
    idx = np.clip(np.floor(tone * len(ramp)), 0, len(ramp) - 1).astype(int)
    arr = np.array(p.im)
    arr[a] = np.array([c4(c) for c in ramp], np.uint8)[idx[a]]
    from PIL import Image, ImageDraw
    p.im = Image.fromarray(arr, 'RGBA'); p.d = ImageDraw.Draw(p.im); p.d.fontmode = '1'


def fingers(p, x, y, flip=False):
    """Knuckle lines on a resting hand."""
    for k in range(3):
        p.rect(x + (k * 3), y, 1, 3, SKIN[1])


def arm(side, pose):
    p = Px(W, H)
    s = -1 if side == 'left' else 1
    sh = (CX + s * 20, 56)
    dark = -.12 if s > 0 else .08
    if pose == 'rest':
        limb(p, [(CX + s * 25, 70), (CX + s * 24, 80), (CX + s * 15, 85)], 5, 4.2, SKIN, .14 + dark)
        limb(p, [(CX + s * 15, 86), (CX + s * 9, 87)], 5.2, 4.2, SKIN, .16 + dark)
        p.outline()
        fingers(p, CX + s * 9 - 3 + (0 if s > 0 else -2), 87)
        limb2 = Px(W, H)
        limb(limb2, [sh, (CX + s * 25, 69)], 7.5, 7, SHIRT, .12 + dark)
        limb2.outline()
    elif pose == 'toss':
        limb(p, [(CX + 30, 59), (CX + 37, 49)], 4.8, 4.0, SKIN, .1)
        hand = [
            "...s..s......",
            "..SLsSLs.....",
            "..SLsSLsSs...",
            "..SLsSLsSLs..",
            "..SLLSLLSLs..",
            "s.SLLLLLLLs..",
            "SLsLLLLLLLd..",
            ".SLLLLLLLsd..",
            "..SLLLLLsd...",
            "...SLLLsd....",
            "...SLLsd.....",
        ]
        p.map(CX + 32, 36, hand, {'S': SKIN[3], 'L': SKIN[4], 's': SKIN[2], 'd': SKIN[1]})
        p.outline()
        limb2 = Px(W, H)
        limb(limb2, [sh, (CX + 29, 59)], 7.5, 6.6, SHIRT, 0)
        limb2.outline()
    else:                                               # cheer: thumb up beside the face
        limb(p, [(CX + s * 28, 62), (CX + s * 29, 47)], 4.8, 4.2, SKIN, .12 + dark)
        limb(p, [(CX + s * 29, 42), (CX + s * 27, 42)], 5.2, 5.0, SKIN, .16 + dark)
        p.line([(CX + s * 27, 38), (CX + s * 27, 32)], SKIN[3], 3)
        p.outline()
        for k in range(3):
            p.rect(CX + s * 28 - 2, 40 + k * 2, 4, 1, SKIN[1])
        limb2 = Px(W, H)
        limb(limb2, [sh, (CX + s * 27, 63)], 7.5, 6.8, SHIRT, .1 + dark)
        limb2.outline()
    if pose == 'rest':                                  # soft shadow where the hand meets the wood
        sx = CX + s * 12 - 9
        p.rect(sx, 92, 18, 1, '#8e4a22')
    # rolled cuff
    p.paste(limb2)
    return p.im


def parts():
    return {
        'chef_body': body(), 'chef_head': head(),
        'chef_eyes_open': eyes('open'), 'chef_eyes_look': eyes('look'),
        'chef_eyes_closed': eyes('closed'), 'chef_eyes_happy': eyes('happy'), 'chef_mouth_open': mouth_open(),
        'chef_arm_left_rest': arm('left', 'rest'), 'chef_arm_right_rest': arm('right', 'rest'),
        'chef_arm_right_toss': arm('right', 'toss'), 'chef_arm_right_cheer': arm('right', 'cheer'),
    }
