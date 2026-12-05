"""Arte em pixel art gerada por código: sprites, tiles, cenários e interface.
Tudo é desenhado pixel a pixel / com primitivas em baixa resolução (480x270)."""
import math
import random
import pygame

OUT = (40, 28, 26)          # cor padrão do contorno


def S(w, h):
    return pygame.Surface((w, h), pygame.SRCALPHA)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3])


def outline(s, col=OUT):
    """Adiciona contorno de 1px (devolve superfície 2px maior em cada dimensão)."""
    w, h = s.get_size()
    sil = pygame.mask.from_surface(s).to_surface(setcolor=tuple(col) + (255,), unsetcolor=(0, 0, 0, 0))
    out = S(w + 2, h + 2)
    for dx, dy in ((0, 1), (2, 1), (1, 0), (1, 2)):
        out.blit(sil, (dx, dy))
    out.blit(s, (1, 1))
    return out


def tint_surface(s, color, k):
    """Mistura a cor `color` com os pixels opacos de s (k = 0..1)."""
    if k <= 0:
        return s
    sil = pygame.mask.from_surface(s).to_surface(setcolor=tuple(color) + (int(255 * k),), unsetcolor=(0, 0, 0, 0))
    s.blit(sil, (0, 0))
    return s


def faded(surf, a):
    """Cópia de `surf` com a opacidade multiplicada por a (0..255).

    Substitui o set_alpha do Pygame em superfícies com transparência por pixel:
    em algumas combinações de Pygame/SDL o set_alpha ignora o canal alfa dos pixels
    e os pixels transparentes viram um retângulo preto (ou um filtro de cor
    cobrindo a tela inteira)."""
    out = surf.copy()
    out.fill((255, 255, 255, max(0, min(255, int(a)))), special_flags=pygame.BLEND_RGBA_MULT)
    return out


