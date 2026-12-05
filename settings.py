"""Constantes globais do jogo Quarto de Despejo."""

W, H = 480, 270            # resolução interna (pixel art)
TILE = 16
FPS = 60
TITLE = "Quarto de Despejo"
WINDOW_SCALE = 2           # janela inicial 960x540

# ---- física (unidades: pixels e quadros a 60 fps) -------------------------
GRAVITY = 0.36
MAX_FALL = 7.4
JUMP_V = -6.0              # altura máxima do pulo ~ 50 px (3 tiles)
JUMP_CUT = -2.4            # soltar o botão corta o pulo
MAX_SPEED = 2.0
ACC_GROUND = 0.17
ACC_AIR = 0.12
FRIC_GROUND = 0.22
FRIC_AIR = 0.03
TURN_BOOST = 1.7           # curva mais rápida no chão (sem "gelo")
COYOTE = 6                 # tolerância ao sair da plataforma (quadros)
JUMP_BUFFER = 6            # tolerância ao apertar pulo antes de pousar

PLAYER_W, PLAYER_H = 10, 22

# ---- jogo -----------------------------------------------------------------
MAX_HEARTS = 3
INVULN_FRAMES = 100
HURT_FRAMES = 26
LEVEL_ROWS = 17            # 17 * 16 = 272 px de altura de mundo
BASE_ROW = 14              # linha do chão "padrão" (superfície em y = 224)

# ---- cores da interface ----------------------------------------------------
INK = (52, 36, 28)
CREAM = (238, 226, 192)
OCHRE = (222, 172, 80)
WOOD_D = (58, 40, 32)
WOOD_M = (110, 78, 52)
WOOD_L = (160, 120, 80)
RED = (200, 78, 62)
