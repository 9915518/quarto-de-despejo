#!/usr/bin/env python3
"""Teste automático do jogo (sem janela): percorre menu, as 5 fases, coleta, dano,
checkpoints, queda, páginas do diário, pausa, tela final e "jogar novamente".

Uso:   python3 tools/smoke_test.py [--shots PASTA]

Usa os drivers "dummy" do SDL (não abre janela nem toca som). Se --shots for
informado, salva capturas de tela (PNG, 960x540) de cada tela importante.
"""
import os
import sys
import time

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)

import pygame  # noqa: E402

from game import Game  # noqa: E402
from settings import *  # noqa: E402,F401

HELD = set()


class _Keys:
    def __getitem__(self, k):
        return k in HELD


pygame.key.get_pressed = lambda: _Keys()

SHOTS = None
if '--shots' in sys.argv:
    SHOTS = sys.argv[sys.argv.index('--shots') + 1]
    os.makedirs(SHOTS, exist_ok=True)

FAILS = []
CHECKS = 0


def check(cond, msg):
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(msg)
        print('  FALHOU:', msg)


def step(g, n=1):
    for _ in range(n):
        g.handle_events()
        g.update()
        g.draw(g.screen)
        g.t += 1


def press(g, key, frames=1):
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))
    step(g, frames)


def wait_trans(g, limit=400):
    n = 0
    while g.trans and n < limit:
        step(g)
        n += 1
    return n < limit


def shot(g, name):
    if SHOTS:
        img = pygame.transform.scale(g.screen, (W * 2, H * 2))
        pygame.image.save(img, os.path.join(SHOTS, name + '.png'))


def teleport(g, x, y):
    g.p.x, g.p.y = x - g.p.w / 2, y - g.p.h / 2
    g.p.vx = g.p.vy = 0.0


