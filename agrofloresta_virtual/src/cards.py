# -*- coding: utf-8 -*-
"""
Sistema de cartas do jogo: objetivos, eventos e desafios.
Gerencia sorteio e estado das cartas durante a partida.
"""

import copy
import random

from .data import CARTAS_OBJETIVO, DESAFIOS
from .modding import REGRAS_PERSONALIZADAS


class Baralho:
    """
    Gerencia os tres tipos de cartas do jogo:
    - Cartas de Objetivo (1 sorteada por partida)
    - Cartas de Evento   (sorteadas ao cair em casas de evento)
    - Desafios           (sorteados ao cair em casas de desafio)
    """

    def __init__(self, semente: int = None):
        """
        Inicializa o baralho.
        semente: valor para reprodutibilidade (None = aleatorio verdadeiro).
        """
        self._rng = random.Random(semente)

        # Carta de objetivo sorteada para a partida atual
        self.objetivo_atual: dict = None

        # Filas embaralhadas de eventos e desafios
        self._fila_eventos: list = []
        self._fila_desafios: list = []

        # Historico dos eventos que ocorreram
        self.historico_eventos: list[dict] = []

        self._preparar_filas()

    # ─────────────────────────────────────────────────────────────────────
    # PREPARACAO
    # ─────────────────────────────────────────────────────────────────────

    def _preparar_filas(self):
        """Embaralha as filas de eventos e desafios."""
        self._fila_eventos = REGRAS_PERSONALIZADAS.eventos_ativos()
        self._rng.shuffle(self._fila_eventos)

        self._fila_desafios = list(DESAFIOS)
        self._rng.shuffle(self._fila_desafios)

    def sortear_objetivo(self) -> dict:
        """Sorteia aleatoriamente uma carta de objetivo para a partida."""
        self.objetivo_atual = self._rng.choice(CARTAS_OBJETIVO)
        return self.objetivo_atual

    # ─────────────────────────────────────────────────────────────────────
    # EVENTOS
    # ─────────────────────────────────────────────────────────────────────

    def proximo_evento(self) -> dict:
        """
        Retira e retorna o proximo evento da fila.
        Reembaralha se a fila acabar (cicla indefinidamente).
        """
        if not self._fila_eventos:
            self._fila_eventos = REGRAS_PERSONALIZADAS.eventos_ativos()
            self._rng.shuffle(self._fila_eventos)

        evento = copy.deepcopy(self._fila_eventos.pop(0))
        self.historico_eventos.append(evento)
        return evento

    def eventos_restantes(self) -> int:
        return len(self._fila_eventos)

    def recarregar_eventos_ativos(self):
        """Reinicia a fila de eventos com a configuracao atualmente aplicada."""
        self._fila_eventos = REGRAS_PERSONALIZADAS.eventos_ativos()
        self._rng.shuffle(self._fila_eventos)

    # ─────────────────────────────────────────────────────────────────────
    # DESAFIOS
    # ─────────────────────────────────────────────────────────────────────

    def proximo_desafio(self) -> dict:
        """
        Retira e retorna o proximo desafio da fila.
        Reembaralha se a fila acabar.
        """
        if not self._fila_desafios:
            self._fila_desafios = list(DESAFIOS)
            self._rng.shuffle(self._fila_desafios)

        return self._fila_desafios.pop(0)

    # ─────────────────────────────────────────────────────────────────────
    # CONSULTAS DE OBJETIVO
    # ─────────────────────────────────────────────────────────────────────

    def objetivo_titulo(self) -> str:
        if self.objetivo_atual:
            return self.objetivo_atual["titulo"]
        return "Sem objetivo"

    def objetivo_descricao(self) -> str:
        if self.objetivo_atual:
            return self.objetivo_atual["descricao"]
        return ""

    def objetivo_dica(self) -> str:
        if self.objetivo_atual:
            return self.objetivo_atual["dica"]
        return ""

    def objetivo_cor(self) -> tuple:
        if self.objetivo_atual:
            return self.objetivo_atual.get("cor", (80, 160, 60))
        return (80, 160, 60)

    def objetivo_bonus_pontos(self) -> int:
        if self.objetivo_atual:
            return self.objetivo_atual.get("pontos_bonus", 0)
        return 0

    def objetivo_mensagem_vitoria(self) -> str:
        if self.objetivo_atual:
            return self.objetivo_atual.get("mensagem_vitoria", "Parabéns!")
        return "Parabéns!"


class PopupCarta:
    """
    Representa um popup de carta (evento ou desafio) a ser exibido na tela.
    O jogo consulta esta estrutura para saber se ha popup ativo.
    """

    def __init__(self):
        self.ativo: bool = False
        self.tipo: str = ""        # "evento" ou "desafio"
        self.carta: dict = {}
        # Para desafios: opcao escolhida (-1 = nenhuma ainda)
        self.opcao_escolhida: int = -1
        self.resultado: str = ""   # "certo", "errado", ""
        # Mensagens de efeito resultantes
        self.msgs_efeito: list[str] = []

    def abrir_evento(self, evento: dict):
        self.ativo = True
        self.tipo = "evento"
        self.carta = evento
        self.opcao_escolhida = -1
        self.resultado = ""
        self.msgs_efeito = []

    def abrir_desafio(self, desafio: dict):
        self.ativo = True
        self.tipo = "desafio"
        self.carta = desafio
        self.opcao_escolhida = -1
        self.resultado = ""
        self.msgs_efeito = []

    def fechar(self):
        self.ativo = False
        self.carta = {}
        self.opcao_escolhida = -1
        self.resultado = ""

    def responder_desafio(self, opcao: int) -> bool:
        """
        Registra a resposta ao desafio.
        Retorna True se a resposta estiver correta.
        """
        self.opcao_escolhida = opcao
        resposta_correta = self.carta.get("resposta", 0)
        self.resultado = "certo" if opcao == resposta_correta else "errado"
        return self.resultado == "certo"
