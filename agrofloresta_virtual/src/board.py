# -*- coding: utf-8 -*-
"""
Modulo do Tabuleiro.
Gerencia o estado e o desenho do tabuleiro 8x8 do jogo Agrofloresta Virtual.
O tabuleiro contem um caminho serpentinado de 43 casas e celulas decorativas.
"""

import pygame
from .config import (
    TAMANHO_CELULA, LINHAS, COLUNAS, OFFSET_X, OFFSET_Y,
    CAMINHO_COORDS, TIPOS_CAMINHO, CORES_CASAS,
    TIPO_DECORATIVO, BRANCO, PRETO, DOURADO,
)
from .asset_generator import tile_surface, peao_surface, barra_progresso


class Casa:
    """Representa uma casa (celula) do tabuleiro."""

    def __init__(self, col: int, linha: int, tipo: str, indice_caminho: int = -1):
        self.col = col
        self.linha = linha
        self.tipo = tipo
        # -1 = casa fora do caminho (decorativa)
        self.indice_caminho = indice_caminho
        # Estado: se o jogador ja visitou esta casa
        self.visitada = False
        # Recurso disponivel para coleta (resetado apos uso)
        self.recurso_disponivel = True
        # Pixel x/y do canto superior esquerdo da celula
        self.px = OFFSET_X + col * TAMANHO_CELULA
        self.py = OFFSET_Y + linha * TAMANHO_CELULA
        # Retangulo para deteccao de clique/hover
        self.rect = pygame.Rect(self.px, self.py, TAMANHO_CELULA, TAMANHO_CELULA)

    def centro(self):
        """Retorna o ponto central (px, py) da casa em pixels."""
        return (self.px + TAMANHO_CELULA // 2, self.py + TAMANHO_CELULA // 2)

    def esta_no_caminho(self) -> bool:
        return self.indice_caminho >= 0


class Tabuleiro:
    """
    Tabuleiro 8x8 com:
    - 43 casas no caminho principal
    - 21 casas decorativas (fora do caminho)
    Gerencia o estado das casas e o desenho completo do tabuleiro.
    """

    def __init__(self):
        # grade[linha][col] -> Casa
        self.grade: list[list[Casa]] = []
        # Lista ordenada das casas do caminho (indice 0 ao 42)
        self.caminho: list[Casa] = []
        self._construir_grade()
        self._construir_setas_caminho()

    # ─────────────────────────────────────────────────────────────────────
    # INICIALIZACAO
    # ─────────────────────────────────────────────────────────────────────

    def _construir_grade(self):
        """Constroi a grade 8x8 atribuindo tipos a cada casa."""
        # Mapeia coordenadas do caminho para seus indices
        mapa_caminho: dict[tuple, int] = {
            coord: idx for idx, coord in enumerate(CAMINHO_COORDS)
        }

        self.grade = []
        for linha in range(LINHAS):
            row: list[Casa] = []
            for col in range(COLUNAS):
                coord = (col, linha)
                if coord in mapa_caminho:
                    idx = mapa_caminho[coord]
                    tipo = TIPOS_CAMINHO[idx]
                    casa = Casa(col, linha, tipo, idx)
                else:
                    casa = Casa(col, linha, TIPO_DECORATIVO, -1)
                row.append(casa)
            self.grade.append(row)

        # Monta a lista ordenada do caminho
        self.caminho = [None] * len(CAMINHO_COORDS)
        for linha in range(LINHAS):
            for col in range(COLUNAS):
                casa = self.grade[linha][col]
                if casa.indice_caminho >= 0:
                    self.caminho[casa.indice_caminho] = casa

    def _construir_setas_caminho(self):
        """Pre-calcula as setas de direcao entre casas consecutivas do caminho."""
        self.setas: list[tuple] = []
        for i in range(len(self.caminho) - 1):
            c_atual = self.caminho[i]
            c_prox  = self.caminho[i + 1]
            cx1, cy1 = c_atual.centro()
            cx2, cy2 = c_prox.centro()
            self.setas.append((cx1, cy1, cx2, cy2))

    # ─────────────────────────────────────────────────────────────────────
    # CONSULTAS
    # ─────────────────────────────────────────────────────────────────────

    def casa_atual(self, posicao: int) -> Casa:
        """Retorna a casa do caminho na posicao informada."""
        return self.caminho[posicao]

    def total_casas(self) -> int:
        return len(self.caminho)

    def marcar_visitada(self, posicao: int):
        self.caminho[posicao].visitada = True

    def recurso_esta_disponivel(self, posicao: int) -> bool:
        return self.caminho[posicao].recurso_disponivel

    def usar_recurso(self, posicao: int):
        """Marca o recurso da casa como consumido nesta visita."""
        self.caminho[posicao].recurso_disponivel = False

    def reiniciar_recursos(self):
        """Reseta os recursos de todas as casas (inicio de nova partida)."""
        for linha in self.grade:
            for casa in linha:
                casa.recurso_disponivel = True
                casa.visitada = False

    # ─────────────────────────────────────────────────────────────────────
    # DESENHO
    # ─────────────────────────────────────────────────────────────────────

    def desenhar(
        self,
        tela: pygame.Surface,
        posicao_jogador: int,
        direcao_jogador: str = "norte",
        casa_destacada: int = -1,
    ):
        """Desenha o tabuleiro completo, incluindo peao e destaques."""
        self._desenhar_linhas_caminho(tela)
        self._desenhar_casas(tela, posicao_jogador, casa_destacada)
        self._desenhar_numeracao(tela)
        self._desenhar_peao(tela, posicao_jogador, direcao_jogador)

    def _desenhar_linhas_caminho(self, tela: pygame.Surface):
        """Desenha linhas conectando as casas do caminho (como trilha)."""
        for (x1, y1, x2, y2) in self.setas:
            pygame.draw.line(tela, (220, 200, 100), (x1, y1), (x2, y2), 3)

    def _desenhar_casas(
        self,
        tela: pygame.Surface,
        posicao_jogador: int,
        casa_destacada: int,
    ):
        """Desenha todas as casas da grade."""
        for linha in self.grade:
            for casa in linha:
                surf = tile_surface(casa.tipo)
                tela.blit(surf, (casa.px, casa.py))

                # Borda para casa do caminho
                if casa.esta_no_caminho():
                    borda_cor = (200, 180, 80)
                    if casa.indice_caminho == posicao_jogador:
                        borda_cor = (255, 255, 50)  # casa atual: amarelo brilhante
                        pygame.draw.rect(tela, borda_cor, casa.rect, 3)
                    elif casa.indice_caminho == casa_destacada:
                        borda_cor = (80, 200, 255)  # destaque: azul
                        pygame.draw.rect(tela, borda_cor, casa.rect, 3)
                    elif casa.visitada:
                        # Overlay semitransparente para indicar ja visitada
                        overlay = pygame.Surface(
                            (TAMANHO_CELULA, TAMANHO_CELULA), pygame.SRCALPHA
                        )
                        overlay.fill((0, 0, 0, 50))
                        tela.blit(overlay, (casa.px, casa.py))
                        pygame.draw.rect(tela, (150, 140, 70), casa.rect, 1)
                    else:
                        pygame.draw.rect(tela, borda_cor, casa.rect, 1)
                else:
                    # Borda sutil para casas decorativas
                    pygame.draw.rect(tela, (30, 80, 30), casa.rect, 1)

    def _desenhar_numeracao(self, tela: pygame.Surface):
        """Desenha numero de posicao nas casas do caminho (pequeno, no canto)."""
        fnt = pygame.font.SysFont("arial", 8)
        for casa in self.caminho:
            if casa is None:
                continue
            num = str(casa.indice_caminho)
            txt = fnt.render(num, True, (220, 220, 180))
            tela.blit(txt, (casa.px + 2, casa.py + 2))

    def _desenhar_peao(
        self, tela: pygame.Surface, posicao: int, direcao: str
    ):
        """Desenha o peao do jogador sobre a casa atual."""
        casa = self.caminho[posicao]
        surf_peao = peao_surface(direcao)
        t = TAMANHO_CELULA
        off = (t - surf_peao.get_width()) // 2
        # Posiciona centralizado na celula, um pouco acima
        px = casa.px + off
        py = casa.py + off - 4
        tela.blit(surf_peao, (px, py))
