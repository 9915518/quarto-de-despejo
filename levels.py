"""Dados das cinco fases: terreno, plataformas, coletáveis, ratos e temas visuais.

Este módulo é Python puro (não usa pygame), para que tools/verify_levels.py
possa simular a física e provar que as fases podem ser completadas.

Convenções: o mundo é uma grade de tiles de 16 px, com LEVEL_ROWS linhas.
Cada coluna tem uma "superfície" (linha do topo do chão) ou é um buraco (vala).
Tiles: 0 = ar, 1 = terra, 2 = tábua (só colide por cima), 3 = caixote.
"""
from settings import TILE, LEVEL_ROWS, BASE_ROW

R = BASE_ROW          # chão padrão (linha 14)

# --------------------------------------------------------------------------
# Temas visuais (um por fase) - consumidos por art.py
# --------------------------------------------------------------------------
THEMES = {
    1: dict(seed=11, dirt=((142, 102, 68), (108, 76, 50), (170, 128, 86)), grass=(138, 130, 72),
            wood=[(150, 112, 74), (128, 92, 60), (166, 128, 86), (112, 82, 56)], roof=(122, 110, 104),
            sky=[(150, 186, 198), (222, 210, 168), (244, 214, 140)], sun=(372, 74, 16, (255, 238, 176)),
            clouds=4, cloud=(246, 238, 216), cloud_sh=(218, 204, 172), far=(180, 152, 120),
            near_mix=.32, tint=(255, 206, 110, 28), dark_top=0, lit=False, wind=0.0),
    2: dict(seed=23, dirt=((104, 88, 74), (78, 64, 54), (128, 108, 90)), grass=(96, 108, 84),
            wood=[(112, 96, 84), (98, 84, 74), (128, 110, 96), (86, 74, 66)], roof=(92, 98, 104),
            sky=[(104, 122, 142), (146, 160, 170), (184, 192, 190)], sun=None,
            clouds=7, cloud=(176, 184, 190), cloud_sh=(148, 158, 168), far=(118, 128, 138),
            near_mix=.5, tint=(70, 110, 170, 52), dark_top=18, lit=False, wind=0.15),
    3: dict(seed=37, dirt=((116, 84, 58), (84, 60, 42), (138, 102, 72)), grass=(116, 110, 64),
            wood=[(130, 96, 64), (108, 78, 52), (148, 110, 74), (92, 66, 46)], roof=(100, 92, 88),
            sky=[(150, 146, 138), (178, 166, 148), (200, 180, 150)], sun=None,
            clouds=6, cloud=(200, 192, 178), cloud_sh=(170, 160, 146), far=(128, 108, 92),
            near_mix=.4, tint=(88, 66, 46, 40), dark_top=34, lit=False, wind=0.1),
    4: dict(seed=41, dirt=((106, 84, 66), (76, 60, 48), (130, 104, 82)), grass=(100, 100, 72),
            wood=[(116, 92, 70), (96, 76, 58), (134, 106, 80), (82, 64, 50)], roof=(84, 84, 90),
            sky=[(64, 68, 82), (100, 100, 108), (142, 128, 118)], sun=None,
            clouds=9, cloud=(112, 112, 120), cloud_sh=(84, 86, 98), far=(92, 84, 86),
            near_mix=.5, tint=(60, 60, 76, 48), dark_top=60, lit=False, wind=1.0),
    5: dict(seed=53, dirt=((132, 92, 62), (94, 64, 46), (166, 116, 78)), grass=(140, 120, 64),
            wood=[(140, 100, 66), (116, 82, 56), (158, 114, 76), (98, 70, 48)], roof=(104, 92, 92),
            sky=[(62, 70, 118), (168, 106, 108), (238, 164, 92), (250, 204, 128)],
            sun=(330, 196, 24, (255, 214, 130)),
            clouds=5, cloud=(236, 168, 120), cloud_sh=(186, 112, 102), far=(112, 84, 92),
            near_mix=.42, tint=(255, 140, 60, 34), dark_top=50, lit=True, wind=0.2),
}


