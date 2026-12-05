#!/usr/bin/env python3
"""Verificador das fases (Python puro, sem pygame).

Simula a MESMA física usada no jogo (physics.py) e faz uma busca em largura por
todos os lugares onde a personagem consegue ficar de pé, testando andar, cair e
pular (saltos curtos e longos, com e sem corrida). Depois confere se todos os
coletáveis, a página do diário, os checkpoints e a saída são alcançáveis.

A simulação usa uma física ~8% PIOR que a real (pulo mais baixo e personagem
mais lenta), para garantir folga: se passa aqui, passa com margem no jogo.

Uso:  python3 tools/verify_levels.py [--ascii] [--exact] [fases...]
"""
import os
import sys
import collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import settings            # noqa: E402
import physics             # noqa: E402
from levels import Level   # noqa: E402

TILE = settings.TILE


def degrade(on):
    f = 0.92 if on else 1.0
    physics.JUMP_V = settings.JUMP_V * (0.93 if on else 1.0)
    physics.JUMP_CUT = settings.JUMP_CUT
    physics.MAX_SPEED = settings.MAX_SPEED * f


def overlap(a, b):
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]


class Targets:
    """Alvos (itens, página, saída...) com busca espacial simples."""

    def __init__(self):
        self.t = []
        self.hit = []
        self.cells = collections.defaultdict(list)

    def add(self, rect, label):
        i = len(self.t)
        self.t.append((rect, label))
        self.hit.append(False)
        x, y, w, h = rect
        for cx in range(int(x // 32), int((x + w) // 32) + 1):
            for cy in range(int(y // 32), int((y + h) // 32) + 1):
                self.cells[(cx, cy)].append(i)

    def touch(self, body_rect):
        x, y, w, h = body_rect
        for cx in range(int(x // 32), int((x + w) // 32) + 1):
            for cy in range(int(y // 32), int((y + h) // 32) + 1):
                for i in self.cells.get((cx, cy), ()):
                    if not self.hit[i] and overlap(body_rect, self.t[i][0]):
                        self.hit[i] = True


def new_body(x, y, vx=0.0, facing=1):
    b = physics.Body(x, y)
    b.on_ground = True
    b.coyote = settings.COYOTE
    b.vx = vx
    b.facing = facing
    return b


def explore(lv, targets, start, label=''):
    seen = set()
    queue = collections.deque()

    def key(x, y):
        return (int(x // 6), int(round(y)))

    def push(x, y, exact=False):
        k = ('e', int(round(x)), int(round(y))) if exact else key(x, y)
        if k in seen:
            return
        seen.add(k)
        queue.append((x, y))

    push(*start)

    def walk(x, y, d):
        b = new_body(x, y, 0.0, d)
        stuck = 0
        last = None
        for f in range(400):
            ox = b.x
            b.step(lv, d < 0, d > 0, False, False)
            targets.touch(b.rect)
            if b.y > lv.H * TILE + 40:
                return
            if b.on_ground:
                push(b.x, b.y)
                last = (b.x, b.y)
            else:
                if last:
                    push(last[0], last[1], exact=True)
                    last = None
                # caiu da borda: acompanha a queda até pousar
                for _ in range(200):
                    b.step(lv, d < 0, d > 0, False, False)
                    targets.touch(b.rect)
                    if b.on_ground:
                        push(b.x, b.y)
                        break
                    if b.y > lv.H * TILE + 40:
                        break
                return
            if abs(b.x - ox) < 0.01:
                stuck += 1
                if stuck > 2:
                    push(b.x, b.y, exact=True)
                    return
            else:
                stuck = 0
        if last:
            push(last[0], last[1], exact=True)

    def jump(x, y, d, hold, vx0):
        b = new_body(x, y, vx0, d if d else 1)
        for f in range(220):
            b.step(lv, d < 0, d > 0, f == 0, f < hold)
            targets.touch(b.rect)
            if b.y > lv.H * TILE + 40:
                return
            if f > 3 and b.on_ground:
                push(b.x, b.y)
                return

    n = 0
    while queue:
        x, y = queue.popleft()
        n += 1
        walk(x, y, -1)
        walk(x, y, 1)
        for d in (-1, 0, 1):
            for hold in (99, 9):
                for vx0 in ((0.0,) if d == 0 else (0.0, d * physics.MAX_SPEED)):
                    jump(x, y, d, hold, vx0)
    return n


def static_checks(lv):
    errs = []
    W = lv.W
    # saltos e degraus
    prev = None
    run_pits = 0
    for c in range(W):
        s = lv.surfaces[c]
        if s is None:
            run_pits += 1
            if run_pits > 3:
                errs.append(f'vala larga demais perto da coluna {c}')
        else:
            run_pits = 0
            if prev is not None and prev - s > 2:
                errs.append(f'degrau de {prev - s} tiles na coluna {c} (máx. 2)')
            prev = s
    if lv.surfaces[-1] is None or lv.surfaces[0] is None:
        errs.append('vala nas pontas do mapa')

    # itens dentro de paredes
    for it in lv.items + [{'kind': 'page', 'x': lv.page[0], 'y': lv.page[1]}]:
        for dx, dy in ((-5, -5), (5, -5), (-5, 5), (5, 5), (0, 0)):
            if lv.solid(int((it['x'] + dx) // TILE), int((it['y'] + dy) // TILE)):
                errs.append(f"{it['kind']} dentro de parede em ({it['x']},{it['y']})")
                break

    # ratos
    sx = lv.start[0]
    zones = []
    for r in lv.rats:
        c0, c1 = r['cols']
        if c1 - c0 + 1 < 6:
            errs.append(f'rato com patrulha curta {c0}-{c1}')
        s0 = lv.surfaces[c0]
        for c in range(c0 - 2, c1 + 3):
            if c < 0 or c >= W or lv.surfaces[c] != s0:
                errs.append(f'patrulha do rato {c0}-{c1} não é plana/folgada (coluna {c})')
                break
        for c in range(c0, c1 + 1):
            if lv.tile(c, s0 - 1) != 0:
                errs.append(f'obstáculo na patrulha do rato {c0}-{c1}')
                break
        if r['xmin'] - sx < 140:
            errs.append('rato perto demais do ponto inicial')
        for z in zones:
            if not (c1 + 2 < z[0] or c0 - 2 > z[1]):
                errs.append(f'patrulhas de ratos coladas {c0}-{c1} / {z[0]}-{z[1]}')
        zones.append((c0, c1))
        for (cx, cy) in lv.checkpoints + [lv.goal, lv.start]:
            if c0 * TILE - 20 < cx < (c1 + 1) * TILE + 20:
                errs.append(f'checkpoint/saída/início dentro da zona do rato {c0}-{c1}')
    # chão sob start/checkpoints/saída
    for name, (x, y) in [('início', lv.start), ('saída', lv.goal)] + [('checkpoint', c) for c in lv.checkpoints]:
        if not lv.solid(int(x // TILE), int(y // TILE)):
            errs.append(f'{name} sem chão em x={x}')
        if lv.solid(int(x // TILE), int(y // TILE) - 1) or lv.solid(int(x // TILE), int(y // TILE) - 2):
            errs.append(f'{name} dentro de parede em x={x}')
    return errs


def ascii_map(lv):
    rows = []
    marks = {}
    for it in lv.items:
        marks[(int(it['x'] // TILE), int(it['y'] // TILE))] = 'o' if it['kind'] == 'paper' else 'u'
    marks[(int(lv.page[0] // TILE), int(lv.page[1] // TILE))] = 'P'
    marks[(int(lv.goal[0] // TILE), int(lv.goal[1] // TILE) - 1)] = 'G'
    for (x, y) in lv.checkpoints:
        marks[(int(x // TILE), int(y // TILE) - 1)] = 'C'
    for r in lv.rats:
        for c in range(r['cols'][0], r['cols'][1] + 1):
            marks.setdefault((c, int(r['y'] // TILE) - 1), 'r')
    marks[(int(lv.start[0] // TILE), int(lv.start[1] // TILE) - 1)] = 'S'
    for r in range(lv.H):
        line = ''
        for c in range(lv.W):
            ch = {0: ' ', 1: '#', 2: '=', 3: 'B'}[lv.grid[r][c]]
            line += marks.get((c, r), ch)
        rows.append(line)
    return rows


def verify(idx, show_ascii=False, exact=False):
    degrade(not exact)
    lv = Level(idx)
    errs = static_checks(lv)
    targets = Targets()
    for i, it in enumerate(lv.items):
        targets.add((it['x'] - 6, it['y'] - 6, 12, 12), ('item', i, it['kind'], it['x'], it['y']))
    targets.add((lv.page[0] - 6, lv.page[1] - 8, 12, 16), ('page', lv.page))
    gx, gy = lv.goal
    targets.add((gx - 8, gy - 30, 16, 30), ('goal', lv.goal))
    for (cx, cy) in lv.checkpoints:
        targets.add((cx - 10, cy - 24, 20, 24), ('checkpoint', (cx, cy)))
    sx, sy = lv.start
    n = explore(lv, targets, (sx, sy - settings.PLAYER_H))
    missing = [targets.t[i][1] for i in range(len(targets.t)) if not targets.hit[i]]
    for m in missing:
        errs.append(f'INALCANÇÁVEL: {m}')
    papers = sum(1 for it in lv.items if it['kind'] == 'paper')
    cans = len(lv.items) - papers
    coins = papers + 2 * cans
    print(f'Fase {idx}: {lv.W} colunas ({lv.W * TILE} px) | estados {n} | papéis {papers} latas {cans} '
          f'(= {coins} moedas) | ratos {len(lv.rats)} | checkpoints {len(lv.checkpoints)} | '
          f'valas {len(lv.pits)}')
    if show_ascii:
        for line in ascii_map(lv):
            print('  ' + line)
    for e in errs:
        print('   ERRO:', e)
    return errs


if __name__ == '__main__':
    args = sys.argv[1:]
    show = '--ascii' in args
    exact = '--exact' in args
    nums = [int(a) for a in args if a.isdigit()] or [1, 2, 3, 4, 5]
    bad = 0
    for i in nums:
        bad += len(verify(i, show, exact))
    print('\nTUDO OK: todas as fases podem ser completadas.' if not bad else f'\n{bad} problema(s) encontrado(s).')
    sys.exit(1 if bad else 0)
