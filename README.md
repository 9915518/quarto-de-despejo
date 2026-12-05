# QUARTO DE DESPEJO
Jogo de plataforma 2D em pixel art inspirado no diário de Carolina Maria de Jesus.
Cinco dias, cinco páginas do diário, ratos, papéis e latas. Python + Pygame, sem outras dependências.

## Instalar e jogar
```
python -m pip install pygame      # Python 3.8+ e Pygame 2.x
python main.py                    # Linux: python3 main.py | Windows: py main.py
```
Todos os sprites, cenários e sons são gerados por código ao iniciar (a primeira abertura leva alguns segundos).

## Controles
| Tecla | Ação |
|---|---|
| A / D ou setas | andar |
| ESPAÇO (W / seta ↑) | pular; segure para pular mais alto |
| ESC | pausar |
| ENTER / ESPAÇO | avançar páginas e telas |
| M | liga/desliga o som |
| F11 | tela cheia |

## Regras
- Papel = 1 moeda, lata = 2. O contador (canto superior direito) reinicia a cada dia.
- Tocar em um rato tira 1 coração e até 2 moedas; pular em cima dele o espanta. Sem corações, volta ao último checkpoint (bandeira).
- Cair numa vala volta ao checkpoint e custa até 2 moedas.
- Encontre a página do diário de cada fase e depois entre em casa para encerrar o dia.

## Fidelidade literária
As páginas resumem episódios documentados de *Quarto de Despejo* (início do diário em 15/07/1955; 13/05/1958, a fome como "escravidão atual"; a imagem da favela como quarto de despejo; o parque infantil e o encontro com Audálio Dantas em 1958; a publicação em agosto de 1960). Textos originais, sem trechos do livro. Onde o dia exato não foi confirmado, o jogo mostra só o período.

## Estrutura
`main.py` entrada · `game.py` estados/jogo · `physics.py` física · `levels.py` fases · `art.py` pixel art · `ui.py` HUD · `audio.py` sons sintetizados · `story.py` textos · `tools/` verificadores.

## Testes
```
python3 tools/verify_levels.py     # prova por simulação que as 5 fases podem ser completadas (não precisa de pygame)
python3 tools/smoke_test.py        # percorre menu, 5 fases, diário, pausa e tela final, sem janela
python3 tools/export_assets.py     # exporta PNGs para assets/
```