# --------------------------------------------------------------------------
# Construtor de fases
# --------------------------------------------------------------------------
class B:
    """Ajudante para montar uma fase da esquerda para a direita."""

    def __init__(self):
        self.s = []                    # superfície por coluna (linha) ou None
        self.planks = []               # (c0, c1_exclusivo, linha)
        self.crates = []               # (coluna, linha)
        self._items = []               # pedidos de coletáveis
        self._rats = []
        self._cps = []
        self._page = None
        self._goal = None
        self.start_col = 3
        self.pits = []                 # (c0, c1)

    @property
    def c(self):
        return len(self.s)

    def run(self, n, row=R):
        a = self.c
        self.s.extend([row] * n)
        return a

    def pit(self, n):
        a = self.c
        self.s.extend([None] * n)
        self.pits.append((a, a + n))
        return a

    def plank(self, c0, c1, row):
        self.planks.append((c0, c1, row))

    def crate(self, c, row):
        self.crates.append((c, row))

    def paper(self, c, k=1, base=None):
        self._items.append(('paper', c, k, base))

    def can(self, c, k=1, base=None):
        self._items.append(('can', c, k, base))

    def rat(self, c0, c1, speed=0.5):
        self._rats.append((c0, c1, speed))

    def cp(self, c):
        self._cps.append(c)

    def page(self, c, k=1, base=None):
        self._page = (c, k, base)

    def goal(self, c):
        self._goal = c


def _L1():
    b = B()
    b.start_col = 3
    a = b.run(24)                                   # chão plano de introdução
    for c in (8, 10, 12):
        b.paper(a + c)
    b.can(a + 16)
    b.paper(a + 20, 2)
    b.paper(a + 22)
    a = b.run(10, R - 1)                            # primeiro degrau (1 tile)
    b.plank(a + 2, a + 6, R - 3)                    # tábua baixa: ensina a pular
    for c in range(a + 3, a + 6):
        b.paper(c, 1, base=R - 3)
    b.can(a + 9)
    a = b.run(14)
    b.crate(a + 7, R - 1)                           # caixote: obstáculo simples
    b.paper(a + 6, 2)
    b.paper(a + 7, 2, base=R - 1)
    b.paper(a + 8, 2)
    a = b.pit(2)                                    # vala pequena
    b.paper(a, 3, base=R)
    b.paper(a + 1, 3, base=R)
    a = b.run(16)                                   # primeiro rato
    b.can(a + 2)
    b.paper(a + 3)
    b.rat(a + 5, a + 13)
    b.paper(a + 8, 2)
    b.can(a + 12)
    a = b.run(3, R - 1)
    b.cp(a + 1)
    b.run(3, R - 2)
    h = b.run(6, R - 3)                             # pequena colina
    b.paper(h + 1)
    b.paper(h + 3)
    b.can(h + 4)
    b.run(3, R - 2)
    b.run(3, R - 1)
    a = b.run(28)
    b.plank(a + 2, a + 8, R - 2)                    # caminho alternativo
    for c in range(a + 3, a + 7):
        b.paper(c, 1, base=R - 2)
    b.rat(a + 4, a + 11)
    b.paper(a + 10)
    b.page(a + 18)
    b.can(a + 24, 2)
    a = b.pit(2)
    b.paper(a, 3, base=R)
    b.paper(a + 1, 3, base=R)
    a = b.run(20)
    b.cp(a + 1)
    b.paper(a + 3)
    b.rat(a + 6, a + 17)
    b.can(a + 10, 2)
    b.paper(a + 14)
    b.paper(a + 16, 2)
    b.run(2, R - 1)
    a = b.run(24, R - 2)
    b.paper(a + 3)
    b.can(a + 6)
    b.paper(a + 9)
    b.paper(a + 12, 2)
    b.goal(a + 17)
    return b


