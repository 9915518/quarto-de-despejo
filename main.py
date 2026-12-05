#!/usr/bin/env python3
"""Quarto de Despejo - ponto de entrada.

Execute:  python main.py      (Linux)   |   py main.py   (Windows)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)

try:
    import pygame  # noqa: F401
except ImportError:
    print("O Pygame não está instalado.\n"
          "Instale com:  python -m pip install pygame\n"
          "(no Linux, se necessário:  python3 -m pip install pygame)")
    sys.exit(1)

from game import main  # noqa: E402

if __name__ == '__main__':
    main()
