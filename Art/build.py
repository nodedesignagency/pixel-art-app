"""Draws every sprite and writes it into the app's asset catalog.

    python3 Art/build.py

Needs only Pillow and numpy. Sprites are stored at 1x: one image pixel is one art pixel.
"""
import json
import os
import shutil
from multiprocessing import Pool
from PIL import Image
import chef
import icons
import iso
import layers
import scene
import ui
from px import HERE, c4

OUT = os.path.join(HERE, '..', 'SandoShop', 'Assets.xcassets')
INFO = {'info': {'author': 'xcode', 'version': 1}}


def layer(key):
    if key.startswith('top_'):
        pieces = layers.bread(key[4:], top_slice=True)[0]
    elif key in layers.BREADS:
        pieces = layers.bread(key)[0]
    else:
        pieces = layers.LAYERS[key]()[0]
    return iso.render(pieces)


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        json.dump(obj, f, indent=2)
        f.write('\n')


def save(group, name, im):
    d = os.path.join(OUT, group, f'{name}.imageset')
    dump(os.path.join(d, 'Contents.json'),
         {'images': [{'filename': f'{name}.png', 'idiom': 'universal', 'scale': '1x'}], **INFO})
    im.save(os.path.join(d, f'{name}.png'), optimize=True)


def app_icon(ims):
    """A finished sandwich on the shop's red, at a whole-number scale."""
    art = Image.new('RGBA', (128, 128), c4('#c8402c'))
    for y in range(0, 128, 16):                         # awning-style checks
        for x in range((y // 16 % 2) * 16, 128, 32):
            art.paste(c4('#b83726'), (x, y, x + 16, y + 16))
    z = 0
    for k in ('sourdough', 'lettuce', 'tomato', 'cheddar', 'ham', 'top_sourdough'):
        art.alpha_composite(ims[k], (8, max(22 - z, 0)), (0, max(z - 22, 0)))
        z += LIFT.get(k, 0)
    return art.resize((1024, 1024), Image.NEAREST).convert('RGB')


LIFT = {k: layers.BREAD_THICK for k in layers.BREADS}
LIFT.update({k: f()[1] for k, f in layers.LAYERS.items()})


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    dump(os.path.join(OUT, 'Contents.json'), INFO)
    names = list(layers.BREADS) + [f'top_{b}' for b in layers.BREADS] + list(layers.LAYERS)
    with Pool() as pool:
        ims = dict(zip(names, pool.map(layer, names)))
        ics = dict(zip(icons.ALL, pool.map(icons.icon, icons.ALL)))
    for k, im in ims.items():
        save('Layers', f'layer_{k}', im)
    for k, im in ics.items():
        save('Icons', f'icon_{k}', im)
    for k, im in chef.parts().items():
        save('Shop', k, im)
    save('Shop', 'shop', scene.backdrop())
    save('Shop', 'board', scene.board())
    for i in range(2):
        save('Shop', f'bulbs_{i}', scene.bulbs(i))
        save('Shop', f'bell_{i}', scene.bell(bool(i)))
    for i in range(3):
        save('Shop', f'cat_{i}', scene.cat(i))
    for k, im in ui.sprites().items():
        save('UI', k, im)
    icon_dir = os.path.join(OUT, 'AppIcon.appiconset')
    dump(os.path.join(icon_dir, 'Contents.json'),
         {'images': [{'filename': 'icon.png', 'idiom': 'universal', 'platform': 'ios', 'size': '1024x1024'}], **INFO})
    app_icon(ims).save(os.path.join(icon_dir, 'icon.png'), optimize=True)
    print('lift per layer:', LIFT)


if __name__ == '__main__':
    main()