def _L2():
    b = B()
    b.start_col = 3
    a = b.run(12)
    b.paper(a + 6)
    b.paper(a + 8)
    b.can(a + 10)
    b.run(3, R - 1)
    a = b.run(9, R - 2)                             # patamar mais alto
    b.plank(a + 2, a + 7, R - 4)
    for c in (3, 4, 5):
        b.paper(a + c, 1, base=R - 4)
    b.can(a + 6, 1, base=R - 4)
    b.paper(a + 1)
    b.run(3, R - 1)
    a = b.run(14)
    b.rat(a + 2, a + 9)
    b.paper(a + 4)
    b.can(a + 7, 2)
    b.cp(a + 12)
    a = b.pit(3)                                    # vala com ponte de tábua
    b.plank(a - 1, a + 4, R - 1)
    b.paper(a, 1, base=R - 1)
    b.can(a + 1, 1, base=R - 1)
    b.paper(a + 2, 1, base=R - 1)
    a = b.run(10)
    b.crate(a + 4, R - 1)
    b.paper(a + 3, 2)
    b.can(a + 4, 2, base=R - 1)
    b.paper(a + 5, 2)
    b.run(2, R - 1)
    b.run(2, R - 2)
    h = b.run(6, R - 3)
    b.paper(h + 2)
    b.paper(h + 3)
    b.run(2, R - 2)
    b.run(2, R - 1)
    a = b.run(18)
    b.rat(a + 3, a + 10)
    b.paper(a + 2)
    b.can(a + 6, 2)
    b.paper(a + 12)
    b.cp(a + 14)
    b.paper(a + 16)
    a = b.pit(3)
    b.paper(a + 1, 3, base=R)
    a = b.run(4, R - 1)
    b.can(a + 1)
    b.pit(3)
    a = b.run(4, R - 1)
    b.paper(a + 2)
    b.run(1, R)
    a = b.run(26)
    b.page(a + 4)
    b.rat(a + 8, a + 16)
    b.paper(a + 6)
    b.can(a + 11, 2)
    b.paper(a + 14)
    b.plank(a + 12, a + 18, R - 2)                  # tábuas altas: coletáveis opcionais
    for c in (13, 15, 17):
        b.paper(a + c - 0, 1, base=R - 2)
    b.cp(a + 20)
    a = b.run(3, R - 1)
    a = b.run(6, R - 2)
    b.run(2, R - 1)
    a = b.run(24)
    b.rat(a + 3, a + 9)
    b.paper(a + 2)
    b.can(a + 6)
    b.paper(a + 12)
    b.paper(a + 14, 2)
    b.goal(a + 19)
    return b


def _L3():
    b = B()
    b.start_col = 3
    a = b.run(14, R - 1)
    b.paper(a + 6)
    b.paper(a + 8)
    b.can(a + 10)
    a = b.run(10, R - 2)
    b.paper(a + 1)
    b.rat(a + 2, a + 7)
    b.can(a + 5, 2)
    a = b.run(3, R - 1)
    a = b.run(12)
    b.crate(a + 3, R - 1)
    b.crate(a + 3, R - 2)                           # cerca improvisada (2 tiles)
    b.crate(a + 4, R - 1)
    b.paper(a + 3, 2, base=R - 2)
    b.plank(a + 5, a + 11, R - 3)
    for c in (6, 8, 10):
        b.paper(a + c, 1, base=R - 3)
    b.can(a + 9, 1, base=R - 3)
    b.paper(a + 1)
    b.cp(a + 11)
    a = b.pit(3)
    b.paper(a + 1, 3, base=R)
    a = b.run(16)
    b.rat(a + 3, a + 12)
    b.paper(a + 2)
    b.can(a + 8, 2)
    b.paper(a + 14)
    # terreno elevado com plataformas de madeira (caminho alto)
    b.run(3, R - 1)
    b.run(3, R - 2)
    a = b.run(14, R - 3)
    b.paper(a + 2)
    b.can(a + 6)
    b.plank(a + 8, a + 13, R - 5)
    for c in (9, 11):
        b.paper(a + c, 1, base=R - 5)
    b.can(a + 10, 1, base=R - 5)
    b.cp(a + 12)
    b.run(3, R - 2)
    b.run(3, R - 1)
    a = b.run(18)
    b.crate(a + 3, R - 1)
    b.paper(a + 2, 2)
    b.can(a + 3, 2, base=R - 1)
    b.paper(a + 4, 2)
    b.rat(a + 7, a + 14)
    b.paper(a + 16)
    a = b.pit(3)
    b.plank(a, a + 3, R - 2)
    b.paper(a + 1, 1, base=R - 2)
    a = b.run(10, R - 1)
    b.page(a + 5)
    b.paper(a + 2)
    b.can(a + 8)
    a = b.run(14, R - 2)
    b.rat(a + 3, a + 11)
    b.paper(a + 1)
    b.can(a + 6, 2)
    b.paper(a + 13)
    b.cp(a + 13)
    b.run(3, R - 1)
    a = b.run(10)
    b.paper(a + 2)
    b.plank(a + 3, a + 8, R - 2)
    b.paper(a + 5, 1, base=R - 2)
    b.paper(a + 6, 1, base=R - 2)
    a = b.pit(3)
    b.paper(a + 1, 3, base=R)
    a = b.run(26)
    b.rat(a + 4, a + 13)
    b.paper(a + 3)
    b.can(a + 8, 2)
    b.paper(a + 16)
    b.paper(a + 18, 2)
    b.goal(a + 22)
    return b


