# -*- coding: utf-8 -*-
"""
Dados do jogo: cartas de objetivo, eventos, desafios e mensagens pedagogicas.
Todas as decisoes de design de regras sao documentadas aqui.
"""

# =========================================================================
# CARTAS DE OBJETIVO  (6 cartas - sorteada 1 por partida)
# =========================================================================
# Cada carta define requisitos que o jogador deve cumprir para vencer.
# Campos de "requisitos" sao verificados contra o inventario/estatisticas do jogador.
CARTAS_OBJETIVO = [
    {
        "id": 1,
        "titulo": "Pioneiros da Floresta",
        "descricao": "Plante 3 árvores e colha 2 cultivos em sua agrofloresta.",
        "requisitos": {"arvores": 3, "cultivos": 2},
        "dica": "Visite casas de Plantio e Cultivo!",
        "mensagem_vitoria": "Você estabeleceu a base de uma agrofloresta produtiva!",
        "pontos_bonus": 10,
        "cor": (80, 160, 60),
    },
    {
        "id": 2,
        "titulo": "Ciclo da Água",
        "descricao": "Colete água 3 vezes, plante 2 árvores e visite 1 floresta.",
        "requisitos": {"agua_coletada_total": 3, "arvores": 2, "floresta_visitada": 1},
        "dica": "Visite casas de Água e Floresta!",
        "mensagem_vitoria": "A água e a floresta estão em harmonia no seu sistema!",
        "pontos_bonus": 12,
        "cor": (40, 140, 210),
    },
    {
        "id": 3,
        "titulo": "Equilíbrio do Ecossistema",
        "descricao": "Plante 2 árvores, colha 2 cultivos e visite 2 solos férteis.",
        "requisitos": {"arvores": 2, "cultivos": 2, "solo_fertil_visitado": 2},
        "dica": "Explore casas de Solo Fertil e Plantio!",
        "mensagem_vitoria": "Seu ecossistema está em pleno equilíbrio!",
        "pontos_bonus": 10,
        "cor": (140, 90, 40),
    },
    {
        "id": 4,
        "titulo": "Renascimento da Terra",
        "descricao": "Recupere 2 áreas degradadas e plante 2 árvores.",
        "requisitos": {"areas_recuperadas": 2, "arvores": 2},
        "dica": "Use ações de Recuperar em casas de Degradação!",
        "mensagem_vitoria": "Você transformou áreas degradadas em vida!",
        "pontos_bonus": 15,
        "cor": (90, 65, 35),
    },
    {
        "id": 5,
        "titulo": "Guardiões da Biodiversidade",
        "descricao": "Alcance 5 pontos de biodiversidade e plante 2 árvores.",
        "requisitos": {"biodiversidade": 5, "arvores": 2},
        "dica": "Interaja com Animais e visite Florestas!",
        "mensagem_vitoria": "A biodiversidade do seu sistema é um patrimônio!",
        "pontos_bonus": 12,
        "cor": (155, 100, 45),
    },
    {
        "id": 6,
        "titulo": "Cadeia Produtiva Verde",
        "descricao": "Colete água, colha 1 cultivo, visite 1 mercado e composte 1 vez.",
        "requisitos": {
            "agua_coletada_total": 1,
            "cultivos": 1,
            "mercado_visitado": 1,
            "compostagem_ativa": 1,
        },
        "dica": "Uma jornada completa pelo ciclo sustentável!",
        "mensagem_vitoria": "Você completou um ciclo produtivo totalmente sustentável!",
        "pontos_bonus": 14,
        "cor": (140, 52, 155),
    },
]