def run():
    t0 = time.time()
    g = Game()
    print('Jogo criado em %.1fs' % (time.time() - t0))
    g.present()

    # ---- menu --------------------------------------------------------
    step(g, 10)
    shot(g, '01_menu')
    check(g.state == 'menu' and len(g.hit_rects) == 3, 'menu com 3 botões')
    press(g, pygame.K_DOWN)
    check(g.sel == 1, 'seta para baixo move a seleção')
    press(g, pygame.K_RETURN)
    check(g.state == 'controls', 'CONTROLES abre a tela de controles')
    step(g, 5)
    shot(g, '02_controles')
    press(g, pygame.K_ESCAPE)
    check(g.state == 'menu', 'ESC volta ao menu')
    press(g, pygame.K_m)
    press(g, pygame.K_m)
    press(g, pygame.K_F11)
    press(g, pygame.K_F11)
    g.sel = 0
    press(g, pygame.K_RETURN)
    check(wait_trans(g) and g.state == 'play' and g.idx == 1, 'JOGAR inicia a fase 1')

    # ---- movimento e pulo ---------------------------------------------
    step(g, 30)
    shot(g, '03_fase1_inicio')
    x0 = g.p.x
    HELD.add(pygame.K_d)
    step(g, 90)
    HELD.discard(pygame.K_d)
    check(g.p.x > x0 + 40, 'personagem anda para a direita (%.0f px)' % (g.p.x - x0))
    step(g, 30)
    col = int(g.p.cx // TILE)
    check(g.p.on_ground and abs(g.p.y + g.p.h - g.lvl.surf(col) * TILE) < 1.0, 'personagem pisa no chão sem atravessar')
    HELD.add(pygame.K_SPACE)
    press(g, pygame.K_SPACE)
    check(g.p.vy < 0 and not g.p.on_ground, 'pulo funciona')
    top = g.p.y
    for _ in range(40):
        step(g)
        top = min(top, g.p.y)
    HELD.discard(pygame.K_SPACE)
    check(g.p.on_ground, 'personagem volta ao chão depois do pulo')

    # ---- as cinco fases --------------------------------------------------
    for idx in range(1, 6):
        print('Fase %d' % idx)
        if g.idx != idx or g.state != 'play':
            g.load_level(idx)
        lv = g.lvl
        g.invuln = 10 ** 6
        step(g, 5)
        # captura no meio da fase
        teleport(g, lv.px_width * 0.42, (lv.surf(int(lv.W * .42)) or 14) * TILE - 12)
        g.cam = max(0, min(lv.px_width - W, g.p.cx - 200))
        g.card_t = 300
        step(g, 12)
        shot(g, '1%d_fase%d_meio' % (idx, idx))
        g.load_level(idx)
        lv = g.lvl
        g.invuln = 10 ** 6
        step(g, 3)

        # coletáveis: papel = 1, lata = 2
        expect = sum(1 if it['kind'] == 'paper' else 2 for it in g.items)
        for it in g.items:
            teleport(g, it['x'], it['y'])
            g.p.on_ground = False
            step(g)
            if not it['taken']:
                check(False, 'item não coletado em (%d,%d)' % (it['x'], it['y']))
        check(all(it['taken'] for it in g.items), 'todos os itens da fase %d coletados' % idx)
        check(g.coins == expect, 'moedas da fase %d: %d (esperado %d)' % (idx, g.coins, expect))
        g.invuln = 10 ** 6

        # checkpoints
        for i, (cx, cy) in enumerate(lv.checkpoints):
            teleport(g, cx, cy - 14)
            step(g)
        check(all(g.cp_on), 'checkpoints ativados')
        check(abs(g.spawn[0] - (lv.checkpoints[-1][0] - g.p.w / 2)) < 1, 'ponto de retorno é o último checkpoint')

        # saída sem a página: não pode terminar
        gx, gy = lv.goal
        teleport(g, gx, gy - 12)
        step(g, 5)
        check(not g.entering and g.toast is not None, 'sem a página, a saída avisa e não termina o dia')

        # dano por rato
        r = g.rats[0]
        g.invuln = 0
        g.hearts = MAX_HEARTS
        teleport(g, r.b.x, r.b.y - 10)
        step(g)
        check(g.hearts == MAX_HEARTS - 1 and g.invuln > 0 and g.hurt_t > 0, 'rato causa dano e invulnerabilidade')
        shot(g, '1%d_fase%d_dano' % (idx, idx))
        hearts_after = g.hearts
        step(g, 5)
        check(g.hearts == hearts_after, 'sem dano repetido durante a invulnerabilidade')
        # pisar no rato
        r2 = g.rats[-1]
        g.hurt_t = 0
        g.p.x = r2.b.x - g.p.w / 2
        g.p.y = r2.b.y - 7 - g.p.h + 4
        g.p.vy = 2.0
        g.p.vx = 0.0
        g.p.on_ground = False
        step(g)
        check(r2.b.hit > 0 and g.p.vy < 0, 'pisar no rato o espanta')
        step(g, 40)
        check(not r2.b.alive, 'rato espantado some')

        # queda numa vala volta ao checkpoint
        g.invuln = 0
        g.coins_before = g.coins
        teleport(g, 100, lv.H * TILE + 40)
        step(g, 2)
        check(g.trans is not None, 'queda inicia transição')
        wait_trans(g)
        check(abs(g.p.x - g.spawn[0]) < 1 and g.hearts == MAX_HEARTS, 'queda volta ao checkpoint')
        check(g.coins == max(0, g.coins_before - 2), 'queda custa até 2 moedas')

        # página do diário abre e fecha
        px, py = lv.page
        teleport(g, px, py)
        g.p.on_ground = False
        step(g)
        check(g.state == 'diary' and g.page_taken, 'página do diário abre')
        step(g, 30)
        shot(g, '2%d_fase%d_diario' % (idx, idx))
        press(g, pygame.K_RETURN)
        check(g.state == 'play', 'página do diário fecha e o jogo continua')

        # final do dia
        g.invuln = 10 ** 6
        teleport(g, gx - 40, gy - 12)
        g.p.on_ground = False
        step(g, 2)
        n = 0
        while g.state == 'play' and n < 600:
            HELD.add(pygame.K_d) if False else None
            step(g)
            n += 1
        # toque na saída
        if g.state == 'play':
            teleport(g, gx, gy - 12)
            step(g, 3)
            n = 0
            while g.state == 'play' and n < 600:
                step(g)
                n += 1
        wait_trans(g)
        check(g.state == 'summary', 'fase %d termina na tela de resumo' % idx)
        step(g, 50)
        shot(g, '3%d_fase%d_resumo' % (idx, idx))
        check(g.coins_days[idx - 1] == g.coins, 'moedas do dia registradas')
        press(g, pygame.K_RETURN)
        wait_trans(g)
        if idx < 5:
            check(g.state == 'play' and g.idx == idx + 1, 'ENTER leva à fase %d' % (idx + 1))
            check(g.coins == 0, 'contador de moedas reinicia a cada dia')
        else:
            check(g.state == 'end', 'após a fase 5 vem a tela final')

    # ---- tela final --------------------------------------------------------
    step(g, 40)
    shot(g, '40_final_pag1')
    for k in range(3):
        step(g, 20)
        press(g, pygame.K_RETURN)
        step(g, 20)
        shot(g, '4%d_final_pag%d' % (k + 1, k + 2))
    check(g.end_pages[g.end_page].get('final'), 'chegou à página final')
    press(g, pygame.K_DOWN)
    press(g, pygame.K_UP)
    check(g.sel == 0, 'seleção dos botões finais')
    press(g, pygame.K_RETURN)
    check(wait_trans(g) and g.state == 'play' and g.idx == 1 and g.coins == 0, 'JOGAR NOVAMENTE recomeça')

    # ---- pausa -------------------------------------------------------------
    step(g, 5)
    press(g, pygame.K_ESCAPE)
    check(g.state == 'pause', 'ESC pausa')
    step(g, 3)
    shot(g, '50_pausa')
    press(g, pygame.K_ESCAPE)
    check(g.state == 'play', 'ESC retoma')
    press(g, pygame.K_ESCAPE)
    press(g, pygame.K_DOWN)
    press(g, pygame.K_RETURN)
    wait_trans(g)
    check(g.state == 'play' and g.coins == 0 and g.p.x < 100, 'REINICIAR FASE funciona')
    press(g, pygame.K_ESCAPE)
    press(g, pygame.K_DOWN)
    press(g, pygame.K_DOWN)
    press(g, pygame.K_RETURN)
    wait_trans(g)
    check(g.state == 'menu', 'VOLTAR AO MENU funciona')

    # set_alpha em superfície com transparência por pixel causa quadrado preto / filtro
    # cobrindo a tela em alguns Pygame/SDL. Só as superfícies opacas abaixo podem usá-lo.
    import re
    permitidos = {'self.black', 'self.dim'}
    for nome in ('game.py', 'ui.py', 'art.py', 'audio.py'):
        with open(os.path.join(ROOT, nome), encoding='utf-8') as f:
            for n, linha in enumerate(f, 1):
                for m in re.finditer(r'([\w.]+)\.set_alpha\(', linha):
                    if not linha.lstrip().startswith(('#', '"', "'")):
                        check(m.group(1) in permitidos,
                              '%s:%d usa set_alpha em %s (use art.faded / Fader)' % (nome, n, m.group(1)))

    print('\n%d verificações, %d falha(s). Tempo total %.1fs.' % (CHECKS, len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(run())