def _L4():
    b = B()
    b.start_col = 3
    a = b.run(14)
    b.paper(a + 6)
    b.can(a + 9)
    b.paper(a + 11)
    a = b.run(3, R - 1)
    a = b.run(12, R - 2)
    b.rat(a + 2, a + 9)
    b.paper(a + 1)
    b.can(a + 6, 2)
    b.cp(a + 11)
    a = b.pit(3)                                    # sequência de tábuas (precisão)
    b.plank(a - 1, a + 1, R - 1)
    b.plank(a + 2, a + 4, R - 1)
    b.paper(a, 1, base=R - 1)
    b.can(a + 2, 1, base=R - 1)
    a = b.run(12, R - 1)
    b.crate(a + 4, R - 2)
    b.crate(a + 4, R - 3)
    b.paper(a + 3, 2, base=R - 1)
    b.can(a + 4, 2, base=R - 3)
    b.paper(a + 8)
    b.paper(a + 10)
    a = b.run(3, R - 2)
    a = b.run(3, R - 3)
    a = b.run(10, R - 4)                            # morro alto
    b.paper(a + 3)
    b.can(a + 5)
    b.paper(a + 7)
    b.run(3, R - 3)
    b.run(3, R - 2)
    b.run(3, R - 1)
    a = b.run(26)
    b.rat(a + 2, a + 8)
    b.paper(a + 5)
    b.cp(a + 12)
    b.rat(a + 16, a + 22, 0.6)
    b.can(a + 9, 2)
    b.paper(a + 19)
    b.paper(a + 24)
    a = b.pit(3)
    b.plank(a - 1, a + 1, R - 2)
    b.plank(a + 2, a + 4, R - 3)
    b.paper(a, 1, base=R - 2)
    b.can(a + 2, 1, base=R - 3)
    a = b.run(4, R - 2)
    b.paper(a + 1)
    a = b.pit(3)
    b.paper(a + 1, 3, base=R - 2)
    a = b.run(20, R - 2)
    b.paper(a + 2)
    b.can(a + 4)
    b.page(a + 6)
    b.crate(a + 9, R - 3)
    b.paper(a + 8, 2, base=R - 2)
    b.paper(a + 10, 2, base=R - 2)
    b.rat(a + 12, a + 17)
    b.run(3, R - 1)
    a = b.run(30)
    b.rat(a + 2, a + 8)
    b.paper(a + 5)
    b.can(a + 7, 2)
    b.cp(a + 12)
    b.rat(a + 17, a + 23, 0.55)
    b.paper(a + 15)
    b.can(a + 20)
    a = b.pit(3)
    b.plank(a - 1, a + 1, R - 2)
    b.plank(a + 2, a + 4, R - 2)
    b.paper(a, 1, base=R - 2)
    b.paper(a + 2, 1, base=R - 2)
    a = b.run(12)
    b.paper(a + 1)
    b.can(a + 6)
    b.rat(a + 2, a + 9)
    b.run(3, R - 1)
    a = b.run(20, R - 2)
    b.paper(a + 3)
    b.can(a + 7, 2)
    b.paper(a + 11)
    b.goal(a + 15)
    return b


