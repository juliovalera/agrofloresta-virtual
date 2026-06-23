# -*- coding: utf-8 -*-
"""
Gerador de assets visuais do jogo.
Todos os graficos sao criados por codigo (sem imagens externas).
Usa apenas primitivas do pygame: circulos, retangulos, poligonos e linhas.
"""

import pygame
import math
from .config import TAMANHO_CELULA, CORES_CASAS

# Cache: evita recriar superficies a cada quadro
_cache: dict = {}


def _fonte(tamanho: int) -> pygame.font.Font:
    """Retorna fonte do sistema adequada para o tamanho solicitado."""
    for nome in ("arial", "segoeui", "calibri", "freesansbold", ""):
        try:
            f = pygame.font.SysFont(nome, tamanho, bold=True)
            if f:
                return f
        except Exception:
            pass
    return pygame.font.Font(None, tamanho)


# ─────────────────────────────────────────────────────────────────────────────
# TILES DO TABULEIRO
# ─────────────────────────────────────────────────────────────────────────────

def tile_surface(tipo: str) -> pygame.Surface:
    """Retorna (com cache) a superfice visual de uma casa do tipo indicado."""
    if tipo in _cache:
        return _cache[tipo]
    s = _criar_tile(tipo)
    _cache[tipo] = s
    return s


def _criar_tile(tipo: str) -> pygame.Surface:
    """Cria a superfice visual de uma casa do tabuleiro."""
    t = TAMANHO_CELULA
    surf = pygame.Surface((t, t))
    cor = CORES_CASAS.get(tipo, (100, 100, 100))
    surf.fill(cor)

    # Sombra interna sutil (borda escurecida)
    sombra = tuple(max(0, c - 40) for c in cor)
    pygame.draw.rect(surf, sombra, surf.get_rect(), 3)

    # Icone especifico por tipo
    desenho = {
        "inicio":           _icone_inicio,
        "floresta":         _icone_floresta,
        "agua":             _icone_agua,
        "solo_fertil":      _icone_solo,
        "plantio":          _icone_plantio,
        "cultivo":          _icone_cultivo,
        "animais":          _icone_animais,
        "mercado":          _icone_mercado,
        "desafio":          _icone_desafio,
        "evento_ambiental": _icone_evento,
        "degradacao":       _icone_degradacao,
        "compostagem":      _icone_compostagem,
        "recuperacao":      _icone_recuperacao,
        "final":            _icone_final,
        "decorativo":       _icone_decorativo,
    }
    fn = desenho.get(tipo)
    if fn:
        fn(surf, t)

    # Rotulo do tipo na parte inferior (8 px de altura)
    rotulos = {
        "inicio": "INÍCIO", "floresta": "FLORESTA", "agua": "ÁGUA",
        "solo_fertil": "SOLO", "plantio": "PLANTIO", "cultivo": "CULTIVO",
        "animais": "ANIMAIS", "mercado": "MERCADO", "desafio": "DESAFIO",
        "evento_ambiental": "EVENTO", "degradacao": "DEGRAD.",
        "compostagem": "COMPOST", "recuperacao": "RECUP.",
        "final": "CHEGADA", "decorativo": "",
    }
    label = rotulos.get(tipo, "")
    if label:
        fnt = _fonte(9)
        txt = fnt.render(label, True, (255, 255, 255))
        # fundo semitransparente para legibilidade
        bg = pygame.Surface((txt.get_width() + 4, txt.get_height() + 2))
        bg.set_alpha(160)
        bg.fill((0, 0, 0))
        bx = (t - bg.get_width()) // 2
        surf.blit(bg, (bx, t - bg.get_height() - 1))
        surf.blit(txt, (bx + 2, t - txt.get_height() - 2))

    return surf


# ─────────────────────────────────────────────────────────────────────────────
# ICONES DE CADA TIPO DE CASA
# ─────────────────────────────────────────────────────────────────────────────

def _icone_inicio(s, t):
    """Casa inicial: icone de casa (triangulo + retangulo)."""
    cx = t // 2
    # Telhado (triangulo amarelo)
    pts = [(cx, 8), (cx - 18, 32), (cx + 18, 32)]
    pygame.draw.polygon(s, (220, 120, 20), pts)
    # Corpo da casa (retangulo marrom claro)
    pygame.draw.rect(s, (200, 160, 80), (cx - 14, 32, 28, 20))
    # Porta
    pygame.draw.rect(s, (110, 70, 20), (cx - 5, 40, 10, 12))