class Fader:
    """Opacidade variável com cache (valores arredondados em passos de 8)."""
    STEP = 8

    def __init__(self):
        self._c = {}

    def clear(self):
        self._c.clear()

    def get(self, surf, a):
        a = max(0, min(255, int(a)))
        if a >= 255:
            return surf
        q = min(255, (a + self.STEP // 2) // self.STEP * self.STEP)
        if q <= 0:
            return None
        key = (id(surf), q)
        hit = self._c.get(key)
        if hit is not None and hit[0] is surf:
            return hit[1]
        if len(self._c) > 160:
            self._c.clear()
        out = faded(surf, q)
        self._c[key] = (surf, out)
        return out

    def blit(self, dst, surf, pos, a):
        f = self.get(surf, a)
        if f is not None:
            dst.blit(f, pos)


# ---------------------------------------------------------------- CAROLINA
SK, SKH, SKD = (112, 74, 50), (136, 94, 64), (84, 55, 38)
SCARF, SCARFD = (176, 92, 60), (138, 66, 44)
BLOUSE, BLOUSED = (216, 202, 170), (178, 162, 130)
SKIRT, SKIRTD = (104, 122, 138), (78, 94, 110)
SHOE = (58, 40, 34)
BAG, BAGD, BAGL = (140, 106, 68), (98, 70, 44), (170, 136, 90)


def _carolina(b=0, lean=0, legs=((1, 0), (-1, 0)), arms=(15, -15), bag=0, eyes=True, crouch=0):
    s = S(20, 28)
    ox, oy = lean, b + crouch
    hy = 18 + crouch
    for idx in (1, 0):                      # perna de trás (1) e da frente (0)
        fx, lift = legs[idx]
        col = SKD if idx == 1 else SK
        fy = 26 - lift
        hx = 10 + (-1 if idx == 1 else 1) + ox // 2
        pygame.draw.line(s, col, (hx, hy), (10 + fx, fy), 2)
        pygame.draw.rect(s, SHOE, (10 + fx - 1, fy, 4, 2))

    def arm(idx, col):
        a = math.radians(arms[idx])
        sx, sy = 10 + ox, 11 + oy
        ex, ey = sx + round(6 * math.sin(a)), sy + round(6 * math.cos(a))
        pygame.draw.line(s, col, (sx, sy), (ex, ey), 2)
        pygame.draw.rect(s, SK, (ex - 1, ey - 1, 2, 2))

    arm(1, BLOUSED)
    # sacola nas costas
    bx = 2 + bag + ox
    pygame.draw.ellipse(s, BAG, (bx, 12 + oy, 7, 9))
    pygame.draw.ellipse(s, BAGD, (bx + 1, 17 + oy, 5, 4))
    pygame.draw.rect(s, BAGL, (bx + 2, 14 + oy, 1, 2))
    pygame.draw.rect(s, BAGD, (bx + 2, 11 + oy, 3, 2))
    pygame.draw.line(s, BAGD, (10 + ox, 11 + oy), (bx + 4, 12 + oy), 1)
    # saia e blusa
    pygame.draw.polygon(s, SKIRT, [(7 + ox, 15 + oy), (13 + ox, 15 + oy), (15 + ox // 2, 21 + crouch), (5 + ox // 2, 21 + crouch)])
    for x in (9, 12):
        pygame.draw.line(s, SKIRTD, (x + ox // 2, 17 + oy), (x + ox // 2, 20 + crouch))
    pygame.draw.rect(s, BLOUSE, (7 + ox, 10 + oy, 7, 6))
    pygame.draw.rect(s, BLOUSED, (7 + ox, 14 + oy, 7, 1))
    pygame.draw.rect(s, SKIRTD, (7 + ox, 15 + oy, 7, 1))
    # cabeça
    pygame.draw.rect(s, SKD, (9 + ox, 9 + oy, 3, 2))
    pygame.draw.ellipse(s, SK, (7 + ox, 2 + oy, 7, 8))
    pygame.draw.ellipse(s, SCARF, (6 + ox, 1 + oy, 8, 5))
    pygame.draw.rect(s, SCARFD, (5 + ox, 3 + oy, 3, 3))
    pygame.draw.line(s, SCARFD, (7 + ox, 4 + oy), (13 + ox, 4 + oy))
    s.set_at((14 + ox, 7 + oy), SKH)
    s.set_at((13 + ox, 6 + oy), SKH)
    if eyes:
        s.set_at((12 + ox, 6 + oy), (24, 18, 18))
    else:
        pygame.draw.line(s, (24, 18, 18), (11 + ox, 6 + oy), (12 + ox, 6 + oy))
    arm(0, BLOUSE)
    return outline(s)


def build_carolina():
    A = {}
    A['idle'] = [_carolina(b=bb, arms=(8, -8), bag=0) for bb in (0, 0, 1, 1)]
    walk = []
    for i in range(6):
        p = i * math.tau / 6
        legs = ((round(3 * math.sin(p)), max(0, round(2 * math.cos(p)))),
                (round(-3 * math.sin(p)), max(0, round(-2 * math.cos(p)))))
        walk.append(_carolina(b=1 if abs(math.sin(p)) > .7 else 0, legs=legs,
                              arms=(-34 * math.sin(p), 34 * math.sin(p)), bag=round(1.4 * math.sin(p + 1))))
    A['walk'] = walk
    run = []
    for i in range(6):
        p = i * math.tau / 6
        legs = ((round(5 * math.sin(p)), max(0, round(3 * math.cos(p)))),
                (round(-5 * math.sin(p)), max(0, round(-3 * math.cos(p)))))
        run.append(_carolina(b=1 if abs(math.sin(p)) > .7 else 0, lean=1, legs=legs,
                             arms=(-55 * math.sin(p) + 20, 55 * math.sin(p) + 20), bag=round(2 * math.sin(p + 1))))
    A['run'] = run
    A['jump'] = [_carolina(legs=((3, 3), (-2, 1)), arms=(150, -130), bag=-1),
                 _carolina(legs=((3, 4), (-3, 2)), arms=(140, -120), bag=-1, b=-1)]
    A['fall'] = [_carolina(legs=((2, 1), (-2, 1)), arms=(120, -115), bag=-2),
                 _carolina(legs=((2, 0), (-2, 0)), arms=(110, -105), bag=-2)]
    A['land'] = [_carolina(crouch=3, legs=((2, 0), (-2, 0)), arms=(40, -30), bag=1),
                 _carolina(crouch=1, legs=((1, 0), (-1, 0)), arms=(20, -20))]
    A['collect'] = [_carolina(lean=2, b=2, crouch=1, arms=(55, -20), legs=((2, 0), (-2, 0))),
                    _carolina(lean=3, b=3, crouch=2, arms=(28, -20), legs=((3, 0), (-2, 0)), bag=1),
                    _carolina(lean=1, b=1, crouch=0, arms=(70, -20))]
    A['hurt'] = [_carolina(lean=-2, eyes=False, arms=(150, -150), legs=((-2, 0), (2, 0)), bag=1),
                 _carolina(lean=-2, eyes=False, arms=(130, -110), legs=((-3, 1), (1, 0)), bag=2, b=-1)]
    return A


# ---------------------------------------------------------------- RATOS
FUR, FURD, FURL = (112, 98, 90), (80, 70, 66), (150, 132, 120)
PINK = (196, 138, 138)


def _rat(pose='walk', step=0, wag=0, nose=0):
    s = S(16, 9)
    if pose == 'turn':
        pygame.draw.ellipse(s, FUR, (4, 2, 8, 6))
        pygame.draw.ellipse(s, FURL, (5, 5, 6, 3))
        pygame.draw.rect(s, PINK, (4, 1, 2, 2))
        pygame.draw.rect(s, PINK, (10, 1, 2, 2))
        s.set_at((6, 4), (20, 14, 14))
        s.set_at((9, 4), (20, 14, 14))
        s.set_at((7, 6), PINK)
        s.set_at((8, 6), PINK)
        pygame.draw.rect(s, FURD, (5, 8, 2, 1))
        pygame.draw.rect(s, FURD, (9, 8, 2, 1))
        return outline(s)
    squash = 3 if pose == 'hit' else 0
    pygame.draw.line(s, PINK, (3, 6 + squash // 2), (0, 5 - wag + (3 if pose == 'hit' else 0)), 1)
    pygame.draw.ellipse(s, FUR, (3, 2 + squash, 9, 6 - squash))
    pygame.draw.ellipse(s, FURL, (4, 5 + squash // 2, 7, max(1, 2 - squash // 2)))
    pygame.draw.ellipse(s, FUR, (10, 3 + squash, 5, 5 - squash))
    s.set_at((15, 5 + squash), PINK)
    pygame.draw.rect(s, PINK, (9, 1 + squash, 2, 2))
    if pose == 'hit':
        s.set_at((12, 4 + squash), (20, 14, 14))
        s.set_at((13, 5 + squash), (20, 14, 14))
    else:
        s.set_at((12, 4), (20, 14, 14))
    if nose:
        s.set_at((15, 4), FURL)
    o1, o2 = (step % 2) * 2 - 1, -((step % 2) * 2 - 1)
    pygame.draw.rect(s, FURD, (5 + o1, 8, 2, 1))
    pygame.draw.rect(s, FURD, (9 + o2, 8, 2, 1))
    return outline(s)


def build_rat():
    return {
        'walk': [_rat('walk', i, wag=(i % 2)) for i in range(4)],
        'idle': [_rat('idle', 0, 0, 0), _rat('idle', 0, 1, 1)],
        'turn': [_rat('turn')],
        'hit': [_rat('hit', wag=0), _rat('hit', wag=1)],
    }


# ---------------------------------------------------------------- ITENS / UI
def make_paper():
    s = S(10, 10)
    pygame.draw.polygon(s, (226, 214, 182), [(1, 3), (4, 1), (8, 2), (9, 6), (6, 9), (2, 8)])
    pygame.draw.line(s, (176, 162, 132), (3, 3), (6, 7))
    pygame.draw.line(s, (176, 162, 132), (5, 2), (7, 5))
    s.set_at((4, 2), (248, 240, 216))
    s.set_at((7, 3), (248, 240, 216))
    return outline(s)


def make_can():
    s = S(8, 11)
    pygame.draw.rect(s, (150, 152, 146), (1, 2, 6, 8))
    pygame.draw.line(s, (200, 200, 190), (2, 3), (2, 9))
    pygame.draw.line(s, (96, 98, 98), (6, 3), (6, 9))
    pygame.draw.rect(s, (170, 98, 64), (1, 5, 6, 2))
    pygame.draw.ellipse(s, (192, 192, 184), (0, 1, 8, 3))
    pygame.draw.ellipse(s, (96, 96, 96), (2, 2, 4, 1))
    s.set_at((4, 7), (84, 84, 84))
    s.set_at((5, 8), (84, 84, 84))
    s.set_at((3, 6), (104, 104, 104))
    return outline(s)


def make_page():
    """Folha avulsa do diário caída no chão: retângulo de papel com o canto superior
    dobrado, borda de baixo levemente rasgada e contorno marrom-quente (sem o contorno
    preto retangular de antes)."""
    s = S(14, 17)
    paper, edge, ink = (238, 218, 162), (186, 152, 100), (128, 98, 62)
    pygame.draw.rect(s, paper, (1, 0, 12, 17))
    for p in ((1, 0), (2, 0), (1, 1)):                       # canto superior esquerdo suave
        s.set_at(p, (0, 0, 0, 0))
    for p in ((10, 0), (11, 0), (12, 0), (11, 1), (12, 1), (12, 2)):   # corte do canto dobrado
        s.set_at(p, (0, 0, 0, 0))
    pygame.draw.polygon(s, (212, 182, 124), [(10, 0), (12, 2), (10, 2)])
    pygame.draw.line(s, edge, (10, 2), (12, 2))
    for p in ((1, 16), (2, 16), (7, 16), (8, 16), (12, 16)):  # borda de baixo rasgada
        s.set_at(p, (0, 0, 0, 0))
    for i, y in enumerate((5, 7, 9, 11, 13)):                 # linhas escritas
        pygame.draw.line(s, ink, (3, y), (10 - (i % 2) * 3, y))
    pygame.draw.circle(s, (214, 184, 124), (10, 12), 2)       # mancha de umidade
    pygame.draw.line(s, edge, (1, 3), (1, 14))                # sombra da borda esquerda
    return outline(s, (112, 80, 52))


def make_coin():
    s = S(8, 8)
    pygame.draw.circle(s, (232, 184, 64), (4, 4), 4)
    pygame.draw.circle(s, (186, 138, 40), (4, 4), 3, 1)
    s.set_at((2, 2), (255, 232, 140))
    s.set_at((3, 2), (255, 232, 140))
    return outline(s)


_HEART = [" ## ## ", "#######", "#######", " ##### ", "  ###  ", "   #   "]


def make_heart(full=True):
    s = S(7, 6)
    col = (200, 78, 62) if full else (84, 72, 70)
    for y, row in enumerate(_HEART):
        for x, ch in enumerate(row):
            if ch == '#':
                s.set_at((x, y), col)
    if full:
        s.set_at((1, 1), (250, 150, 130))
    return outline(s)


def make_page_icon(found):
    s = S(8, 10)
    col = (232, 210, 152) if found else (92, 82, 74)
    pygame.draw.rect(s, col, (0, 0, 8, 10))
    for y in (2, 4, 6):
        pygame.draw.line(s, (128, 98, 62) if found else (62, 54, 50), (1, y), (6, y))
    return outline(s)


def make_checkpoint(active, frame=0):
    s = S(14, 30)
    pygame.draw.rect(s, (110, 80, 52), (1, 2, 2, 28))
    pygame.draw.line(s, (150, 112, 74), (1, 2), (1, 29))
    if active:
        w = 3 + frame
        pygame.draw.polygon(s, (196, 96, 60), [(3, 2), (11, 3 + frame), (11 - w // 2, 7), (3, 8)])
        pygame.draw.polygon(s, (150, 66, 44), [(3, 6), (9, 7), (3, 8)])
    else:
        pygame.draw.polygon(s, (150, 142, 124), [(3, 2), (8, 4), (6, 10), (3, 9)])
    return outline(s)


def make_ui():
    return {
        'coin': make_coin(), 'heart': make_heart(True), 'heart0': make_heart(False),
        'page1': make_page_icon(True), 'page0': make_page_icon(False),
        'paper': make_paper(), 'can': make_can(), 'diary': make_page(),
        'cp0': make_checkpoint(False), 'cp1': [make_checkpoint(True, i) for i in range(3)],
    }


# ---------------------------------------------------------------- BARRACOS E PROPS
def make_shack(w, h, seed, wood, roof, haze=None, mixk=0.0, lit=False, antenna=False,
               chimney=False, flat=False, door_lit=False, out_col=OUT):
    r = random.Random(seed)
    T = 8
    rh = 4 if flat else 6 + r.randint(0, 4)
    cw, ch = w + 6, h + rh + T + 2
    s = S(cw, ch)
    top = T + rh + 1
    x = 3
    while x < 3 + w:
        pw = r.choice((3, 4, 5))
        col = r.choice(wood)
        pw = min(pw, 3 + w - x)
        pygame.draw.rect(s, col, (x, top, pw, ch - top))
        pygame.draw.line(s, shade(col, .7), (x + pw - 1, top), (x + pw - 1, ch - 1))
        x += pw
    pygame.draw.line(s, shade(wood[0], .6), (3, top + h // 2), (2 + w, top + h // 2))
    for _ in range(2):
        px, py = 3 + r.randint(1, max(1, w - 8)), top + r.randint(2, max(3, h - 8))
        c = r.choice(wood)
        pygame.draw.rect(s, shade(c, 1.12), (px, py, 5, 4))
        s.set_at((px + 1, py + 1), shade(c, .6))
    wx = 3 + r.randint(2, max(2, w - 14))
    pygame.draw.rect(s, (236, 192, 104) if lit else (30, 24, 22), (wx, top + 4, 6, 5))
    pygame.draw.rect(s, shade(wood[0], 1.25), (wx - 1, top + 3, 8, 7), 1)
    dx = 3 + w - 10
    pygame.draw.rect(s, (240, 204, 120) if door_lit else (52, 38, 30), (dx, ch - 12, 6, 12))
    pygame.draw.rect(s, shade(wood[0], .55), (dx - 1, ch - 13, 8, 13), 1)
    if flat:
        pygame.draw.polygon(s, roof, [(0, T + rh + 2), (cw - 1, T + rh + 2), (cw - 1, T + 1), (0, T + rh // 2 + 1)])
    else:
        pygame.draw.polygon(s, roof, [(0, T + rh + 2), (cw // 2, T), (cw - 1, T + rh + 2)])
    for xx in range(0, cw, 3):
        for yy in range(T, T + rh + 3):
            if s.get_at((xx, yy))[3] and s.get_at((xx, yy))[:3] == tuple(roof):
                s.set_at((xx, yy), shade(roof, .82))
    pygame.draw.line(s, shade(roof, .62), (0, T + rh + 2), (cw - 1, T + rh + 2))
    if chimney:
        pygame.draw.rect(s, (90, 86, 84), (cw // 2 + 4, T - 4, 3, 6))
    if antenna:
        ax = cw // 2 - 3
        pygame.draw.line(s, (60, 56, 56), (ax, T), (ax, 1))
        pygame.draw.line(s, (60, 56, 56), (ax - 2, 3), (ax + 2, 3))
    if haze is not None and mixk > 0:
        tint_surface(s, haze, mixk)
    oc = mix(out_col, haze, mixk) if haze is not None else out_col
    return outline(s, oc)


def make_trash(seed):
    r = random.Random(seed)
    s = S(22, 10)
    pygame.draw.ellipse(s, (96, 82, 66), (1, 4, 20, 6))
    for _ in range(7):
        x, y = r.randint(2, 16), r.randint(2, 7)
        k = r.random()
        if k < .35:
            pygame.draw.rect(s, (150, 152, 146), (x, y, 4, 4))
            s.set_at((x, y), (204, 204, 196))
        elif k < .7:
            pygame.draw.polygon(s, (226, 214, 182), [(x, y + 2), (x + 3, y), (x + 5, y + 3), (x + 2, y + 5)])
        else:
            pygame.draw.rect(s, (150, 112, 74), (x, y, 6, 3))
    return outline(s)


def make_pole(h=46):
    s = S(10, h)
    pygame.draw.rect(s, (96, 70, 48), (4, 0, 2, h))
    pygame.draw.rect(s, (96, 70, 48), (0, 6, 10, 2))
    pygame.draw.line(s, (130, 98, 66), (4, 0), (4, h))
    return outline(s)


def make_barrel():
    s = S(10, 14)
    pygame.draw.rect(s, (138, 90, 62), (0, 1, 10, 12))
    pygame.draw.ellipse(s, (160, 108, 74), (0, 0, 10, 4))
    pygame.draw.line(s, (84, 56, 40), (0, 5), (9, 5))
    pygame.draw.line(s, (84, 56, 40), (0, 10), (9, 10))
    pygame.draw.line(s, (186, 138, 100), (2, 2), (2, 12))
    return outline(s)


def make_tuft(col):
    s = S(9, 7)
    for i, (x, hgt) in enumerate(((1, 4), (3, 6), (5, 5), (7, 3))):
        pygame.draw.line(s, col if i % 2 else shade(col, .8), (x, 6), (x + (i % 3) - 1, 6 - hgt))
    return s


def make_home(nook=False):
    shack = make_shack(40, 30, 77, [(150, 112, 74), (128, 92, 60), (166, 128, 86), (112, 82, 56)],
                       (122, 110, 104), lit=True, chimney=True, door_lit=True)
    if not nook:
        return shack
    w, h = shack.get_size()
    s = S(w + 30, h)
    s.blit(shack, (0, 0))
    pygame.draw.rect(s, (110, 80, 52), (w + 4, h - 14, 20, 3))
    pygame.draw.rect(s, (96, 70, 48), (w + 6, h - 11, 2, 11))
    pygame.draw.rect(s, (96, 70, 48), (w + 20, h - 11, 2, 11))
    pygame.draw.rect(s, (232, 214, 170), (w + 8, h - 18, 9, 4))
    pygame.draw.line(s, (120, 90, 60), (w + 9, h - 17), (w + 15, h - 17))
    pygame.draw.rect(s, (214, 200, 170), (w + 20, h - 20, 2, 6))
    return s


# ---------------------------------------------------------------- TILES
def ground_tile(theme, r, top):
    base, dark, light = theme['dirt']
    grass = theme['grass']
    s = S(16, 16)
    for y in range(16):
        for x in range(16):
            t = r.random()
            c = dark if t < .17 else light if t > .91 else base
            s.set_at((x, y), c)
    for _ in range(r.randint(1, 2)):
        x, y = r.randint(1, 11), r.randint(6, 13)
        st = mix(r.choice(((128, 120, 110), (110, 104, 98), (140, 130, 116))), theme['dirt'][0], .25)
        pygame.draw.rect(s, st, (x, y, 3, 2))
        s.set_at((x, y), shade(st, 1.25))
        s.set_at((x + 2, y + 1), shade(st, .7))
    if top:
        for x in range(16):
            gh = r.choice((2, 3, 3, 4))
            off = r.choice((0, 0, 0, 1))
            for y in range(off, gh + off):
                c = mix(grass, (255, 255, 255), .16) if y == off else (grass if (x + y) % 3 else shade(grass, .86))
                s.set_at((x, y), c)
            s.set_at((x, gh + off), shade(dark, .72))
            for y in range(off):
                s.set_at((x, y), (0, 0, 0, 0))
        for _ in range(2):
            x = r.randint(1, 13)
            s.set_at((x, 5), (150, 142, 130))
            s.set_at((x + 1, 5), (118, 110, 100))
    return s


def plank_tile(theme):
    wood = theme['wood']
    s = S(16, 16)
    pygame.draw.rect(s, wood[0], (0, 0, 16, 8))
    pygame.draw.rect(s, wood[2 % len(wood)], (0, 0, 16, 2))
    pygame.draw.line(s, shade(wood[0], .6), (0, 7), (15, 7))
    pygame.draw.line(s, shade(wood[0], .75), (8, 2), (8, 6))
    for x in (2, 13):
        s.set_at((x, 3), shade(wood[0], .5))
    for x, y in ((4, 4), (11, 5), (6, 3)):
        s.set_at((x, y), shade(wood[0], .82))
    return s


def crate_tile(theme):
    wood = theme['wood']
    s = S(16, 16)
    pygame.draw.rect(s, wood[1], (0, 0, 16, 16))
    pygame.draw.rect(s, shade(wood[1], .55), (0, 0, 16, 16), 1)
    pygame.draw.rect(s, wood[2 % len(wood)], (2, 2, 12, 12), 1)
    pygame.draw.line(s, shade(wood[1], .7), (2, 2), (13, 13))
    pygame.draw.line(s, shade(wood[1], .7), (13, 2), (2, 13))
    for p in ((1, 1), (14, 1), (1, 14), (14, 14)):
        s.set_at(p, (60, 44, 34))
    return s


def make_tiles(theme, seed=1):
    r = random.Random(seed)
    return {
        'top': [ground_tile(theme, r, True) for _ in range(4)],
        'dirt': [ground_tile(theme, r, False) for _ in range(4)],
        'plank': plank_tile(theme), 'crate': crate_tile(theme),
    }


def render_world(lvl, tiles, theme):
    """Pré-renderiza todo o terreno e os objetos decorativos da fase em uma superfície larga."""
    W, H = lvl.W, lvl.H
    world = S(W * 16, H * 16)
    r = random.Random(lvl.seed)
    g = lvl.grid
    haze = theme['sky'][-1]
    wood, roof = theme['wood'], theme['roof']
    # decoração atrás do terreno
    c = 2
    props = [make_trash(i) for i in range(3)]
    shacks = [make_shack(r.randint(30, 46), r.randint(22, 32), 100 + i, wood, roof, haze, .18,
                         antenna=r.random() < .3, chimney=r.random() < .4, flat=r.random() < .4) for i in range(7)]
    pole, barrel, tuft = make_pole(), make_barrel(), make_tuft(theme['grass'])
    while c < W - 4:
        c += r.randint(5, 11) if lvl.density >= 1 else r.randint(9, 18)
        if c >= W - 4:
            break
        rows = [lvl.surf(cc) for cc in range(max(0, c - 3), min(W, c + 4))]
        if None in rows or len(set(rows)) != 1 or g[rows[0]][c] != 1:
            continue
        y = rows[0] * 16
        k = r.random()
        if k < .45:
            sp = r.choice(shacks)
            world.blit(sp, (c * 16, y - sp.get_height() + 2))
        elif k < .62:
            world.blit(pole, (c * 16 + 3, y - pole.get_height() + 1))
        elif k < .78:
            world.blit(r.choice(props), (c * 16, y - 9))
        elif k < .88:
            world.blit(barrel, (c * 16 + 2, y - 13))
    # terreno
    for rr in range(H):
        for cc in range(W):
            t = g[rr][cc]
            if not t:
                continue
            x, y = cc * 16, rr * 16
            if t == 1:
                air_above = rr == 0 or g[rr - 1][cc] in (0, 2)
                tl = r.choice(tiles['top'] if air_above else tiles['dirt'])
                world.blit(tl, (x, y))
                edge = shade(theme['dirt'][1], .55)
                if cc == 0 or g[rr][cc - 1] not in (1, 3):
                    pygame.draw.line(world, edge, (x, y), (x, y + 15))
                    pygame.draw.line(world, shade(theme['dirt'][1], .8), (x + 1, y + 2), (x + 1, y + 15))
                if cc == W - 1 or g[rr][cc + 1] not in (1, 3):
                    pygame.draw.line(world, edge, (x + 15, y), (x + 15, y + 15))
                    pygame.draw.line(world, shade(theme['dirt'][1], .8), (x + 14, y + 2), (x + 14, y + 15))
                if rr + 1 < H and g[rr + 1][cc] == 0:
                    pygame.draw.line(world, edge, (x, y + 15), (x + 15, y + 15))
            elif t == 2:
                world.blit(tiles['plank'], (x, y))
            elif t == 3:
                world.blit(tiles['crate'], (x, y))
    # tufos de grama seca por cima
    for cc in range(1, W - 1):
        s0 = lvl.surf(cc)
        if s0 is not None and lvl.grid[s0][cc] == 1 and r.random() < .1:
            world.blit(tuft, (cc * 16 + 3, s0 * 16 - 5))
    return world


# ---------------------------------------------------------------- CÉU / PARALLAX
def make_sky(theme):
    s = pygame.Surface((480, 270))
    stops = theme['sky']
    bands = 20
    cols = []
    for i in range(bands):
        t = i / (bands - 1) * (len(stops) - 1)
        k = min(int(t), len(stops) - 2)
        cols.append(mix(stops[k], stops[k + 1], t - k))
    for i, c in enumerate(cols):
        s.fill(c, (0, i * 270 // bands, 480, 270 // bands + 1))
    for i in range(bands - 1):
        y = (i + 1) * 270 // bands
        for x in range(0, 480, 2):
            s.set_at((x, y - 1), cols[i + 1])
            s.set_at((x + 1, y), cols[i])
    sun = theme.get('sun')
    if sun:
        x, y, rad, col = sun
        glow = S(480, 270)
        for k in range(5, 0, -1):
            pygame.draw.circle(glow, tuple(col) + (14 + (5 - k) * 3,), (x, y), rad + k * 9)
        pygame.draw.circle(glow, tuple(col) + (255,), (x, y), rad)
        s.blit(glow, (0, 0))
    return s


def make_cloud(seed, w, h, col, sh):
    r = random.Random(seed)
    s = S(w, h)
    n = r.randint(4, 6)
    circ = []
    for i in range(n):
        rad = r.randint(h // 4, h // 2 - 1)
        cx = int(w * (.14 + .72 * i / (n - 1)))
        cy = h - rad - 3 - r.randint(0, h // 5)
        circ.append((cx, cy, rad))
    for cx, cy, rad in circ:
        pygame.draw.circle(s, sh, (cx, cy + 2), rad)
    for cx, cy, rad in circ:
        pygame.draw.circle(s, col, (cx, cy - 1), rad)
    s.fill((0, 0, 0, 0), (0, h - 3, w, 3))
    return s


def make_clouds(theme, seed):
    r = random.Random(seed)
    out = []
    for i in range(theme['clouds']):
        w = r.randint(60, 120)
        h = r.randint(24, 40)
        out.append({'s': make_cloud(seed + i, w, h, theme['cloud'], theme['cloud_sh']), 'w': w,
                    'x': r.randint(0, 480 + w), 'y': r.randint(8, 110), 'v': r.uniform(.05, .16)})
    return out


def make_far(theme, width, seed):
    r = random.Random(seed)
    s = S(width, 270)
    col = theme['far']
    pts = [(0, 270)]
    for x in range(0, width + 8, 8):
        pts.append((x, 176 + int(10 * math.sin(x / 70 + seed) + 6 * math.sin(x / 23))))
    pts.append((width, 270))
    pygame.draw.polygon(s, shade(col, .94), pts)
    x = r.randint(0, 20)
    while x < width:
        w, h = r.randint(16, 34), r.randint(12, 24)
        base = 196 + r.randint(-4, 6)
        c = shade(col, r.uniform(.9, 1.06))
        pygame.draw.rect(s, c, (x, base - h, w, h + 74))
        pygame.draw.polygon(s, c, [(x - 2, base - h), (x + w // 2, base - h - r.randint(4, 9)), (x + w + 2, base - h)])
        if r.random() < .25:
            pygame.draw.line(s, c, (x + w // 2, base - h - 8), (x + w // 2, base - h - 17))
        x += w + r.randint(-3, 9)
    return s


def make_near(theme, width, seed):
    r = random.Random(seed)
    s = S(width, 270)
    haze = theme['sky'][-1]
    base = 228
    mk = theme['near_mix']
    x = -8
    poles = []
    while x < width:
        w, h = r.randint(30, 52), r.randint(24, 40)
        sp = make_shack(w, h, r.randint(0, 9999), theme['wood'], theme['roof'], haze, mk,
                        lit=theme.get('lit', False) and r.random() < .5, antenna=r.random() < .3,
                        chimney=r.random() < .4, flat=r.random() < .4, out_col=shade(theme['far'], .5))
        s.blit(sp, (x, base - sp.get_height() + 3))
        if r.random() < .35:
            fx = x + w + 8
            for k in range(r.randint(3, 6)):
                pygame.draw.rect(s, mix(shade(theme['wood'][0], .8), haze, mk), (fx + k * 4, base - 10 - r.randint(0, 2), 2, 11))
        if r.random() < .5:
            poles.append(x + w // 2 + r.randint(-6, 6))
        x += w + r.randint(-4, 14)
    pc = mix((70, 56, 46), haze, mk)
    for px in poles:
        pygame.draw.rect(s, pc, (px, base - 52, 2, 52))
        pygame.draw.rect(s, pc, (px - 4, base - 50, 10, 2))
    for a, b in zip(poles, poles[1:]):
        if b - a < 140:
            pts = [(a + (b - a) * t / 12, base - 49 + 7 * math.sin(math.pi * t / 12)) for t in range(13)]
            pygame.draw.lines(s, pc, False, pts, 1)
    smoke = S(14, 14)
    pygame.draw.circle(smoke, (200, 200, 200, 80), (7, 7), 6)
    for _ in range(max(1, width // 260)):
        sx, sy = r.randint(20, width - 20), base - 60
        for k in range(4):
            s.blit(smoke, (sx + int(3 * math.sin(k)), sy - k * 11))
    s.fill(mix((86, 66, 52), haze, mk * .6), (0, base, width, 270 - base))
    return s


def make_background(theme, level_px):
    maxcam = max(0, level_px - 480)
    ff, nf = .18, .42
    seed = theme['seed']
    return {
        'sky': make_sky(theme), 'clouds': make_clouds(theme, seed),
        'far': make_far(theme, int(480 + maxcam * ff) + 4, seed), 'ff': ff,
        'near': make_near(theme, int(480 + maxcam * nf) + 4, seed + 5), 'nf': nf,
    }


def draw_background(dst, bg, camx, t):
    dst.blit(bg['sky'], (0, 0))
    for c in bg['clouds']:
        x = (c['x'] + t * c['v'] - camx * .04) % (480 + c['w']) - c['w']
        dst.blit(c['s'], (int(x), c['y']))
    for key, f in (('far', bg['ff']), ('near', bg['nf'])):
        lay = bg[key]
        off = min(camx * f, lay.get_width() - 480)
        dst.blit(lay, (-int(off), 0))


def make_overlay(theme):
    """Filtro de cor da fase (leve, para não esconder personagem, ratos e itens)."""
    ov = S(480, 270)
    ov.fill(tuple(theme['tint']))
    top = theme.get('dark_top', 0)
    if top:
        g = S(480, 270)
        for y in range(0, 270, 2):
            a = int(top * (1 - y / 270) ** 1.5)
            if a > 0:
                pygame.draw.rect(g, (10, 8, 24, a), (0, y, 480, 2))
        ov.blit(g, (0, 0))
    return ov


# ---------------------------------------------------------------- EXTRAS (interface, vento, páginas)
def make_scraps():
    """Dois quadros de um pedaço de papel levado pelo vento."""
    out = []
    for f in range(2):
        s = S(7, 6)
        if f == 0:
            pygame.draw.polygon(s, (226, 214, 182), [(0, 2), (4, 0), (6, 3), (2, 5)])
            s.set_at((3, 2), (176, 162, 132))
        else:
            pygame.draw.polygon(s, (206, 194, 162), [(0, 3), (3, 1), (6, 2), (3, 5)])
            s.set_at((4, 3), (160, 146, 118))
        out.append(outline(s, (70, 56, 46)))
    return out


def make_box(w, h):
    """Caixa de interface de madeira escura, com borda clara e pregos."""
    s = S(w, h)
    pygame.draw.rect(s, (52, 36, 30, 232), (0, 0, w, h))
    pygame.draw.rect(s, (160, 120, 80), (0, 0, w, h), 1)
    pygame.draw.rect(s, (92, 64, 44), (1, 1, w - 2, h - 2), 1)
    for p in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        s.set_at(p, (0, 0, 0, 0))
    for p in ((3, 3), (w - 4, 3), (3, h - 4), (w - 4, h - 4)):
        s.set_at(p, (196, 160, 110))
    return s


def make_button(w, h, selected):
    s = S(w, h)
    base = (134, 94, 60) if selected else (84, 58, 40)
    pygame.draw.rect(s, base, (0, 0, w, h))
    pygame.draw.rect(s, shade(base, 1.3), (0, 0, w, 2))
    pygame.draw.rect(s, shade(base, .7), (0, h - 2, w, 2))
    for y in range(5, h - 4, 4):
        pygame.draw.line(s, shade(base, .88), (3, y), (w - 4, y))
    pygame.draw.rect(s, (236, 190, 100) if selected else (40, 28, 24), (0, 0, w, h), 1)
    for p in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        s.set_at(p, (0, 0, 0, 0))
    return s


def make_diary_paper(w, h, seed=3):
    """Folha de diário envelhecida: fibras, manchas, pauta, margem e bordas desgastadas."""
    r = random.Random(seed)
    base = (234, 216, 172)
    s = S(w, h)
    s.fill(base + (255,))
    for _ in range(w * h // 12):
        x, y = r.randrange(w), r.randrange(h)
        s.set_at((x, y), mix(base, (192, 162, 116), r.random() * .55))
    for _ in range(7):                                  # manchas de umidade
        cx, cy, rad = r.randint(10, w - 10), r.randint(10, h - 10), r.randint(6, 18)
        st = S(w, h)
        pygame.draw.circle(st, (176, 130, 76, 26), (cx, cy), rad)
        pygame.draw.circle(st, (150, 104, 60, 22), (cx, cy), max(2, rad - 4), 1)
        s.blit(st, (0, 0))
    for y in range(58, h - 12, 13):                     # pauta
        pygame.draw.line(s, (208, 186, 142), (12, y), (w - 12, y))
    pygame.draw.line(s, (214, 150, 128), (22, 8), (22, h - 8))
    pygame.draw.line(s, (200, 140, 120), (w // 2 - 40, h // 2), (w // 2 + 40, h // 2))   # dobra suave
    for i in range(5):                                  # borda escurecida
        pygame.draw.rect(s, mix(base, (150, 110, 68), (5 - i) / 7.0), (i, i, w - 2 * i, h - 2 * i), 1)
    for x in range(w):                                  # borda irregular / rasgada
        for d in range(r.choice((0, 0, 1, 1, 2))):
            s.set_at((x, d), (0, 0, 0, 0))
        for d in range(r.choice((0, 0, 1, 2))):
            s.set_at((x, h - 1 - d), (0, 0, 0, 0))
    for y in range(h):
        for d in range(r.choice((0, 0, 1, 1))):
            s.set_at((d, y), (0, 0, 0, 0))
            s.set_at((w - 1 - d, y), (0, 0, 0, 0))
    for p in ((0, 0), (1, 0), (0, 1), (w - 1, h - 1), (w - 2, h - 1), (w - 1, h - 2), (w - 1, 0), (0, h - 1)):
        s.set_at(p, (0, 0, 0, 0))
    return outline(s, (70, 50, 34))


ENDING_THEME = dict(
    seed=77, dirt=((72, 54, 52), (52, 38, 40), (92, 70, 64)), grass=(74, 82, 62),
    wood=[(74, 58, 64), (64, 50, 58), (84, 66, 70), (56, 44, 52)], roof=(60, 54, 64),
    sky=[(18, 22, 50), (54, 50, 92), (146, 94, 100), (226, 148, 98)], sun=None,
    clouds=3, cloud=(74, 68, 104), cloud_sh=(52, 48, 84), far=(46, 40, 62),
    near_mix=.55, tint=(20, 20, 60, 36), dark_top=0, lit=True, wind=0.0)


def make_stars(seed=5, n=70):
    r = random.Random(seed)
    return [(r.randrange(480), r.randrange(0, 140), r.random() * 6.28, r.choice((1, 1, 2))) for _ in range(n)]