def _L5():
    b = B()
    b.start_col = 3
    a = b.run(16)
    b.paper(a + 7)
    b.can(a + 11)
    a = b.run(3, R - 1)
    a = b.run(10, R - 2)
    b.paper(a + 1)
    b.rat(a + 2, a + 7, 0.45)
    a = b.run(3, R - 1)
    a = b.run(14)
    b.can(a + 5, 2)
    b.cp(a + 12)
    a = b.pit(3)
    b.plank(a, a + 3, R - 1)
    b.paper(a + 1, 1, base=R - 1)
    a = b.run(18)
    b.rat(a + 3, a + 12, 0.5)
    b.paper(a + 2)
    b.paper(a + 14)
    b.run(3, R - 1)
    b.run(3, R - 2)
    a = b.run(8, R - 3)
    b.can(a + 3)
    a = b.run(3, R - 2)
    a = b.run(3, R - 1)
    a = b.run(18)
    b.page(a + 8)
    b.paper(a + 3)
    b.paper(a + 14)
    b.cp(a + 16)
    a = b.pit(3)
    b.plank(a - 1, a + 1, R - 2)
    b.plank(a + 2, a + 4, R - 2)
    b.can(a + 2, 1, base=R - 2)
    a = b.run(12, R - 1)
    b.rat(a + 2, a + 9, 0.5)
    b.paper(a + 1)
    b.paper(a + 11)
    b.run(3, R - 2)
    a = b.run(36, R - 3)                            # subida final, silenciosa
    b.paper(a + 6)
    b.can(a + 16)
    b.goal(a + 30)
    return b


_BUILDERS = [_L1, _L2, _L3, _L4, _L5]


# --------------------------------------------------------------------------
# Level: grade de tiles + objetos
# --------------------------------------------------------------------------
class Level:
    def __init__(self, idx):
        self.idx = idx
        b = _BUILDERS[idx - 1]()
        self.theme_id = idx
        self.theme = THEMES[idx]
        self.seed = self.theme['seed']
        self.density = 1
        self.W = b.c
        self.H = LEVEL_ROWS
        W, H = self.W, self.H
        self.grid = [[0] * W for _ in range(H)]
        self.surfaces = list(b.s)
        for c, row in enumerate(b.s):
            if row is None:
                continue
            for r in range(row, H):
                self.grid[r][c] = 1
        for c0, c1, row in b.planks:
            for c in range(c0, c1):
                if 0 <= c < W and self.grid[row][c] == 0:
                    self.grid[row][c] = 2
        for c, row in b.crates:
            self.grid[row][c] = 3

        def pos(c, k, base):
            if base is None:
                base = self.surf(c)
            return c * TILE + TILE // 2, (base - k) * TILE + TILE // 2

        self.items = []
        for kind, c, k, base in b._items:
            x, y = pos(c, k, base)
            self.items.append({'kind': kind, 'x': x, 'y': y, 'taken': False})
        self.rats = []
        for c0, c1, sp in b._rats:
            gy = self.surf(c0) * TILE
            self.rats.append({'xmin': c0 * TILE + 8, 'xmax': (c1 + 1) * TILE - 8,
                              'y': gy, 'speed': sp, 'cols': (c0, c1)})
        self.checkpoints = []
        for c in b._cps:
            self.checkpoints.append((c * TILE + TILE // 2, self.surf(c) * TILE))
        c, k, base = b._page
        px, py = pos(c, k, base)
        self.page = (px, py)
        self.start = (b.start_col * TILE + 3, self.surf(b.start_col) * TILE)
        gc = b._goal
        self.goal = (gc * TILE + TILE // 2, self.surf(gc) * TILE)
        self.pits = []
        for c0, c1 in b.pits:
            lo = self.surf(c0 - 1) if c0 > 0 else None
            hi = self.surf(c1) if c1 < W else None
            ys = [r for r in (lo, hi) if r is not None]
            self.pits.append((c0, c1, (min(ys) if ys else R) * TILE))

    # -- consultas -------------------------------------------------------
    def tile(self, c, r):
        if c < 0 or c >= self.W:
            return 1
        if r < 0 or r >= self.H:
            return 0
        return self.grid[r][c]

    def solid(self, c, r):
        return self.tile(c, r) in (1, 3)

    def surf(self, c):
        if c < 0 or c >= self.W:
            return None
        for r in range(self.H):
            if self.grid[r][c] == 1:
                return r
        return None

    @property
    def px_width(self):
        return self.W * TILE
