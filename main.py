#!/usr/bin/env python
"""
Entry point principal para o projeto de Cronologia Bíblica.
Execute: python main.py ou uv run python main.py
"""

from src.cronologia_biblia.main import main

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"Erro: {e}. (Verifique se o Graphviz está instalado no sistema)")
