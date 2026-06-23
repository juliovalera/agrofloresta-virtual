# -*- coding: utf-8 -*-
"""
Configuracoes gerais do jogo AGROFLORESTA VIRTUAL.
Centraliza constantes, cores, tipos de casa e parametros de regras.
"""

# =========================================================================
# DIMENSOES DA JANELA
# =========================================================================
LARGURA = 1200
ALTURA  = 750
FPS     = 60
TITULO  = "AGROFLORESTA VIRTUAL  -  Faça o Seu Jogo"
VERSAO  = "1.0.0"

# =========================================================================
# TABULEIRO
# =========================================================================
TAMANHO_CELULA = 70     # pixels por celula do tabuleiro
LINHAS   = 8
COLUNAS  = 8

# Posicao do tabuleiro na tela
OFFSET_X = 15           # margem esquerda
OFFSET_Y = 78           # margem superior (abaixo do header)

# =========================================================================
# LAYOUT DA TELA
# =========================================================================
PAINEL_X       = OFFSET_X + COLUNAS * TAMANHO_CELULA + 18   # 593
PAINEL_LARGURA = LARGURA - PAINEL_X - 8                      # 599
CONSOLE_Y      = OFFSET_Y + LINHAS * TAMANHO_CELULA + 8      # 646
CONSOLE_ALTURA = ALTURA - CONSOLE_Y - 4                      # 100

# =========================================================================
# PALETA DE CORES
# =========================================================================
# Natureza
VERDE_ESCURO  = ( 22,  80,  22)
VERDE_MEDIO   = ( 50, 130,  50)
VERDE_CLARO   = (100, 190,  65)
MARROM_ESCURO = ( 90,  55,  20)
MARROM_MEDIO  = (130,  90,  40)
MARROM_CLARO  = (170, 130,  70)
AZUL_AGUA     = ( 45, 145, 215)
AZUL_CLARO    = (120, 195, 240)
AMARELO       = (255, 220,  40)
LARANJA       = (235, 125,  15)
VERMELHO      = (205,  38,  38)
ROXO          = (145,  55, 160)
DOURADO       = (255, 210,   0)
CIANO         = ( 40, 200, 170)

# Neutros
BRANCO       = (255, 255, 255)
PRETO        = (  0,   0,   0)
CINZA_CLARO  = (215, 215, 215)
CINZA_MEDIO  = (145, 145, 145)
CINZA_ESCURO = ( 65,  65,  65)
BEGE         = (240, 230, 200)

# Interface
COR_FUNDO        = (232, 226, 205)
COR_HEADER       = ( 28,  68,  28)
COR_PAINEL       = ( 22,  60,  25)
COR_PAINEL_CLARO = ( 38,  88,  42)
COR_BORDA        = ( 95,  68,  28)
COR_CONSOLE      = ( 12,  35,  12)
COR_DESTAQUE     = (255, 215,   0)

# Botoes
BTN_NORMAL  = ( 50, 125,  50)
BTN_HOVER   = ( 75, 165,  65)
BTN_ATIVO   = (240, 190,   0)
BTN_INATIVO = ( 90,  90,  90)
BTN_PERIGO  = (175,  35,  35)
BTN_TEXTO   = (255, 255, 255)

# =========================================================================
# TIPOS DE CASA DO TABULEIRO
# =========================================================================
TIPO_INICIO      = "inicio"
TIPO_FLORESTA    = "floresta"
TIPO_AGUA        = "agua"
TIPO_SOLO_FERTIL = "solo_fertil"
TIPO_PLANTIO     = "plantio"
TIPO_CULTIVO     = "cultivo"
TIPO_ANIMAIS     = "animais"
TIPO_MERCADO     = "mercado"
TIPO_DESAFIO     = "desafio"
TIPO_EVENTO      = "evento_ambiental"
TIPO_DEGRADACAO  = "degradacao"
TIPO_COMPOSTAGEM = "compostagem"
TIPO_RECUPERACAO = "recuperacao"
TIPO_FINAL       = "final"
TIPO_DECORATIVO  = "decorativo"

# Cores de fundo de cada tipo de casa
CORES_CASAS = {
    TIPO_INICIO:      (255, 215,   0),
    TIPO_FLORESTA:    ( 34, 108,  34),
    TIPO_AGUA:        ( 45, 148, 215),
    TIPO_SOLO_FERTIL: (135,  88,  38),
    TIPO_PLANTIO:     ( 95, 175,  50),
    TIPO_CULTIVO:     (185, 155,  35),
    TIPO_ANIMAIS:     (155, 100,  45),
    TIPO_MERCADO:     (140,  52, 155),
    TIPO_DESAFIO:     (215,  85,  25),
    TIPO_EVENTO:      ( 75, 145, 210),
    TIPO_DEGRADACAO:  ( 85,  60,  35),
    TIPO_COMPOSTAGEM: ( 88, 130,  50),
    TIPO_RECUPERACAO: ( 55, 188, 105),
    TIPO_FINAL:       (255, 180,   0),
    TIPO_DECORATIVO:  ( 50, 105,  35),
}