# =========================================================================
# CARTAS DE EVENTO  (14 eventos - sorteados aleatoriamente)
# =========================================================================
# Decisao de design: eventos positivos e negativos para criar tensao narrativa.
# A proporcao e de 8 positivos para 6 negativos (jogo pedagogico, nao punitivo).
EVENTOS = [
    {
        "id": 1,
        "tipo": "positivo",
        "titulo": "Chuva Abundante!",
        "descricao": "A chuva renova os mananciais. Você ganha +2 de água.",
        "efeito": {"agua": 2},
        "mensagem_pedagogica": "Chuva é fundamental para os sistemas agroflorestais.",
        "cor": (45, 148, 215),
    },
    {
        "id": 2,
        "tipo": "negativo",
        "titulo": "Seca Intensa!",
        "descricao": "A estiagem dificulta o plantio. Perde 2 pontos de sustentabilidade.",
        "efeito": {"sustentabilidade": -2},
        "mensagem_pedagogica": "Gestão da água é essencial em períodos de seca.",
        "cor": (235, 125, 15),
    },
    {
        "id": 3,
        "tipo": "negativo",
        "titulo": "Praga nas Plantações!",
        "descricao": "Uma praga ataca! Sem biodiversidade suficiente, perde 1 cultivo.",
        "efeito": {"praga": True},
        "mensagem_pedagogica": "Biodiversidade é a melhor defesa contra pragas.",
        "cor": (140, 90, 30),
    },
    {
        "id": 4,
        "tipo": "positivo",
        "titulo": "Compostagem Eficiente!",
        "descricao": "Seus resíduos orgânicos viraram adubo! +2 matéria orgânica, +2 sustentabilidade.",
        "efeito": {"materia_organica": 2, "sustentabilidade": 2},
        "mensagem_pedagogica": "Compostar recicla nutrientes e fortalece o solo.",
        "cor": (88, 130, 50),
    },
    {
        "id": 5,
        "tipo": "negativo",
        "titulo": "Desmatamento nas Redondezas!",
        "descricao": "O desmatamento próximo afeta seu sistema. Perde 3 pontos de sustentabilidade.",
        "efeito": {"sustentabilidade": -3},
        "mensagem_pedagogica": "O desmatamento destrói ecossistemas e afeta toda a região.",
        "cor": (85, 60, 35),
    },
    {
        "id": 6,
        "tipo": "positivo",
        "titulo": "Polinizadores Chegaram!",
        "descricao": "Abelhas e borboletas visitam sua área! +2 biodiversidade, +2 sustentabilidade.",
        "efeito": {"biodiversidade": 2, "sustentabilidade": 2},
        "mensagem_pedagogica": "Polinizadores são essenciais para a reprodução das plantas.",
        "cor": (235, 175, 30),
    },
    {
        "id": 7,
        "tipo": "positivo",
        "titulo": "Manejo Sustentável!",
        "descricao": "Boas práticas de manejo são reconhecidas! +3 pontos de sustentabilidade.",
        "efeito": {"sustentabilidade": 3},
        "mensagem_pedagogica": "Boas práticas de manejo são recompensadas pela natureza.",
        "cor": (50, 188, 105),
    },
    {
        "id": 8,
        "tipo": "positivo",
        "titulo": "Sementes Nativas Encontradas!",
        "descricao": "Você encontrou sementes nativas raras! +2 sementes, +1 biodiversidade.",
        "efeito": {"sementes": 2, "biodiversidade": 1},
        "mensagem_pedagogica": "Sementes nativas preservam a identidade da flora regional.",
        "cor": (100, 175, 50),
    },
    {
        "id": 9,
        "tipo": "negativo",
        "titulo": "Erosao do Solo!",
        "descricao": "Chuvas fortes causaram erosão. Perde 1 matéria orgânica, -2 sustentabilidade.",
        "efeito": {"materia_organica": -1, "sustentabilidade": -2},
        "mensagem_pedagogica": "Cobertura vegetal protege o solo da erosão.",
        "cor": (130, 88, 38),
    },
    {
        "id": 10,
        "tipo": "positivo",
        "titulo": "Visita de Especialista!",
        "descricao": "Um agroflorestor compartilhou conhecimentos! +3 pontos de ação extras neste turno.",
        "efeito": {"pontos_acao_bonus": 3},
        "mensagem_pedagogica": "Trocar conhecimentos fortalece a pratica agroflorestal.",
        "cor": (255, 215, 0),
    },
    {
        "id": 11,
        "tipo": "negativo",
        "titulo": "Queimada Próxima!",
        "descricao": "Fumaça de queimada afeta a biodiversidade. -2 biodiversidade, -2 sustentabilidade.",
        "efeito": {"biodiversidade": -2, "sustentabilidade": -2},
        "mensagem_pedagogica": "Queimadas destroem ecossistemas e emitem CO2.",
        "cor": (205, 60, 30),
    },
    {
        "id": 12,
        "tipo": "positivo",
        "titulo": "Mercado Agroecológico!",
        "descricao": "Seus produtos chegaram ao mercado! +4 moedas ecológicas, +1 sustentabilidade.",
        "efeito": {"moedas": 4, "sustentabilidade": 1},
        "mensagem_pedagogica": "Produção sustentável tem valor no mercado e para a sociedade.",
        "cor": (140, 52, 155),
    },
    {
        "id": 13,
        "tipo": "negativo",
        "titulo": "Ventos Fortes!",
        "descricao": "Ventos derrubam mudas frágeis. Perde 1 muda (se tiver).",
        "efeito": {"mudas": -1},
        "mensagem_pedagogica": "Sistemas diversificados resistem melhor às adversidades climáticas.",
        "cor": (100, 160, 210),
    },
    {
        "id": 14,
        "tipo": "positivo",
        "titulo": "Solo Rico Descoberto!",
        "descricao": "Você encontrou solo muito fértil! +1 semente, +1 matéria orgânica, +1 sustentabilidade.",
        "efeito": {"sementes": 1, "materia_organica": 1, "sustentabilidade": 1},
        "mensagem_pedagogica": "Solo saudável é a base para uma agrofloresta produtiva.",
        "cor": (135, 88, 38),
    },
]

