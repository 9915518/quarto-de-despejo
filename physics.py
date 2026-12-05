"""Física e colisões em Python puro (sem pygame).

Usada tanto pelo jogo quanto pelo verificador de fases (tools/verify_levels.py),
que simula esta mesma física para provar que as fases podem ser completadas.
Tiles: 0 = ar, 1 = terra, 2 = tábua (plataforma que só colide por cima), 3 = caixote.
"""
from settings import *


class Body:
    """Caixa de colisão da personagem (x, y = canto superior esquerdo)."""

    def __init__(self, x=0.0, y=0.0):
        self.x, self.y = float(x), float(y)
        self.w, self.h = PLAYER_W, PLAYER_H
        self.vx = self.vy = 0.0
        self.on_ground = False
        self.facing = 1
        self.coyote = 0
        self.buffer = 0
        self.jumped = False      # eventos do último passo
        self.landed = 0.0        # velocidade de queda ao pousar (0 = não pousou)

    # -- movimento -----------------------------------------------------
    def step(self, level, left, right, jump_press, jump_held, locked=False):
        self.jumped = False
        self.landed = 0.0
        if locked:
            left = right = jump_press = False
            jump_held = False
        d = int(right) - int(left)
        g = self.on_ground
        if d:
            acc = ACC_GROUND if g else ACC_AIR
            if self.vx * d < 0:
                acc *= TURN_BOOST if g else 1.2
            self.vx += d * acc
            self.vx = max(-MAX_SPEED, min(MAX_SPEED, self.vx))
            self.facing = d
        else:
            fr = FRIC_GROUND if g else FRIC_AIR
            if abs(self.vx) <= fr:
                self.vx = 0.0
            else:
                self.vx -= fr if self.vx > 0 else -fr

        self.coyote = COYOTE if g else max(0, self.coyote - 1)
        self.buffer = JUMP_BUFFER if jump_press else max(0, self.buffer - 1)
        if self.buffer > 0 and self.coyote > 0:
            self.vy = JUMP_V
            self.coyote = 0
            self.buffer = 0
            self.on_ground = False
            self.jumped = True
        if not jump_held and self.vy < JUMP_CUT:
            self.vy = JUMP_CUT

        self.vy = min(self.vy + GRAVITY, MAX_FALL)
        was_air = not g
        fall_v = self.vy
        self._move_x(level, self.vx)
        self._move_y(level, self.vy)
        if self.on_ground and was_air and fall_v > 1.0:
            self.landed = fall_v

    def _move_x(self, lv, dx):
        self.x += dx
        top = int(self.y // TILE)
        bot = int((self.y + self.h - 0.001) // TILE)
        if dx > 0:
            c = int((self.x + self.w - 0.001) // TILE)
            for r in range(top, bot + 1):
                if lv.solid(c, r):
                    self.x = c * TILE - self.w
                    self.vx = 0.0
                    break
        elif dx < 0:
            c = int(self.x // TILE)
            for r in range(top, bot + 1):
                if lv.solid(c, r):
                    self.x = (c + 1) * TILE
                    self.vx = 0.0
                    break

    def _move_y(self, lv, dy):
        prev_bottom = self.y + self.h
        self.y += dy
        c0 = int(self.x // TILE)
        c1 = int((self.x + self.w - 0.001) // TILE)
        self.on_ground = False
        if dy >= 0:
            bottom = self.y + self.h
            r = int((bottom - 0.001) // TILE)
            for c in range(c0, c1 + 1):
                t = lv.tile(c, r)
                if t in (1, 3) or (t == 2 and prev_bottom <= r * TILE + 0.01):
                    self.y = r * TILE - self.h
                    self.vy = 0.0
                    self.on_ground = True
                    break
        else:
            r = int(self.y // TILE)
            for c in range(c0, c1 + 1):
                if lv.solid(c, r):
                    self.y = (r + 1) * TILE
                    self.vy = 0.0
                    break

    # -- utilidades ------------------------------------------------------
    @property
    def rect(self):
        return (self.x, self.y, self.w, self.h)

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def bottom(self):
        return self.y + self.h


class RatBody:
    """Rato que patrulha um trecho plano, virando em paredes e bordas."""
    W, H = 12, 7

    def __init__(self, xmin, xmax, ground_y, speed=0.5, start=None):
        self.xmin, self.xmax = float(xmin), float(xmax)
        self.x = float(start if start is not None else (xmin + xmax) / 2)   # centro
        self.y = float(ground_y)                                           # pés
        self.speed = speed
        self.dir = 1
        self.turn = 0            # temporizador da animação de virar
        self.idle = 0            # pausa curta ocasional
        self.hit = 0             # temporizador da reação (pisão)
        self.alive = True
        self.t = 0

    def step(self, lv):
        self.t += 1
        if self.hit:
            self.hit -= 1
            if self.hit == 0:
                self.alive = False
            return
        if self.turn:
            self.turn -= 1
            if self.turn == 0:
                self.dir = -self.dir
            return
        if self.idle:
            self.idle -= 1
            return
        if self.t % 240 == 0 and self.t % 480 != 0:
            self.idle = 40
            return
        nx = self.x + self.dir * self.speed
        front = nx + self.dir * (self.W / 2)
        c = int(front // TILE)
        row = int((self.y - 0.5) // TILE)          # linha onde estão os pés
        blocked = lv.solid(c, row)
        no_floor = not lv.solid(c, row + 1)
        if blocked or no_floor or nx < self.xmin or nx > self.xmax:
            self.turn = 10
            return
        self.x = nx

    @property
    def rect(self):
        return (self.x - self.W / 2, self.y - self.H, self.W, self.H)