# Rotulos curtos das casas (2 linhas de texto na celula)
ROTULOS_CASAS = {
    TIPO_INICIO:      ("INI", "CIO"),
    TIPO_FLORESTA:    ("FLO", "RES"),
    TIPO_AGUA:        ("H2O", ""),
    TIPO_SOLO_FERTIL: ("SOLO", ""),
    TIPO_PLANTIO:     ("PLAN", "TIO"),
    TIPO_CULTIVO:     ("CUL", "TIV"),
    TIPO_ANIMAIS:     ("ANI", "MAIS"),
    TIPO_MERCADO:     ("MER", "CAD"),
    TIPO_DESAFIO:     ("DES", "AFIO"),
    TIPO_EVENTO:      ("EVT", ""),
    TIPO_DEGRADACAO:  ("DEG", "RAD"),
    TIPO_COMPOSTAGEM: ("COM", "POST"),
    TIPO_RECUPERACAO: ("REC", "UP"),
    TIPO_FINAL:       ("CHE", "GADA"),
    TIPO_DECORATIVO:  ("", ""),
}

# =========================================================================
# CAMINHO DO TABULEIRO  (coluna, linha)  -  43 casas no total
# =========================================================================
CAMINHO_COORDS = [
    (0,0),(1,0),(2,0),(3,0),(4,0),(5,0),(6,0),(7,0),   # Linha 0  =>
    (7,1),                                               # conector |
    (7,2),(6,2),(5,2),(4,2),(3,2),(2,2),(1,2),(0,2),   # Linha 2  <=
    (0,3),                                               # conector |
    (0,4),(1,4),(2,4),(3,4),(4,4),(5,4),(6,4),(7,4),   # Linha 4  =>
    (7,5),                                               # conector |
    (7,6),(6,6),(5,6),(4,6),(3,6),(2,6),(1,6),(0,6),   # Linha 6  <=
    (0,7),(1,7),(2,7),(3,7),(4,7),(5,7),(6,7),(7,7),   # Linha 7  =>
]

# Tipos das 43 casas (na ordem do caminho)
TIPOS_CAMINHO = [
    TIPO_INICIO,        # 0
    TIPO_FLORESTA,      # 1
    TIPO_SOLO_FERTIL,   # 2
    TIPO_PLANTIO,       # 3
    TIPO_AGUA,          # 4
    TIPO_CULTIVO,       # 5
    TIPO_FLORESTA,      # 6
    TIPO_EVENTO,        # 7
    TIPO_ANIMAIS,       # 8   (conector linha-1)
    TIPO_MERCADO,       # 9
    TIPO_DESAFIO,       # 10
    TIPO_AGUA,          # 11
    TIPO_FLORESTA,      # 12
    TIPO_COMPOSTAGEM,   # 13
    TIPO_EVENTO,        # 14
    TIPO_SOLO_FERTIL,   # 15
    TIPO_PLANTIO,       # 16
    TIPO_CULTIVO,       # 17  (conector linha-3)
    TIPO_RECUPERACAO,   # 18
    TIPO_FLORESTA,      # 19
    TIPO_AGUA,          # 20
    TIPO_DESAFIO,       # 21
    TIPO_ANIMAIS,       # 22
    TIPO_SOLO_FERTIL,   # 23
    TIPO_MERCADO,       # 24
    TIPO_EVENTO,        # 25
    TIPO_DEGRADACAO,    # 26  (conector linha-5)
    TIPO_COMPOSTAGEM,   # 27
    TIPO_FLORESTA,      # 28
    TIPO_AGUA,          # 29
    TIPO_PLANTIO,       # 30
    TIPO_CULTIVO,       # 31
    TIPO_RECUPERACAO,   # 32
    TIPO_ANIMAIS,       # 33
    TIPO_DESAFIO,       # 34
    TIPO_SOLO_FERTIL,   # 35
    TIPO_PLANTIO,       # 36
    TIPO_FLORESTA,      # 37
    TIPO_COMPOSTAGEM,   # 38
    TIPO_EVENTO,        # 39
    TIPO_DEGRADACAO,    # 40
    TIPO_MERCADO,       # 41
    TIPO_FINAL,         # 42
]

# =========================================================================
# REGRAS DO JOGO
# =========================================================================
SUSTENTABILIDADE_INICIAL  = 15   # Pontos iniciais
SUSTENTABILIDADE_MINIMA   =  0   # Derrota se zerar
SUSTENTABILIDADE_VITORIA  = 40   # Meta para vencer
TURNOS_MAXIMOS            = 20
TURNOS_DEMO               = 12

# Pontos de acao por turno: max(3, dado // 2)
PONTOS_ACAO_MIN = 3
PONTOS_ACAO_MAX = 8

# Custo de cada acao (em pontos de acao)
CUSTO_AVANCAR  = 1
CUSTO_VIRAR    = 1
CUSTO_AGIR     = 1
CUSTO_PLANTAR  = 2   # custa mais pois requer recursos
