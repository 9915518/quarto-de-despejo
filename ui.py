"""Interface em pixel art: fontes, texto com sombra, caixas, botões e HUD."""
import math

import pygame

import art
from settings import *

SHADOW = (26, 18, 16)


class UI:
    def __init__(self):
        sizes = dict(s=15, m=19, l=28, t=44, d1=16, d2=15, d3=14, d4=13)
        self.fonts = {k: pygame.font.Font(None, v) for k, v in sizes.items()}
        self._img = {}
        self._box = {}
        self._btn = {}
        self.icons = art.make_ui()

    # -- texto -----------------------------------------------------------
    def measure(self, s, font='s'):
        return self.fonts[font].size(s)

    def img(self, s, font, color, shadow):
        key = (s, font, tuple(color), shadow)
        im = self._img.get(key)
        if im is None:
            if not s:
                return art.S(1, 1)
            f = self.fonts[font]
            base = f.render(s, False, color)
            w, h = base.get_size()
            im = art.S(w + shadow, h + shadow)
            if shadow:
                dark = f.render(s, False, SHADOW)
                offs = ((shadow, shadow), (shadow, 1), (1, shadow)) if shadow > 1 else ((1, 1),)
                for dx, dy in offs:
                    im.blit(dark, (dx, dy))
            im.blit(base, (0, 0))
            if len(self._img) > 800:
                self._img.clear()
            self._img[key] = im
        return im

    def text(self, dst, s, x, y, font='s', color=CREAM, align='l', shadow=1):
        im = self.img(s, font, color, shadow)
        w = im.get_width()
        if align == 'c':
            x -= w // 2
        elif align == 'r':
            x -= w
        dst.blit(im, (int(x), int(y)))
        return im.get_size()

    def wrap(self, s, font, maxw):
        f = self.fonts[font] if isinstance(font, str) else font
        lines, cur = [], ''
        for w in s.split():
            t = (cur + ' ' + w).strip()
            if f.size(t)[0] <= maxw:
                cur = t
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    # -- caixas e botões ---------------------------------------------------
    def box(self, w, h):
        k = (w, h)
        if k not in self._box:
            self._box[k] = art.make_box(w, h)
        return self._box[k]

    def button(self, dst, label, rect, selected, font='m'):
        x, y, w, h = rect
        k = (w, h, selected)
        if k not in self._btn:
            self._btn[k] = art.make_button(w, h, selected)
        dst.blit(self._btn[k], (x, y))
        col = (255, 240, 200) if selected else (214, 196, 160)
        fh = self.fonts[font].get_height()
        self.text(dst, label, x + w // 2, y + (h - fh) // 2 + 1, font, col, 'c')
        if selected:
            cy = y + h // 2
            pygame.draw.polygon(dst, OCHRE, [(x - 9, cy - 5), (x - 3, cy), (x - 9, cy + 5)])
            pygame.draw.polygon(dst, WOOD_D, [(x - 9, cy - 5), (x - 3, cy), (x - 9, cy + 5)], 1)

    def banner(self, dst, s, y, alpha=255):
        """Faixa pequena com uma frase (dicas e avisos)."""
        w = self.measure(s, 's')[0] + 18
        b = self.box(w, 17)
        if alpha < 255:
            b = art.faded(b, alpha)
        dst.blit(b, ((W - w) // 2, y))
        self.text(dst, s, W // 2, y + 4, 's', CREAM, 'c')

    # -- HUD ---------------------------------------------------------------
    def hud(self, dst, g):
        info = g.info
        ic = self.icons
        # canto superior esquerdo: dia, fase, vidas e página
        dst.blit(self.box(160, 38), (4, 4))
        tw = self.text(dst, info['day'], 11, 9, 's', OCHRE)[0]
        dst.blit(ic['page1' if g.page_taken else 'page0'], (11 + tw + 7, 7))
        for i in range(MAX_HEARTS):
            dst.blit(ic['heart' if i < g.hearts else 'heart0'], (4 + 160 - 8 - (MAX_HEARTS - i) * 11, 8))
        self.text(dst, info['name'], 11, 23, 's', CREAM)
        # canto superior direito: moedas do dia
        bw = 62
        bx = W - 4 - bw
        dst.blit(self.box(bw, 22), (bx, 4))
        bounce = -int(3 * math.sin(min(g.coin_pulse, 10) / 10 * math.pi)) if g.coin_pulse else 0
        dst.blit(ic['coin'], (bx + 8, 9 + bounce))
        self.text(dst, str(g.coins), bx + bw - 9, 8, 'm', (255, 232, 160) if g.coin_pulse else CREAM, 'r')