# =========================================================================
# DESAFIOS DE PENSAMENTO COMPUTACIONAL  (8 questoes)
# =========================================================================
# Decisao de design: questoes de multipla escolha (A/B/C) sobre PC e agroflorestas.
# Acerto = bonus de sustentabilidade + moedas. Erro = apenas mensagem educativa.
DESAFIOS = [
    {
        "id": 1,
        "pergunta": "Qual conceito de Pensamento Computacional\ndivide um problema em partes menores?",
        "opcoes": ["Decomposição", "Recursão", "Compressão"],
        "resposta": 0,
        "explicacao": "Decompor = dividir em partes menores e mais gerenciáveis!",
        "bonus_sustentabilidade": 2,
        "bonus_moedas": 2,
    },
    {
        "id": 2,
        "pergunta": "Uma agrofloresta combina principalmente:",
        "opcoes": ["Apenas árvores nativas", "Árvores, cultivos e animais juntos", "Só agricultura química"],
        "resposta": 1,
        "explicacao": "Agrofloresta integra árvores, cultivos e animais no mesmo espaço!",
        "bonus_sustentabilidade": 2,
        "bonus_moedas": 2,
    },
    {
        "id": 3,
        "pergunta": "O que é um algoritmo?",
        "opcoes": ["Uma marca de computador", "Sequência de passos para resolver um problema", "Um tipo de semente especial"],
        "resposta": 1,
        "explicacao": "Algoritmo é como uma receita: passos ordenados para um objetivo!",
        "bonus_sustentabilidade": 2,
        "bonus_moedas": 2,
    },
    {
        "id": 4,
        "pergunta": "Qual pratica protege melhor\no solo da erosao?",
        "opcoes": ["Queimada controlada", "Cobertura vegetal permanente", "Solo exposto ao sol"],
        "resposta": 1,
        "explicacao": "Raízes e folhas protegem o solo da chuva e do vento!",
        "bonus_sustentabilidade": 3,
        "bonus_moedas": 2,
    },
    {
        "id": 5,
        "pergunta": "Em Pensamento Computacional, 'reconhecer\npadrões' significa:",
        "opcoes": ["Encontrar repetições e regularidades", "Criar códigos secretos", "Usar o computador mais rápido"],
        "resposta": 0,
        "explicacao": "Padrões permitem reutilizar soluções em problemas similares!",
        "bonus_sustentabilidade": 2,
        "bonus_moedas": 2,
    },
    {
        "id": 6,
        "pergunta": "O que são polinizadores?",
        "opcoes": ["Máquinas agrícolas", "Animais que ajudam plantas a se reproduzir", "Tipo de adubo químico"],
        "resposta": 1,
        "explicacao": "Abelhas, borboletas e outros animais transferem pólen entre flores!",
        "bonus_sustentabilidade": 2,
        "bonus_moedas": 3,
    },
    {
        "id": 7,
        "pergunta": "Sustentabilidade significa:",
        "opcoes": ["Usar recursos sem pensar no futuro", "Equilibrar produção e preservação para o futuro", "Desmatar para plantar mais"],
        "resposta": 1,
        "explicacao": "Sustentável é o que pode continuar existindo sem esgotar os recursos!",
        "bonus_sustentabilidade": 3,
        "bonus_moedas": 2,
    },
    {
        "id": 8,
        "pergunta": "O que é compostagem?",
        "opcoes": ["Queimar resíduos orgânicos", "Transformar resíduos orgânicos em adubo natural", "Comprar adubo na loja"],
        "resposta": 1,
        "explicacao": "Compostar recicla nutrientes e melhora a fertilidade do solo!",
        "bonus_sustentabilidade": 2,
        "bonus_moedas": 2,
    },
]

