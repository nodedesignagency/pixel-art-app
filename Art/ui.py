"""Small interface sprites: tab glyphs, buttons, cocktail pick, crumbs."""
import numpy as np
from iso import INK
from px import Px

K = {'k': INK, 'w': '#fffaf0', 'c': '#fbeccb', 't': '#d9b070', 'b': '#a9551f', 'B': '#cf8240', 'y': '#fdbb38',
     'Y': '#ffe694', 'o': '#d8760f', 'g': '#4fa52c', 'G': '#b4e35a', 'd': '#2f7a28', 'r': '#c8402c', 'R': '#f0563a',
     'p': '#e87f82', 'P': '#fcc3b8', 'm': '#a03a4a', 'n': '#6b2f1a', 's': '#8f9aa0', 'S': '#c9d2d2'}


def sprite(rows):
    p = Px(max(map(len, rows)), len(rows))
    p.map(0, 0, rows, K)
    return p.im


TABS = {
    'tab_bread': [
        "..kkkkkkkkk..",
        ".kBBBBBBBBnk.",
        "kBccccccccBnk",
        "kBcwwwwccccnk",
        ".kBcwwcccBnk.",
        ".kBccccctBnk.",
        ".kBcwccccBnk.",
        ".kBccccccBnk.",
        ".kBctccccBnk.",
        ".kbbbbbbbbnk.",
        "..kkkkkkkkk..",
    ],
    'tab_main': [
        ".....kkkkk...",
        "...kkPPPPpk..",
        "..kPPPPpppmk.",
        ".kPPwwPpppmk.",
        ".kPwccwpppmk.",
        ".kPwccwppmmk.",
        ".kpPwwppmmk..",
        ".kpppppmmk...",
        "kkkpmmmkk....",
        "kwwkkkk......",
        ".kk..........",
    ],
    'tab_cheese': [
        "..........kk.",
        "........kkYk.",
        "......kkYYYk.",
        "....kkYYYoYk.",
        "..kkYYYYYYYk.",
        ".kYYYYYYYYYk.",
        ".kkkkkkkkkkk.",
        ".kyyyoyyyyyk.",
        ".kyyyyyyooyk.",
        ".kooooooooo.k"[:12] + ".",
        "..kkkkkkkkk..",
    ],
    'tab_veg': [
        ".......kkkk..",
        ".....kkGGGgk.",
        "...kkGGGgGgk.",
        "..kGGgGGgGgk.",
        ".kGGGGggGggk.",
        ".kGgGgGgggdk.",
        ".kGGgGgggdk..",
        ".kGgGgggdk...",
        ".kkgggddk....",
        "kckkkkkk.....",
        "kk...........",
    ],
    'tab_sauce': [
        ".....kkk.....",
        ".....kwk.....",
        "....kkwkk....",
        "...kRRRrrk...",
        "...kRRRrrk...",
        "..kRRRRRrrk..",
        "..kcccccttk..",
        "..kccrrcttk..",
        "..kcccccttk..",
        "..kRRRRRrrk..",
        "...kkkkkkk...",
    ],
}
COIN = ["..kkk..", ".kYYyk.", "kYyyyok", "kYyoyok", "kYyoyok", "kYyoyok", "kYyyyok", ".kyook.", "..kkk.."]
TRASH = [
    "....kkk....",
    ".kkkkkkkkk.",
    "kSSSSSSSssk",
    ".kkkkkkkkk.",
    ".kSkSkSksk.",
    ".kSkSkSksk.",
    ".kSkSkSksk.",
    ".kSkSkSksk.",
    ".kSkSkSksk.",
    ".kSSSSSssk.",
    "..kkkkkkk..",
]
CHECK = [".......kk", "......kwk", "kk...kwwk", "kwk.kwwk.", "kwwkwwk..", ".kwwwk...", "..kwk....", "...k....."]


def pick():
    """Olive on a cocktail stick, planted in the top slice."""
    p = Px(16, 30)
    p.rect(7, 2, 2, 27, '#efca92'); p.rect(8, 2, 1, 27, '#b2602b')
    p.ell(3, 8, 10, 10, '#728a2a'); p.ell(4, 8, 7, 7, '#a9b848'); p.rect(5, 10, 2, 2, '#e4ee90')
    p.rect(9, 12, 3, 3, '#c8402c'); p.rect(9, 12, 1, 1, '#f0563a')
    p.rect(7, 1, 2, 2, '#e2603c')
    p.outline()
    p.rect(6, 28, 4, 2, (0, 0, 0, 0))
    return p.im


def crumbs(frame):
    """Three-frame puff when something lands. Drawn wide so it brackets the stack."""
    p = Px(120, 20)
    rise = [10, 5, 3][frame]
    spread = [0, 5, 9][frame]
    size = [3, 2, 1][frame]
    cols = ['#fff8ea', '#f9e4bd', '#efca92']
    for i, (x, y) in enumerate([(14, 4), (8, 8), (20, 9), (106, 4), (112, 8), (100, 9)]):
        d = -spread if x < 60 else spread
        p.rect(x + d, y + rise - (4 if i % 3 == 0 else 0), size, size, cols[i % 3])
    return p.im


def sprites():
    return {**{k: sprite(v) for k, v in TABS.items()}, 'coin': sprite(COIN), 'trash': sprite(TRASH), 
            'check': sprite(CHECK), 'pick': pick(), **{f'crumbs_{i}': crumbs(i) for i in range(3)}}
