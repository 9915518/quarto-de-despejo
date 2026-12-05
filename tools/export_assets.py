#!/usr/bin/env python3
"""Exporta os sprites, tiles, cenários e ícones gerados por código para assets/ (PNG).
Serve para consulta e edição; o jogo não depende desses arquivos.  Uso: python3 tools/export_assets.py"""
import os
import sys

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import pygame  # noqa: E402
import art  # noqa: E402
from levels import THEMES  # noqa: E402

pygame.display.init()
pygame.display.set_mode((1, 1))


def save(surf, *path):
    p = os.path.join(ROOT, 'assets', *path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    pygame.image.save(surf, p)


for name, frames in art.build_carolina().items():
    for i, f in enumerate(frames):
        save(f, 'sprites', 'carolina_%s_%d.png' % (name, i))
for name, frames in art.build_rat().items():
    for i, f in enumerate(frames):
        save(f, 'sprites', 'rato_%s_%d.png' % (name, i))
for k, v in art.make_ui().items():
    for i, f in enumerate(v if isinstance(v, list) else [v]):
        save(f, 'ui', '%s_%d.png' % (k, i))
for idx, th in THEMES.items():
    t = art.make_tiles(th, idx)
    for i, f in enumerate(t['top']):
        save(f, 'tiles', 'fase%d_terra_topo_%d.png' % (idx, i))
    save(t['plank'], 'tiles', 'fase%d_tabua.png' % idx)
    save(t['crate'], 'tiles', 'fase%d_caixote.png' % idx)
    save(art.make_sky(th), 'backgrounds', 'fase%d_ceu.png' % idx)
    save(art.make_far(th, 960, th['seed']), 'backgrounds', 'fase%d_longe.png' % idx)
    save(art.make_near(th, 960, th['seed'] + 5), 'backgrounds', 'fase%d_perto.png' % idx)
print('Assets exportados para', os.path.join(ROOT, 'assets'))