# =========================================================================
# MENSAGENS PEDAGOGICAS  (exibidas ao longo do jogo)
# =========================================================================
MENSAGENS_PEDAGOGICAS = [
    "A agrofloresta integra floresta, cultivo e cuidado com o solo.",
    "Diversidade aumenta a resiliência ambiental.",
    "Pensamento computacional: decomponha o problema em passos!",
    "Sustentabilidade é equilíbrio entre produção e preservação.",
    "A água é um bem precioso - use com responsabilidade.",
    "Cada árvore plantada é um ato de cuidado com o futuro.",
    "Biodiversidade fortalece os ecossistemas.",
    "Compostar é devolver nutrientes à terra.",
    "Produzir alimentos de forma sustentável é possível!",
    "Agrofloresta une comunidade, natureza e tecnologia.",
    "Observar, analisar e agir - principios do pensamento computacional.",
    "Cuidar do solo e cuidar do planeta.",
    "Polinizadores são aliados invisíveis da agricultura.",
    "Árvores são abrigo, alimento e vida.",
    "Planejar é a primeira etapa de qualquer ação sustentável.",
    "Algoritmos são sequências de ações - como seu plantio!",
    "Sistemas agroflorestais têm produtividade e preservação juntos.",
    "Cada ação sua impacta o ecossistema ao redor.",
]

# =========================================================================
# DESCRICOES DAS CASAS (para o painel lateral)
# =========================================================================
DESCRICOES_CASAS = {
    "inicio":           "Ponto de partida da sua jornada agroflorestal.",
    "floresta":         "Floresta preservada. Use 'Observar' para ganhar biodiversidade.",
    "agua":             "Fonte de água. Use 'Coletar' para adicionar água ao inventário.",
    "solo_fertil":      "Solo fértil. Use 'Examinar' para obter matéria orgânica.",
    "plantio":          "Área de plantio. Use 'Plantar' (requer sementes ou mudas).",
    "cultivo":          "Área de cultivo. Use 'Colher' para obter cultivos e moedas.",
    "animais":          "Habitat de animais. Use 'Proteger' para ganhar biodiversidade.",
    "mercado":          "Mercado ecológico. Use 'Negociar' trocando cultivos por moedas.",
    "desafio":          "Desafio de PC! Responda corretamente para ganhar bônus.",
    "evento_ambiental": "Evento ambiental! Pode ser positivo ou negativo...",
    "degradacao":       "Área degradada. Use 'Recuperar' com recursos para restaurar.",
    "compostagem":      "Ponto de compostagem. Use 'Compostar' com matéria orgânica.",
    "recuperacao":      "Área de recuperação. Você ganha sustentabilidade ao passar aqui.",
    "final":            "Chegada! Se cumpriu sua missão, você vence!",
}

# =========================================================================
# NOMES E ICONES DOS RECURSOS (para exibicao no painel)
# =========================================================================
NOMES_RECURSOS = {
    "agua":              "Água",
    "sementes":          "Sementes",
    "mudas":             "Mudas",
    "arvores":           "Árvores Plantadas",
    "cultivos":          "Cultivos Colhidos",
    "materia_organica":  "Mat. Orgânica",
    "biodiversidade":    "Biodiversidade",
    "moedas":            "Moedas Ecológicas",
    "sustentabilidade":  "Sustentabilidade",
}

# Simbolos textuais para recursos (desenhados como formas no jogo)
SIMBOLOS_RECURSOS = {
    "agua":              "~",
    "sementes":          "*",
    "mudas":             "Y",
    "arvores":           "T",
    "cultivos":          "I",
    "materia_organica":  "%",
    "biodiversidade":    "@",
    "moedas":            "$",
    "sustentabilidade":  "S",
}