def _icone_floresta(s, t):
    """Floresta: duas arvores (circulo verde + tronco marrom)."""
    for (ox, oy, r) in [(t // 3, 22, 12), (2 * t // 3, 18, 10)]:
        pygame.draw.rect(s, (101, 67, 33), (ox - 3, oy + r - 2, 5, 10))
        pygame.draw.circle(s, (60, 160, 50), (ox, oy), r)
        pygame.draw.circle(s, (40, 130, 35), (ox, oy), r, 2)


def _icone_agua(s, t):
    """Agua: gota d'agua azul."""
    cx = t // 2
    # Gota: circulo inferior + triangulo superior
    pygame.draw.circle(s, (200, 235, 255), (cx, 36), 14)
    pts = [(cx, 8), (cx - 10, 28), (cx + 10, 28)]
    pygame.draw.polygon(s, (200, 235, 255), pts)
    # Reflexo interno
    pygame.draw.circle(s, (150, 210, 250), (cx - 4, 32), 4)


def _icone_solo(s, t):
    """Solo fertil: camadas de terra + broto."""
    # Camadas de terra
    pygame.draw.rect(s, (100, 65, 25), (8, 36, t - 16, 8))
    pygame.draw.rect(s, (130, 88, 35), (8, 44, t - 16, 7))
    # Broto emergindo
    pygame.draw.line(s, (80, 170, 50), (t // 2, 34), (t // 2, 14), 3)
    pygame.draw.circle(s, (100, 200, 60), (t // 2, 13), 7)
    pygame.draw.circle(s, (60, 160, 40), (t // 2 - 7, 20), 5)
    pygame.draw.circle(s, (60, 160, 40), (t // 2 + 7, 20), 5)


def _icone_plantio(s, t):
    """Plantio: tres mudas pequenas enfileiradas."""
    for i, ox in enumerate([t // 4, t // 2, 3 * t // 4]):
        alt = 12 + (i % 2) * 4
        pygame.draw.line(s, (90, 160, 50), (ox, 48), (ox, alt + 15), 2)
        pygame.draw.circle(s, (120, 200, 65), (ox, alt + 7), 7)
        # Folhinhas
        pygame.draw.ellipse(s, (100, 180, 55), (ox - 10, alt + 4, 8, 5))
        pygame.draw.ellipse(s, (100, 180, 55), (ox + 2, alt + 4, 8, 5))


def _icone_cultivo(s, t):
    """Cultivo: espigas de trigo."""
    for ox in [t // 3, t // 2, 2 * t // 3]:
        pygame.draw.line(s, (220, 180, 40), (ox, 48), (ox, 18), 2)
        # Graos do cereal
        for gy in range(18, 44, 6):
            pygame.draw.ellipse(s, (240, 200, 50), (ox - 4, gy - 3, 8, 6))
        # Bigodes do topo
        pygame.draw.line(s, (180, 140, 20), (ox, 18), (ox - 6, 12), 1)
        pygame.draw.line(s, (180, 140, 20), (ox, 18), (ox + 6, 12), 1)
        pygame.draw.line(s, (180, 140, 20), (ox, 14), (ox, 8), 1)


def _icone_animais(s, t):
    """Animais: borboleta estilizada."""
    cx, cy = t // 2, t // 2 - 2
    # Asas superiores
    pygame.draw.ellipse(s, (240, 180, 50), (cx - 22, cy - 16, 20, 14))
    pygame.draw.ellipse(s, (240, 180, 50), (cx + 2, cy - 16, 20, 14))
    # Asas inferiores
    pygame.draw.ellipse(s, (220, 140, 30), (cx - 18, cy - 2, 16, 12))
    pygame.draw.ellipse(s, (220, 140, 30), (cx + 2, cy - 2, 16, 12))
    # Corpo (antena)
    pygame.draw.line(s, (80, 40, 10), (cx, cy - 16), (cx, cy + 12), 2)
    pygame.draw.circle(s, (80, 40, 10), (cx - 4, cy - 20), 2)
    pygame.draw.circle(s, (80, 40, 10), (cx + 4, cy - 20), 2)


def _icone_mercado(s, t):
    """Mercado: predio simples com telhado."""
    cx = t // 2
    # Estrutura
    pygame.draw.rect(s, (200, 180, 220), (cx - 18, 28, 36, 22))
    # Telhado triangular
    pts = [(cx, 12), (cx - 22, 28), (cx + 22, 28)]
    pygame.draw.polygon(s, (170, 100, 180), pts)
    # Porta e janelas
    pygame.draw.rect(s, (120, 60, 130), (cx - 5, 38, 10, 12))
    pygame.draw.rect(s, (230, 210, 240), (cx - 16, 32, 9, 8))
    pygame.draw.rect(s, (230, 210, 240), (cx + 7, 32, 9, 8))


def _icone_desafio(s, t):
    """Desafio: raio / ponto de exclamacao."""
    cx = t // 2
    # Raio (poligono)
    pts = [(cx + 5, 8), (cx - 6, 30), (cx + 2, 30), (cx - 8, 52), (cx + 14, 26), (cx + 4, 26)]
    pygame.draw.polygon(s, (255, 240, 60), pts)
    pygame.draw.polygon(s, (200, 170, 20), pts, 2)


def _icone_evento(s, t):
    """Evento: nuvem com sol."""
    # Sol
    pygame.draw.circle(s, (255, 215, 0), (t // 2 + 10, 20), 10)
    for ang in range(0, 360, 45):
        rx = int((t // 2 + 10) + 15 * math.cos(math.radians(ang)))
        ry = int(20 + 15 * math.sin(math.radians(ang)))
        pygame.draw.line(s, (255, 215, 0), (t // 2 + 10, 20), (rx, ry), 2)
    # Nuvem (serie de circulos brancos)
    for (ox, oy, r) in [(t//2 - 8, 38, 11), (t//2 + 4, 34, 9), (t//2 + 14, 38, 8), (t//2 - 16, 40, 8)]:
        pygame.draw.circle(s, (240, 248, 255), (ox, oy), r)


def _icone_degradacao(s, t):
    """Degradacao: solo rachado com X."""
    # Rachaduras (linhas irregulares)
    pygame.draw.line(s, (60, 40, 20), (10, 15), (30, 40), 3)
    pygame.draw.line(s, (60, 40, 20), (30, 40), (20, 55), 3)
    pygame.draw.line(s, (60, 40, 20), (35, 12), (55, 38), 3)
    pygame.draw.line(s, (60, 40, 20), (55, 38), (45, 55), 3)
    # X vermelho de alerta
    pygame.draw.line(s, (200, 50, 30), (t // 2 - 8, t // 2 - 8), (t // 2 + 8, t // 2 + 8), 4)
    pygame.draw.line(s, (200, 50, 30), (t // 2 + 8, t // 2 - 8), (t // 2 - 8, t // 2 + 8), 4)


def _icone_compostagem(s, t):
    """Compostagem: setas de reciclagem circulares."""
    cx, cy, r = t // 2, t // 2 - 2, 18
    # Tres setas curvas (estilo reciclagem)
    for i in range(3):
        ang = math.radians(i * 120)
        x1 = int(cx + r * math.cos(ang))
        y1 = int(cy + r * math.sin(ang))
        ang2 = math.radians(i * 120 + 90)
        x2 = int(cx + r * math.cos(ang2))
        y2 = int(cy + r * math.sin(ang2))
        pygame.draw.line(s, (160, 220, 80), (x1, y1), (x2, y2), 3)
        # Ponta da seta
        pygame.draw.circle(s, (200, 255, 100), (x2, y2), 4)
    pygame.draw.circle(s, (100, 160, 55), (cx, cy), 7)


def _icone_recuperacao(s, t):
    """Recuperacao: estrela de quatro pontas + brilho."""
    cx, cy = t // 2, t // 2 - 2
    # Estrela (4 pontas)
    for ang in [0, 90, 180, 270]:
        rad = math.radians(ang)
        x2 = int(cx + 18 * math.cos(rad))
        y2 = int(cy + 18 * math.sin(rad))
        pygame.draw.line(s, (180, 255, 150), (cx, cy), (x2, y2), 4)
    for ang in [45, 135, 225, 315]:
        rad = math.radians(ang)
        x2 = int(cx + 10 * math.cos(rad))
        y2 = int(cy + 10 * math.sin(rad))
        pygame.draw.line(s, (200, 255, 170), (cx, cy), (x2, y2), 2)
    pygame.draw.circle(s, (240, 255, 200), (cx, cy), 6)


def _icone_final(s, t):
    """Chegada final: trofeu."""
    cx = t // 2
    # Base do trofeu
    pygame.draw.rect(s, (200, 160, 20), (cx - 12, 46, 24, 6))
    pygame.draw.rect(s, (200, 160, 20), (cx - 6, 40, 12, 6))
    # Corpo do trofeu
    pygame.draw.ellipse(s, (255, 220, 40), (cx - 14, 18, 28, 26))
    # Alca esquerda e direita
    pygame.draw.arc(s, (220, 180, 30), (cx - 22, 20, 12, 18), 0, math.pi, 3)
    pygame.draw.arc(s, (220, 180, 30), (cx + 10, 20, 12, 18), 0, math.pi, 3)
    # Estrela interna
    pygame.draw.circle(s, (255, 255, 150), (cx, 29), 5)


def _icone_decorativo(s, t):
    """Casa fora do caminho: grama decorativa."""
    for ox in [t // 4, t // 2, 3 * t // 4]:
        pygame.draw.line(s, (60, 130, 45), (ox, t - 6), (ox - 5, t - 22), 2)
        pygame.draw.line(s, (60, 130, 45), (ox, t - 6), (ox + 5, t - 22), 2)
        pygame.draw.line(s, (80, 150, 55), (ox, t - 6), (ox, t - 24), 2)


# ─────────────────────────────────────────────────────────────────────────────
# PERSONAGEM (PEAO DO JOGADOR)
# ─────────────────────────────────────────────────────────────────────────────

def peao_surface(direcao: str = "norte") -> pygame.Surface:
    """Retorna a superfice do peao do jogador com indicador de direcao."""
    key = f"peao_{direcao}"
    if key in _cache:
        return _cache[key]

    t = TAMANHO_CELULA - 8
    surf = pygame.Surface((t, t), pygame.SRCALPHA)

    cx, cy = t // 2, t // 2
    r = t // 2 - 4

    # Sombra
    pygame.draw.circle(surf, (0, 0, 0, 80), (cx + 2, cy + 2), r)
    # Corpo principal
    pygame.draw.circle(surf, (240, 240, 60), (cx, cy), r)
    pygame.draw.circle(surf, (200, 180, 20), (cx, cy), r, 2)

    # Triangulo indicador de direcao
    dirs = {
        "norte": [(cx, cy - r + 3), (cx - 7, cy - r + 14), (cx + 7, cy - r + 14)],
        "sul":   [(cx, cy + r - 3), (cx - 7, cy + r - 14), (cx + 7, cy + r - 14)],
        "leste": [(cx + r - 3, cy), (cx + r - 14, cy - 7), (cx + r - 14, cy + 7)],
        "oeste": [(cx - r + 3, cy), (cx - r + 14, cy - 7), (cx - r + 14, cy + 7)],
    }
    pts = dirs.get(direcao, dirs["norte"])
    pygame.draw.polygon(surf, (50, 50, 200), pts)

    # Rosto simples
    pygame.draw.circle(surf, (30, 30, 30), (cx - 4, cy - 2), 2)
    pygame.draw.circle(surf, (30, 30, 30), (cx + 4, cy - 2), 2)
    pygame.draw.arc(surf, (30, 30, 30),
                    (cx - 5, cy + 1, 10, 6), math.pi, 2 * math.pi, 2)

    _cache[key] = surf
    return surf


# ─────────────────────────────────────────────────────────────────────────────
# SUPERFICIE DO DADO
# ─────────────────────────────────────────────────────────────────────────────

def dado_surface(valor: int, tamanho: int = 60) -> pygame.Surface:
    """Desenha um dado D12 com o valor indicado (0 = dado em branco)."""
    key = f"dado_{valor}_{tamanho}"
    if key in _cache:
        return _cache[key]

    surf = pygame.Surface((tamanho, tamanho), pygame.SRCALPHA)
    cx, cy = tamanho // 2, tamanho // 2
    r = tamanho // 2 - 4

    # Base do dado (dodecagono aproximado por circulo)
    pygame.draw.circle(surf, (255, 255, 255), (cx, cy), r)
    pygame.draw.circle(surf, (80, 80, 80), (cx, cy), r, 2)

    if valor > 0:
        fnt = _fonte(tamanho // 2)
        txt = fnt.render(str(valor), True, (30, 30, 30))
        surf.blit(txt, (cx - txt.get_width() // 2, cy - txt.get_height() // 2))
    else:
        # Dado em branco: pontos de interrogacao
        fnt = _fonte(tamanho // 2)
        txt = fnt.render("?", True, (150, 150, 150))
        surf.blit(txt, (cx - txt.get_width() // 2, cy - txt.get_height() // 2))

    _cache[key] = surf
    return surf


# ─────────────────────────────────────────────────────────────────────────────
# ICONES DE RECURSOS (quadrado 22x22 para o painel)
# ─────────────────────────────────────────────────────────────────────────────

_COR_ICONE = {
    "agua":             (  45, 148, 215),
    "sementes":         ( 130, 175,  60),
    "mudas":            (  80, 170,  55),
    "arvores":          (  34, 108,  34),
    "cultivos":         ( 185, 155,  35),
    "materia_organica": ( 135,  88,  38),
    "biodiversidade":   ( 220, 160,  40),
    "moedas":           ( 255, 210,   0),
    "sustentabilidade": (  50, 190, 110),
}


def icone_recurso(nome: str, sz: int = 22) -> pygame.Surface:
    """Retorna quadrado colorido com letra inicial para representar um recurso."""
    key = f"rec_{nome}_{sz}"
    if key in _cache:
        return _cache[key]
    surf = pygame.Surface((sz, sz), pygame.SRCALPHA)
    cor = _COR_ICONE.get(nome, (150, 150, 150))
    pygame.draw.rect(surf, cor, (0, 0, sz, sz), border_radius=4)
    pygame.draw.rect(surf, tuple(max(0, c - 50) for c in cor), (0, 0, sz, sz), 1, border_radius=4)
    letra = nome[0].upper()
    fnt = _fonte(sz - 4)
    txt = fnt.render(letra, True, (255, 255, 255))
    surf.blit(txt, ((sz - txt.get_width()) // 2, (sz - txt.get_height()) // 2))
    _cache[key] = surf
    return surf


# ─────────────────────────────────────────────────────────────────────────────
# BARRA DE PROGRESSO
# ─────────────────────────────────────────────────────────────────────────────

def barra_progresso(
    surf: pygame.Surface,
    x: int, y: int,
    largura: int, altura: int,
    valor: float, maximo: float,
    cor_fundo=(50, 50, 50),
    cor_barra=(50, 190, 110),
    cor_borda=(200, 200, 200),
    texto: str = "",
    fonte_tamanho: int = 13,
) -> None:
    """Desenha uma barra de progresso na superficie fornecida."""
    pygame.draw.rect(surf, cor_fundo, (x, y, largura, altura), border_radius=4)
    fill = int(largura * min(1.0, max(0.0, valor / max(1, maximo))))
    if fill > 0:
        pygame.draw.rect(surf, cor_barra, (x, y, fill, altura), border_radius=4)
    pygame.draw.rect(surf, cor_borda, (x, y, largura, altura), 1, border_radius=4)
    if texto:
        fnt = _fonte(fonte_tamanho)
        t = fnt.render(texto, True, (255, 255, 255))
        surf.blit(t, (x + largura // 2 - t.get_width() // 2, y + altura // 2 - t.get_height() // 2))


# ─────────────────────────────────────────────────────────────────────────────
# FUNDO DO MENU
# ─────────────────────────────────────────────────────────────────────────────

def fundo_menu(largura: int, altura: int) -> pygame.Surface:
    """Gera fundo decorativo para o menu principal."""
    key = f"fundo_{largura}x{altura}"
    if key in _cache:
        return _cache[key]

    surf = pygame.Surface((largura, altura))
    # Gradiente vertical: verde escuro → verde medio
    for y in range(altura):
        t = y / altura
        r = int(10 + t * 20)
        g = int(40 + t * 50)
        b = int(10 + t * 15)
        pygame.draw.line(surf, (r, g, b), (0, y), (largura, y))

    # Arvores decorativas de fundo
    import random
    rng = random.Random(42)  # semente fixa para reproducibilidade
    for _ in range(20):
        ox = rng.randint(30, largura - 30)
        oy = rng.randint(altura // 3, altura - 30)
        r2 = rng.randint(15, 35)
        cor_arvore = (rng.randint(25, 60), rng.randint(100, 160), rng.randint(25, 60))
        pygame.draw.rect(surf, (80, 55, 25), (ox - 3, oy, 6, r2 // 2))
        pygame.draw.circle(surf, cor_arvore, (ox, oy), r2)

    _cache[key] = surf
    return surf
