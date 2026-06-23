# -*- coding: utf-8 -*-
"""
AGROFLORESTA VIRTUAL - Faça o Seu Jogo
Ponto de entrada principal do jogo.

Para executar:
    python main.py

Requisitos:
    pip install pygame

Desenvolvido por: Julio Cesar Valera
Projeto educacional - CIEBP 2026
"""

import pygame
import sys
import os

# Garante que o diretorio do script seja o diretorio de trabalho
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Adiciona o diretorio do projeto ao sys.path para importacoes relativas funcionarem
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.game import Jogo
from src.config import LARGURA, ALTURA, FPS, TITULO


def gerar_icone_janela() -> pygame.Surface:
    """Gera o icone da janela programaticamente (arvore simples)."""
    ico = pygame.Surface((32, 32))
    ico.fill((22, 60, 22))
    # Tronco
    pygame.draw.rect(ico, (90, 55, 20), (13, 20, 6, 10))
    # Copa
    pygame.draw.circle(ico, (50, 140, 50), (16, 14), 12)
    pygame.draw.circle(ico, (70, 170, 60), (16, 12), 9)
    return ico


def main():
    """Funcao principal: inicializa o pygame e executa o loop do jogo."""
    pygame.init()
    try:
        pygame.mixer.init()
    except pygame.error as exc:
        print(f"[aviso] Audio indisponivel: {exc}")

    # Configuracao da janela
    # pygame.SCALED: conteudo 1200x750 e escalado automaticamente
    # para preencher qualquer resolucao/tela cheia sem alterar coords do mouse
    tela = pygame.display.set_mode((LARGURA, ALTURA), pygame.RESIZABLE | pygame.SCALED)
    pygame.display.set_caption(TITULO)
    pygame.display.set_icon(gerar_icone_janela())

    clock = pygame.time.Clock()

    # Cria a instancia principal do jogo
    jogo = Jogo(tela)

    print("=" * 60)
    print(" AGROFLORESTA VIRTUAL - Faça o Seu Jogo")
    print(" Versao 1.0.0  |  CIEBP 2026")
    print(" Desenvolvido por: Julio Cesar Valera")
    print("=" * 60)
    print(" Iniciando... Use F11 para alternar fullscreen.")
    print()

    # Loop principal
    while True:
        dt = clock.tick(FPS) / 1000.0   # delta time em segundos

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            jogo.processar_evento(event)

        jogo.atualizar(dt)
        jogo.desenhar()

        pygame.display.flip()


if __name__ == "__main__":
    main()
