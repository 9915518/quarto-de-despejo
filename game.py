"""Quarto de Despejo - jogo principal: estados, câmera, entidades, efeitos e transições.

Estados: menu, controls, play, pause, diary, summary, end.
A personagem usa physics.Body (a mesma física validada por tools/verify_levels.py).
"""
import math
import random
import sys

import pygame

import art
import story
from audio import Audio
from levels import Level, THEMES
from physics import Body, RatBody
from settings import *
from ui import UI

# dicas do tutorial: fase -> (coluna inicial, coluna final, texto)
HINTS = {
    1: [(2, 22, "A / D ou SETAS para andar"),
        (22, 36, "ESPAÇO para pular"),
        (36, 47, "Segure ESPAÇO para pular mais alto"),
        (47, 51, "Valas: se cair, você volta ao último ponto"),
        (51, 66, "Ratos machucam. Desvie ou pule em cima!")],
    2: [(0, 14, "Bandeiras guardam o seu progresso")],
}


def overlap(a, b):
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]


def flipped(d):
    return {k: [pygame.transform.flip(f, True, False) for f in v] for k, v in d.items()}


class Rat:
    """Rato: lógica em physics.RatBody, aparência escolhida aqui."""

    def __init__(self, d):
        self.b = RatBody(d['xmin'], d['xmax'], d['y'], d['speed'])
        self.seed = random.randint(0, 99)

    def image(self, fr, fl):
        b = self.b
        A = fr if b.dir > 0 else fl
        if b.hit:
            return A['hit'][(b.hit // 5) % 2]
        if b.turn:
            return fr['turn'][0]
        if b.idle:
            return A['idle'][((b.t + self.seed) // 18) % 2]
        return A['walk'][((b.t + self.seed) // 5) % 4]


class Game:
    def __init__(self):
        pygame.display.init()
        pygame.font.init()
        self.win = pygame.display.set_mode((W * WINDOW_SCALE, H * WINDOW_SCALE), pygame.RESIZABLE)
        pygame.display.set_caption(TITLE)
        self.fullscreen = False
        self.screen = pygame.Surface((W, H)).convert()
        self.clock = pygame.time.Clock()
        self.view = (0, 0, 1.0)
        self.ui = UI()
        self.icons = self.ui.icons
        self.black = pygame.Surface((W, H))
        self.black.fill((0, 0, 0))
        self.dim = pygame.Surface((W, H))
        self.dim.fill((12, 8, 8))
        self.running = True
        self.t = 0
        self.jump_press = False
        self.hit_rects = []
        self.trans = None

        self.draw_loading("Preparando os sons...")
        self.audio = Audio()
        self.audio.prebuild('day')
        self.draw_loading("Desenhando o Canindé...")

        self.car = art.build_carolina()
        self.car_f = flipped(self.car)
        self.rat_fr = art.build_rat()
        self.rat_f = flipped(self.rat_fr)
        self.home = art.make_home(False)
        self.home_nook = art.make_home(True)
        self.scraps = art.make_scraps()
        self.fader = art.Fader()          # opacidade sem set_alpha (ver art.faded)
        self.glow = art.S(40, 40)
        for r, a in ((18, 22), (13, 34), (8, 48)):
            pygame.draw.circle(self.glow, (255, 226, 140, a), (20, 20), r)
        th = THEMES[1]
        self.menu_bg = art.make_background(th, 480 + 700)
        self.menu_tiles = art.make_tiles(th, 1)
        self.menu_ov = art.make_overlay(th)
        self.wind = 0.0

        self.state = 'menu'
        self.sel = 0
        self.menu_items = ["JOGAR", "CONTROLES", "SAIR"]
        self.pause_items = ["CONTINUAR", "REINICIAR FASE", "VOLTAR AO MENU"]
        self.coins_days = [0] * 5
        self.pages_found = [False] * 5
        self.idx = 1
        self.state_t = 0
        self.audio.play_music('day')
        pygame.mouse.set_visible(True)

    # ======================================================================
    # infraestrutura: janela, escala, transições
    # ======================================================================
    def present(self):
        win = pygame.display.get_surface()
        ww, wh = win.get_size()
        sc = min(ww / W, wh / H)
        tw, th = max(1, int(W * sc)), max(1, int(H * sc))
        ox, oy = (ww - tw) // 2, (wh - th) // 2
        self.view = (ox, oy, sc)
        win.fill((0, 0, 0))
        if (tw, th) == (W, H):
            win.blit(self.screen, (ox, oy))
        else:
            win.blit(pygame.transform.scale(self.screen, (tw, th)), (ox, oy))
        pygame.display.flip()

    def to_internal(self, pos):
        ox, oy, sc = self.view
        return (pos[0] - ox) / sc, (pos[1] - oy) / sc

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            pygame.display.set_mode((W * WINDOW_SCALE, H * WINDOW_SCALE), pygame.RESIZABLE)

    def draw_loading(self, msg):
        s = self.screen
        s.fill((28, 20, 18))
        self.ui.text(s, "QUARTO DE DESPEJO", W // 2, 100, 'l', OCHRE, 'c', 2)
        self.ui.text(s, msg, W // 2, 142, 's', CREAM, 'c')
        self.present()
        pygame.event.pump()

    def go(self, fn, out=18, inn=18):
        """Escurece a tela, executa fn() no escuro e clareia de novo."""
        if self.trans:
            return
        self.trans = {'phase': 'out', 't': 0, 'out': out, 'in': inn, 'fn': fn}

    def update_trans(self):
        tr = self.trans
        if not tr:
            return
        tr['t'] += 1
        if tr['phase'] == 'out' and tr['t'] >= tr['out']:
            tr['fn']()
            tr['phase'] = 'in'
            tr['t'] = 0
        elif tr['phase'] == 'in' and tr['t'] >= tr['in']:
            self.trans = None

    def draw_trans(self, s):
        tr = self.trans
        if not tr:
            return
        if tr['phase'] == 'out':
            a = 255 * min(1.0, tr['t'] / tr['out'])
        else:
            a = 255 * max(0.0, 1 - tr['t'] / tr['in'])
        if a > 0:
            self.black.set_alpha(int(a))
            s.blit(self.black, (0, 0))

    # ======================================================================
    # laço principal
    # ======================================================================
    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw(self.screen)
            self.present()
            self.clock.tick(FPS)
            self.t += 1
        pygame.quit()

    def handle_events(self):
        self.jump_press = False
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                self.running = False
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_F11:
                    self.toggle_fullscreen()
                    continue
                if e.key == pygame.K_m:
                    self.audio.toggle_mute()
                    continue
                if self.trans and self.trans['phase'] == 'out':
                    continue
                self.on_key(e.key)
            elif e.type == pygame.MOUSEMOTION:
                self.on_mouse(e.pos, False)
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                self.on_mouse(e.pos, True)

    def on_key(self, key):
        getattr(self, 'key_' + self.state)(key)

    def on_mouse(self, pos, click):
        if self.trans and self.trans['phase'] == 'out':
            return
        mx, my = self.to_internal(pos)
        hit = None
        for i, r in enumerate(self.hit_rects):
            if r.collidepoint(mx, my):
                hit = i
                break
        if hit is not None:
            if hit != self.sel and self.state in ('menu', 'pause', 'end'):
                self.sel = hit
                self.audio.play('select')
            if click:
                self.activate()
        elif click and self.state in ('controls', 'diary', 'summary', 'end'):
            self.on_key(pygame.K_RETURN)

    def update(self):
        frozen = self.trans is not None and self.trans['phase'] == 'out'
        if not frozen:
            getattr(self, 'update_' + self.state)()
        self.update_trans()

    def draw(self, s):
        self.hit_rects = []
        getattr(self, 'draw_' + self.state)(s)
        self.draw_trans(s)

    # ======================================================================
    # menu, controles, pausa
    # ======================================================================
    def activate(self):
        self.audio.play('confirm')
        if self.state == 'menu':
            if self.sel == 0:
                self.go(self.new_game, 24, 20)
            elif self.sel == 1:
                self.state = 'controls'
                self.state_t = 0
            else:
                self.running = False
        elif self.state == 'pause':
            if self.sel == 0:
                self.resume()
            elif self.sel == 1:
                self.go(lambda: self.load_level(self.idx))
            else:
                self.go(self.to_menu)
        elif self.state == 'end':
            if self.sel == 0:
                self.go(self.new_game, 24, 20)
            else:
                self.running = False

    def menu_nav(self, key, n):
        if key in (pygame.K_UP, pygame.K_w):
            self.sel = (self.sel - 1) % n
            self.audio.play('select')
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.sel = (self.sel + 1) % n
            self.audio.play('select')

    def key_menu(self, key):
        self.menu_nav(key, len(self.menu_items))
        if key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            self.activate()

    def update_menu(self):
        pass

    def key_controls(self, key):
        if key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_ESCAPE):
            self.audio.play('select')
            self.state = 'menu'

    def update_controls(self):
        pass

    def draw_ground_strip(self, s, tiles, camx, y=224):
        off = int(camx) % 16
        c0 = int(camx) // 16
        for i in range(32):
            c = c0 + i
            x = i * 16 - off
            s.blit(tiles['top'][(c * 7 + 3) % 4], (x, y))
            for r in (1, 2):
                s.blit(tiles['dirt'][(c * 5 + r * 3) % 4], (x, y + r * 16))

    def draw_scraps(self, s, amount):
        """Papéis levados pelo vento (só decoração, na tela)."""
        t = self.t
        n = 5 + int(amount * 9)
        for i in range(n):
            sp = 0.6 + 0.9 * amount + (i % 4) * 0.25
            x = (i * 97 + t * sp) % (W + 40) - 20
            y = 70 + (i * 41) % 130 + math.sin(t * 0.05 + i * 1.7) * 14
            s.blit(self.scraps[(t // 8 + i) % 2], (int(x), int(y)))

    def draw_menu_scene(self, s):
        t = self.t
        camx = 40 * (1 - math.cos(t * 0.0015))
        art.draw_background(s, self.menu_bg, camx, t)
        self.draw_ground_strip(s, self.menu_tiles, 0)
        s.blit(self.home_nook, (322, 224 - self.home_nook.get_height() + 1))
        for i, (kind, x) in enumerate((('paper', 226), ('can', 292), ('paper', 205))):
            im = self.icons[kind]
            bob = round(2 * math.sin(t * 0.07 + i * 2))
            s.blit(im, (x - im.get_width() // 2, 204 + bob))
        s.blit(self.car['idle'][(t // 22) % 4], (262 - 11, 224 - 29))
        self.draw_scraps(s, 0.35)
        s.blit(self.menu_ov, (0, 0))

    def draw_menu(self, s):
        self.draw_menu_scene(s)
        ui = self.ui
        s.blit(ui.box(412, 74), (34, 12))
        ui.text(s, "QUARTO DE DESPEJO", W // 2, 21, 't', OCHRE, 'c', 2)
        ui.text(s, "Uma jornada inspirada no diário de Carolina Maria de Jesus", W // 2, 62, 's', CREAM, 'c')
        for i, label in enumerate(self.menu_items):
            r = pygame.Rect(48, 112 + i * 30, 140, 23)
            self.hit_rects.append(r)
            ui.button(s, label, r, i == self.sel)
        ui.text(s, "ENTER: escolher   M: som   F11: tela cheia", W // 2, 257, 's', (236, 222, 184), 'c')

    def draw_controls(self, s):
        self.draw_menu_scene(s)
        ui = self.ui
        bw, bh = 360, 178
        bx, by = (W - bw) // 2, 30
        s.blit(ui.box(bw, bh), (bx, by))
        ui.text(s, "CONTROLES", W // 2, by + 11, 'l', OCHRE, 'c')
        y = by + 46
        for k, d in story.CONTROLS:
            ui.text(s, k, bx + 24, y, 'm', (255, 232, 160))
            ui.text(s, d, bx + 150, y + 1, 's', CREAM)
            y += 21
        if (self.t // 30) % 2 == 0:
            ui.text(s, "ENTER ou ESC para voltar", W // 2, by + bh - 17, 's', (236, 222, 184), 'c')

    def key_pause(self, key):
        if key == pygame.K_ESCAPE:
            self.resume()
            return
        self.menu_nav(key, len(self.pause_items))
        if key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            self.activate()

    def update_pause(self):
        pass

    def resume(self):
        self.state = 'play'
        pygame.mouse.set_visible(False)

    def draw_pause(self, s):
        self.draw_play(s)
        self.dim.set_alpha(140)
        s.blit(self.dim, (0, 0))
        ui = self.ui
        bw, bh = 220, 170
        bx, by = (W - bw) // 2, (H - bh) // 2
        s.blit(ui.box(bw, bh), (bx, by))
        ui.text(s, "PAUSADO", W // 2, by + 12, 'l', OCHRE, 'c')
        for i, label in enumerate(self.pause_items):
            r = pygame.Rect(bx + 32, by + 48 + i * 30, 156, 23)
            self.hit_rects.append(r)
            ui.button(s, label, r, i == self.sel)
        tip = story.TIPS[(self.idx + self.t // 600) % len(story.TIPS)]
        ui.text(s, tip, W // 2, by + bh - 20, 's', (214, 196, 160), 'c')

    # ======================================================================
    # começo de jogo e carregamento de fase
    # ======================================================================
    def new_game(self):
        self.coins_days = [0] * 5
        self.pages_found = [False] * 5
        self.load_level(1)

    def to_menu(self):
        self.state = 'menu'
        self.sel = 0
        self.audio.play_music('day')
        pygame.mouse.set_visible(True)

    def load_level(self, idx):
        self.draw_loading("Carregando o dia %d..." % idx)
        if idx == 5:
            self.audio.prebuild('end')
        self.idx = idx
        self.fader.clear()
        lv = Level(idx)
        self.lvl = lv
        th = lv.theme
        self.world = art.render_world(lv, art.make_tiles(th, idx), th)
        self.bg = art.make_background(th, lv.px_width)
        self.overlay = art.make_overlay(th)
        self.info = story.LEVELS[idx - 1]
        self.paper = self.build_diary(self.info)
        self.card = self.build_card(self.info)
        self.items = lv.items
        self.rats = [Rat(d) for d in lv.rats]
        self.p = Body(lv.start[0], lv.start[1] - PLAYER_H)
        self.spawn = (self.p.x, self.p.y)
        self.cp_on = [False] * len(lv.checkpoints)
        self.cp_idx = -1
        self.coins = 0
        self.hearts = MAX_HEARTS
        self.page_taken = False
        self.hurt_t = self.invuln = self.collect_t = self.land_t = 0
        self.coin_pulse = 0
        self.anim_t = 0.0
        self.anim = ('idle', 0)
        self.fx = []
        self.toast = None
        self.hint = None
        self.entering = False
        self.enter_t = 0
        self.nopage_t = -999
        self.card_t = 0
        self.diary_t = 0
        self.wind = float(th.get('wind', 0.0))
        self.cam = max(0.0, min(lv.px_width - W, self.p.cx - 200))
        self.state = 'play'
        self.audio.play_music('day')
        pygame.mouse.set_visible(False)

    def build_card(self, info):
        ui = self.ui
        w = max(230, ui.measure(info['name'], 'l')[0] + 36)
        card = ui.box(w, 60).copy()
        ui.text(card, info['day'], w // 2, 7, 's', OCHRE, 'c')
        ui.text(card, info['name'], w // 2, 18, 'l', CREAM, 'c')
        ui.text(card, info['date'], w // 2, 43, 's', (214, 196, 160), 'c')
        return card

    def build_diary(self, info):
        """Folha do diário já com o texto escrito (200+ px de papel envelhecido)."""
        ui = self.ui
        paper = art.make_diary_paper(300, 232, seed=self.idx * 7 + 3)
        pw = paper.get_width()
        ink, red = (52, 36, 28), (150, 56, 42)
        ui.text(paper, info['page_title'], pw // 2, 14, 'l', red, 'c', 0)
        ui.text(paper, "Diário de Carolina · Favela do Canindé, São Paulo", pw // 2, 39, 's', (120, 92, 66), 'c', 0)
        width = pw - 30 - 18
        lines, fs = [], 'd1'
        for fs in ('d1', 'd2', 'd3', 'd4'):
            font = ui.fonts[fs]
            lines = []
            for k, para in enumerate(info['page']):
                if k:
                    lines.append('')
                lines += ui.wrap(para, font, width)
            if len(lines) <= 13:
                break
        fh = ui.fonts[fs].get_height()
        y = 59
        for ln in lines:
            if ln:
                ui.text(paper, ln, 30, y - fh + 3, fs, ink, 'l', 0)
            y += 13
        return paper

    # ======================================================================
    # jogo
    # ======================================================================
    def key_play(self, key):
        if key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
            self.jump_press = True
        elif key == pygame.K_ESCAPE:
            self.state = 'pause'
            self.sel = 0
            self.audio.play('select')
            pygame.mouse.set_visible(True)

    def set_toast(self, s, frames=150):
        self.toast = [s, frames, frames]

    def fx_spark(self, x, y, col=(246, 218, 130)):
        self.fx.append({'k': 's', 'x': x, 'y': y, 't': 0, 'life': 16, 'c': col})

    def fx_text(self, s, x, y, col=(255, 236, 170)):
        self.fx.append({'k': 't', 's': s, 'x': x, 'y': y, 't': 0, 'life': 40, 'c': col})

    def update_play(self):
        lv, p = self.lvl, self.p
        self.card_t += 1
        keys = pygame.key.get_pressed()
        left = keys[pygame.K_a] or keys[pygame.K_LEFT]
        right = keys[pygame.K_d] or keys[pygame.K_RIGHT]
        held = keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]
        press = self.jump_press
        locked = self.hurt_t > 0
        gx, gy = lv.goal
        if self.entering:                       # entra em casa sozinha
            self.enter_t += 1
            left, press, held, locked = False, False, False, False
            right = p.cx < gx - 1 and self.enter_t < 150
            if not right and self.entering != 'done':
                self.entering = 'done'
                self.audio.play('done')
                self.go(self.finish_level, 30, 20)
        p.step(lv, left, right, press, held, locked)
        if p.jumped:
            self.audio.play('jump')
        if p.landed:
            if p.landed > 2.4:
                self.audio.play('land')
            self.land_t = 8

        if p.y > lv.H * TILE + 24 and not self.entering:
            lost = min(self.coins, 2)
            self.coins -= lost
            self.audio.play('fall')
            self.set_toast("Você caiu na vala. Voltando ao último ponto" + (" (-%d)" % lost if lost else ""))
            self.go(self.respawn, 16, 16)
            return

        pr = p.rect
        # coletáveis
        for it in self.items:
            if it['taken'] or abs(it['x'] - p.cx) > 16 or abs(it['y'] - (p.y + p.h / 2)) > 22:
                continue
            if overlap(pr, (it['x'] - 6, it['y'] - 6, 12, 12)):
                it['taken'] = True
                v = 1 if it['kind'] == 'paper' else 2
                self.coins += v
                self.coin_pulse = 10
                self.collect_t = 12
                self.audio.play(it['kind'])
                self.fx_spark(it['x'], it['y'])
                self.fx_text('+%d' % v, it['x'], it['y'] - 8)
        # página do diário
        px, py = lv.page
        if not self.page_taken and overlap(pr, (px - 6, py - 8, 12, 16)):
            self.page_taken = True
            self.pages_found[self.idx - 1] = True
            self.state = 'diary'
            self.diary_t = 0
            self.audio.play('page')
            self.fx_spark(px, py, (255, 236, 170))
        # checkpoints
        for i, (cx, cy) in enumerate(lv.checkpoints):
            if not self.cp_on[i] and overlap(pr, (cx - 10, cy - 24, 20, 24)):
                self.cp_on[i] = True
                if i > self.cp_idx:          # voltar atrás não apaga o progresso
                    self.cp_idx = i
                    self.spawn = (cx - p.w / 2, cy - p.h)
                self.audio.play('checkpoint')
                self.set_toast("Ponto salvo", 90)
                self.fx_spark(cx, cy - 20, (236, 130, 90))
        # saída (a casa)
        if not self.entering and overlap(pr, (gx - 8, gy - 30, 16, 30)):
            if self.page_taken:
                self.entering = True
                self.enter_t = 0
            elif self.t - self.nopage_t > 200:
                self.nopage_t = self.t
                self.set_toast("Antes de ir para casa, encontre a página do diário deste dia.", 200)
        # ratos
        for r in self.rats:
            b = r.b
            b.step(lv)
            if not b.alive or b.hit:
                continue
            rr = b.rect
            if overlap((pr[0] + 1, pr[1] + 2, pr[2] - 2, pr[3] - 2), rr):
                if p.vy > 0.6 and not p.on_ground and (p.y + p.h) - rr[1] < 10:
                    b.hit = 22
                    p.vy = -5.0 if held else -3.8
                    p.on_ground = False
                    self.audio.play('stomp')
                    self.fx_spark(b.x, b.y - 6, (210, 200, 190))
                elif self.invuln <= 0 and not self.entering:
                    self.hurt(b)
        # temporizadores
        if self.hurt_t:
            self.hurt_t -= 1
        if self.invuln:
            self.invuln -= 1
        if self.collect_t:
            self.collect_t -= 1
        if self.land_t:
            self.land_t -= 1
        if self.coin_pulse:
            self.coin_pulse -= 1
        if self.toast:
            self.toast[1] -= 1
            if self.toast[1] <= 0:
                self.toast = None
        # dica do tutorial
        self.hint = None
        for c0, c1, txt in HINTS.get(self.idx, ()):
            if c0 * TILE <= p.cx < c1 * TILE:
                self.hint = txt
        self.update_camera()
        self.update_anim()
        self.update_fx()

    def hurt(self, rat):
        p = self.p
        self.hearts -= 1
        lost = min(self.coins, 2)
        self.coins -= lost
        if lost:
            self.fx_text('-%d' % lost, p.cx, p.y - 6, (236, 130, 110))
        self.audio.play('hurt')
        self.hurt_t = HURT_FRAMES
        self.invuln = INVULN_FRAMES
        d = 1 if p.cx >= rat.x else -1
        p.vx = d * 2.0
        p.vy = -3.2
        p.on_ground = False
        if self.hearts <= 0:
            self.set_toast("Exausta, Carolina volta ao último ponto.")
            self.go(self.respawn, 22, 18)

    def respawn(self):
        p = self.p
        p.x, p.y = self.spawn
        p.vx = p.vy = 0.0
        p.on_ground = False
        self.hearts = MAX_HEARTS
        self.hurt_t = 0
        self.invuln = 70
        self.cam = max(0.0, min(self.lvl.px_width - W, p.cx - 200))

    def update_camera(self):
        p = self.p
        look = p.facing * 26 if abs(p.vx) > 0.3 else 0
        target = p.cx - 200 + look
        self.cam += (target - self.cam) * 0.1
        self.cam = max(0.0, min(self.lvl.px_width - W, self.cam))

    def update_anim(self):
        p = self.p
        if self.hurt_t > 0:
            key, i = 'hurt', ((HURT_FRAMES - self.hurt_t) // 6) % 2
        elif self.collect_t > 0 and p.on_ground:
            key, i = 'collect', min(2, (12 - self.collect_t) // 4)
        elif not p.on_ground:
            key, i = ('jump' if p.vy < 0 else 'fall'), (0 if abs(p.vy) > 1.5 else 1)
        elif self.land_t > 0 and abs(p.vx) < 0.6:
            key, i = 'land', (0 if self.land_t > 4 else 1)
        elif abs(p.vx) > 1.6:
            self.anim_t += 0.22
            key, i = 'run', int(self.anim_t) % 6
        elif abs(p.vx) > 0.12:
            self.anim_t += 0.08 + 0.06 * abs(p.vx)
            key, i = 'walk', int(self.anim_t) % 6
        else:
            self.anim_t += 0.04
            key, i = 'idle', int(self.anim_t) % 4
        self.anim = (key, i)

    def update_fx(self):
        for f in self.fx:
            f['t'] += 1
        self.fx = [f for f in self.fx if f['t'] < f['life']]

    # ======================================================================
    # desenho do jogo
    # ======================================================================
    def draw_play(self, s):
        lv, p, t, ui = self.lvl, self.p, self.t, self.ui
        camx = int(self.cam)
        art.draw_background(s, self.bg, camx, t)
        s.blit(self.world, (0, 0), (camx, 0, W, H))
        # casa: o fim do dia
        gx, gy = lv.goal
        s.blit(self.home, (gx - 37 - camx, gy - self.home.get_height() + 1))
        # bandeiras (checkpoints)
        for i, (cx, cy) in enumerate(lv.checkpoints):
            im = self.icons['cp1'][(t // 9) % 3] if self.cp_on[i] else self.icons['cp0']
            s.blit(im, (cx - 3 - camx, cy - 31))
        # página do diário
        if not self.page_taken:
            px, py = lv.page
            bob = round(2 * math.sin(t * 0.08))
            ga = 150 + int(105 * (0.5 + 0.5 * math.sin(t * 0.1)))
            self.fader.blit(s, self.glow, (px - 20 - camx, py - 22 + bob), ga)
            s.blit(self.icons['diary'], (px - 8 - camx, py - 11 + bob))
            for k in range(2):
                a = t * 0.06 + k * math.pi
                s.set_at((int(px - camx + 11 * math.cos(a)), int(py - 3 + bob + 8 * math.sin(a))), (255, 244, 200))
        # papéis e latas
        for it in self.items:
            if it['taken']:
                continue
            x = it['x'] - camx
            if x < -16 or x > W + 16:
                continue
            im = self.icons[it['kind']]
            bob = round(2 * math.sin(t * 0.07 + it['x'] * 0.13))
            s.blit(im, (x - im.get_width() // 2, it['y'] - im.get_height() // 2 + bob))
        # ratos
        for r in self.rats:
            b = r.b
            if not b.alive:
                continue
            x = int(b.x) - 9 - camx
            if -20 < x < W + 20:
                s.blit(r.image(self.rat_fr, self.rat_f), (x, int(b.y) - 10))
        # Carolina (pisca quando está invulnerável)
        if not (self.invuln > 0 and self.hurt_t == 0 and (t // 3) % 2 == 0):
            key, i = self.anim
            A = self.car if p.facing > 0 else self.car_f
            frames = A[key]
            s.blit(frames[i % len(frames)], (int(p.cx) - 11 - camx, int(p.y + p.h) - 29))
        # vento, efeitos, filtro de cor
        if self.wind > 0:
            self.draw_scraps(s, self.wind)
        self.draw_fx(s, camx)
        self.draw_overlay(s)
        # interface
        ui.hud(s, self)
        if self.hint and self.card_t > 200:
            ui.banner(s, self.hint, 246)
        if self.toast:
            a = min(255, int(255 * self.toast[1] / 20))
            ui.banner(s, self.toast[0], 226, a)
        if self.card_t < 200:
            a = min(255, self.card_t * 14, (200 - self.card_t) * 8)
            self.fader.blit(s, self.card, ((W - self.card.get_width()) // 2, 58), max(0, a))

    def draw_overlay(self, s):
        k = 1.0
        if self.idx == 5:                      # o dia vai escurecendo ao longo da fase
            k = 0.45 + 0.55 * min(1.0, self.p.cx / self.lvl.px_width)
        elif self.wind > 0.5:
            k = 0.92 + 0.08 * math.sin(self.t * 0.012)
        self.fader.blit(s, self.overlay, (0, 0), int(255 * k))

    def draw_fx(self, s, camx):
        for f in self.fx:
            x, y = f['x'] - camx, f['y']
            if f['k'] == 's':
                r = 2 + f['t'] * 0.5
                sz = 2 if f['t'] < 8 else 1
                for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1), (0, -1.5), (0, 1.5), (-1.5, 0), (1.5, 0)):
                    s.fill(f['c'], (int(x + dx * r), int(y + dy * r), sz, sz))
            else:
                self.ui.text(s, f['s'], x, y - f['t'] * 0.6, 's', f['c'], 'c')

    # ======================================================================
    # página do diário
    # ======================================================================
    def key_diary(self, key):
        if self.diary_t > 18 and key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_ESCAPE):
            self.audio.play('select')
            self.state = 'play'

    def update_diary(self):
        self.diary_t += 1
        self.update_fx()

    def draw_diary(self, s):
        self.draw_play(s)
        k = min(1.0, self.diary_t / 14)
        self.dim.set_alpha(int(170 * k))
        s.blit(self.dim, (0, 0))
        pw, ph = self.paper.get_size()
        y = (H - ph) // 2 - 6 + int(26 * (1 - k))
        self.fader.blit(s, self.paper, ((W - pw) // 2, y), int(255 * k))
        if self.diary_t > 18 and (self.t // 30) % 2 == 0:
            self.ui.text(s, "ENTER ou ESPAÇO para continuar", W // 2, H - 17, 's', (236, 222, 184), 'c')

    # ======================================================================
    # fim do dia
    # ======================================================================
    def finish_level(self):
        self.coins_days[self.idx - 1] = self.coins
        self.state = 'summary'
        self.state_t = 0
        pygame.mouse.set_visible(True)

    def key_summary(self, key):
        if self.state_t > 25 and key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            self.audio.play('confirm')
            if self.idx < 5:
                nxt = self.idx + 1
                self.go(lambda: self.load_level(nxt), 24, 20)
            else:
                self.go(self.start_ending, 40, 40)

    def update_summary(self):
        self.state_t += 1

    def draw_summary(self, s):
        ui = self.ui
        art.draw_background(s, self.bg, 160, self.t)
        s.blit(self.overlay, (0, 0))
        self.dim.set_alpha(120)
        s.blit(self.dim, (0, 0))
        bw, bh = 340, 206
        bx, by = (W - bw) // 2, (H - bh) // 2
        s.blit(ui.box(bw, bh), (bx, by))
        ui.text(s, "%s CONCLUÍDO" % self.info['day'], W // 2, by + 11, 'l', OCHRE, 'c')
        ui.text(s, self.info['name'], W // 2, by + 36, 's', CREAM, 'c')
        shown = min(self.coins, int(self.coins * min(1.0, self.state_t / 40)))
        s.blit(self.icons['coin'], (bx + 40, by + 58))
        ui.text(s, "Moedas coletadas: %d" % shown, bx + 58, by + 59, 'm', (255, 232, 160))
        s.blit(self.icons['page1'], (bx + 40, by + 82))
        ui.text(s, "Página do diário:", bx + 58, by + 79, 's', CREAM)
        if self.state_t > 20:
            ui.text(s, self.info['page_title'], bx + 58, by + 91, 's', (214, 196, 160))
        y = by + 114
        for ln in ui.wrap(self.info['end'], 's', bw - 56):
            ui.text(s, ln, bx + 28, y, 's', CREAM)
            y += 13
        if self.state_t > 25 and (self.t // 30) % 2 == 0:
            ui.text(s, "ENTER para continuar", W // 2, by + bh - 19, 's', (236, 222, 184), 'c')

    # ======================================================================
    # encerramento
    # ======================================================================
    def start_ending(self):
        self.draw_loading("Escrevendo as últimas linhas...")
        self.end_bg = art.make_background(art.ENDING_THEME, 480 + 800)
        self.end_tiles = art.make_tiles(art.ENDING_THEME, 9)
        self.end_ov = art.make_overlay(art.ENDING_THEME)
        self.stars = art.make_stars()
        self.end_pages = [
            {'title': story.ENDING[0]['title'], 'text': story.ENDING[0]['text'], 'table': True},
            story.ENDING[1],
            story.ENDING[2],
            {'title': "QUARTO DE DESPEJO", 'text': [story.CREDITS], 'final': True},
        ]
        self.end_page = 0
        self.end_cam = 0.0
        self.end_anim = 0.0
        self.sel = 0
        self.state = 'end'
        self.state_t = 0
        self.build_end_card()
        self.audio.play_music('end')
        pygame.mouse.set_visible(True)

    def build_end_card(self):
        ui = self.ui
        pg = self.end_pages[self.end_page]
        bw, bh = 392, 170
        card = ui.box(bw, bh).copy()
        ui.text(card, pg['title'], bw // 2, 11, 'l', OCHRE, 'c')
        y = 42
        for para in pg['text']:
            for ln in ui.wrap(para, 's', bw - 48):
                ui.text(card, ln, 24, y, 's', CREAM)
                y += 13
            y += 5
        if pg.get('table'):
            y += 2
            for i in range(5):
                ui.text(card, "Dia %d  %s" % (i + 1, story.LEVELS[i]['name'].title()), 24, y, 's', CREAM)
                card.blit(self.icons['coin'], (bw - 96, y - 1))
                ui.text(card, str(self.coins_days[i]), bw - 80, y, 's', (255, 232, 160))
                card.blit(self.icons['page1' if self.pages_found[i] else 'page0'], (bw - 44, y - 2))
                y += 14
        if pg.get('final'):
            total = sum(self.coins_days)
            ui.text(card, "Moedas na jornada: %d    Páginas: %d de 5" % (total, sum(self.pages_found)),
                    bw // 2, y + 2, 's', (255, 232, 160), 'c')
        self.end_card = card
        self.state_t = 0

    def key_end(self, key):
        final = self.end_pages[self.end_page].get('final')
        if final:
            self.menu_nav(key, 2)
        if key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE) and self.state_t > 15:
            if final:
                self.activate()
            else:
                self.audio.play('select')
                self.end_page += 1
                self.sel = 0
                self.build_end_card()

    def update_end(self):
        self.state_t += 1
        self.end_cam = min(800.0, self.end_cam + 0.25)
        walking = self.end_cam < 800.0
        self.end_anim += 0.045 if walking else 0.03

    def draw_end(self, s):
        t = self.t
        bg = self.end_bg
        s.blit(bg['sky'], (0, 0))
        for (x, y, ph, sz) in self.stars:
            v = int(150 + 105 * (0.5 + 0.5 * math.sin(t * 0.03 + ph)))
            s.fill((v, v, min(255, v + 10)), (x, y, sz, sz))
        for c in bg['clouds']:
            x = (c['x'] + t * c['v'] - self.end_cam * .04) % (480 + c['w']) - c['w']
            s.blit(c['s'], (int(x), c['y']))
        for key, f in (('far', bg['ff']), ('near', bg['nf'])):
            lay = bg[key]
            s.blit(lay, (-int(min(self.end_cam * f, lay.get_width() - 480)), 0))
        self.draw_ground_strip(s, self.end_tiles, self.end_cam)
        hx = 800 + 360 - self.end_cam
        if hx < W + 60:
            s.blit(self.home, (int(hx), 224 - self.home.get_height() + 1))
        walking = self.end_cam < 800.0
        key = 'walk' if walking else 'idle'
        n = len(self.car[key])
        s.blit(self.car[key][int(self.end_anim) % n], (150 - 11, 224 - 29))
        s.blit(self.end_ov, (0, 0))
        ui = self.ui
        a = min(255, self.state_t * 12)
        bx, by = (W - 392) // 2, 14
        self.fader.blit(s, self.end_card, (bx, by), a)
        pg = self.end_pages[self.end_page]
        if pg.get('final'):
            for i, label in enumerate(("JOGAR NOVAMENTE", "SAIR")):
                r = pygame.Rect(W // 2 - 80, by + 108 + i * 29, 160, 23)
                self.hit_rects.append(r)
                if a > 100:
                    ui.button(s, label, r, i == self.sel)
        elif self.state_t > 15 and (t // 30) % 2 == 0:
            ui.text(s, "ENTER para continuar", W // 2, by + 176, 's', (236, 222, 184), 'c')


def main():
    Game().run()
    sys.exit(0)
