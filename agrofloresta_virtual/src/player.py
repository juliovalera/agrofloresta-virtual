# -*- coding: utf-8 -*-
"""
Modulo do Jogador.
Gerencia estado, inventario, estatisticas e acoes do jogador.
"""

from .config import (
    SUSTENTABILIDADE_INICIAL,
    SUSTENTABILIDADE_MINIMA,
    TIPOS_CAMINHO,
    TIPO_FLORESTA, TIPO_AGUA, TIPO_SOLO_FERTIL, TIPO_PLANTIO,
    TIPO_CULTIVO, TIPO_ANIMAIS, TIPO_MERCADO, TIPO_COMPOSTAGEM,
    TIPO_DEGRADACAO, TIPO_RECUPERACAO, TIPO_FINAL,
    CUSTO_AGIR, CUSTO_PLANTAR, CUSTO_AVANCAR, CUSTO_VIRAR,
    PONTOS_ACAO_MAX,
)
from .modding import REGRAS_PERSONALIZADAS


class Jogador:
    """
    Representa o jogador no jogo.

    Inventario: recursos coletados/acumulados.
    Estatisticas: contadores para verificacao de objetivos.
    """

    DIRECOES = ["norte", "leste", "sul", "oeste"]

    def __init__(self):
        self.reiniciar()

    # ─────────────────────────────────────────────────────────────────────
    # INICIALIZACAO
    # ─────────────────────────────────────────────────────────────────────

    def reiniciar(self):
        """Reseta todos os valores para o inicio de uma nova partida."""
        # Posicao no caminho (indice 0 a 42)
        self.posicao: int = 0
        # Direcao de orientacao visual
        self._indice_direcao: int = 0   # 0 = norte

        # ── Inventario (itens gaseis, podem diminuir) ──────────────────
        self.inventario: dict = {
            "agua":             0,
            "sementes":         2,   # comecar com 2 sementes
            "mudas":            1,   # e 1 muda
            "materia_organica": 0,
            "moedas":           0,
        }

        # ── Estatisticas cumulativas (so aumentam, para objetivos) ─────
        self.stats: dict = {
            "arvores":              0,
            "cultivos":             0,
            "biodiversidade":       0,
            "floresta_visitada":    0,
            "solo_fertil_visitado": 0,
            "mercado_visitado":     0,
            "compostagem_ativa":    0,
            "areas_recuperadas":    0,
            "agua_coletada_total":  0,
        }

        # Pontuacao de sustentabilidade (comecar em INICIAL, meta em VITORIA)
        self.sustentabilidade: int = SUSTENTABILIDADE_INICIAL

        # Pontos de acao no turno atual
        self.pontos_acao: int = 0

        # Turno atual
        self.turno: int = 1

        # Ultimo resultado do dado
        self.ultimo_dado: int = 0

        # Acoes realizadas no turno atual (para historico/console)
        self.acoes_turno: list[str] = []

    # ─────────────────────────────────────────────────────────────────────
    # DIRECAO
    # ─────────────────────────────────────────────────────────────────────

    @property
    def direcao(self) -> str:
        return self.DIRECOES[self._indice_direcao]

    def virar_direita(self) -> bool:
        """Vira 90 graus para a direita. Retorna True se teve AP suficiente."""
        if self.pontos_acao >= CUSTO_VIRAR:
            self._indice_direcao = (self._indice_direcao + 1) % 4
            self.pontos_acao -= CUSTO_VIRAR
            self.acoes_turno.append(f"Virou para {self.direcao.upper()}")
            return True
        return False

    def virar_esquerda(self) -> bool:
        if self.pontos_acao >= CUSTO_VIRAR:
            self._indice_direcao = (self._indice_direcao - 1) % 4
            self.pontos_acao -= CUSTO_VIRAR
            self.acoes_turno.append(f"Virou para {self.direcao.upper()}")
            return True
        return False

    # ─────────────────────────────────────────────────────────────────────
    # MOVIMENTO
    # ─────────────────────────────────────────────────────────────────────

    def pode_avancar(self, total_casas: int) -> bool:
        return (
            self.pontos_acao >= CUSTO_AVANCAR
            and self.posicao < total_casas - 1
        )

    def avancar(self, total_casas: int) -> bool:
        """Avanca 1 passo no caminho. Retorna True se avancou."""
        if self.pode_avancar(total_casas):
            self.posicao += 1
            self.pontos_acao -= CUSTO_AVANCAR
            self.acoes_turno.append("Avançou 1 casa")
            return True
        return False

    # ─────────────────────────────────────────────────────────────────────
    # ACOES NA CASA
    # ─────────────────────────────────────────────────────────────────────

    def pode_agir(self) -> bool:
        return self.pontos_acao >= CUSTO_AGIR

    def pode_plantar(self) -> bool:
        return (
            self.pontos_acao >= CUSTO_PLANTAR
            and (self.inventario["sementes"] > 0 or self.inventario["mudas"] > 0)
        )

    def agir_na_casa(self, tipo_casa: str, recurso_disponivel: bool) -> tuple[bool, str]:
        """
        Executa a acao padrao da casa atual.
        Retorna (sucesso, mensagem_resultado).
        """
        if not self.pode_agir():
            return False, "Sem pontos de ação suficientes!"

        tipo = tipo_casa

        if tipo == TIPO_FLORESTA:
            self.stats["biodiversidade"] += 1
            self.modificar_sustentabilidade(1)
            self.stats["floresta_visitada"] += 1
            self.pontos_acao -= CUSTO_AGIR
            self.acoes_turno.append("Observou floresta (+1 biodiversidade)")
            return True, "+1 Biodiversidade | +1 Sustentabilidade"

        elif tipo == TIPO_AGUA:
            if recurso_disponivel:
                self.inventario["agua"] += 1
                self.stats["agua_coletada_total"] += 1
                self.pontos_acao -= CUSTO_AGIR
                self.acoes_turno.append("Coletou água (+1)")
                return True, "+1 Água coletada!"
            else:
                return False, "Água já coletada nesta casa."

        elif tipo == TIPO_SOLO_FERTIL:
            self.inventario["materia_organica"] += 1
            self.stats["solo_fertil_visitado"] += 1
            self.pontos_acao -= CUSTO_AGIR
            self.acoes_turno.append("Examinou solo fértil (+1 mat. orgânica)")
            return True, "+1 Matéria Orgânica | Solo fértil visitado!"

        elif tipo == TIPO_CULTIVO:
            if recurso_disponivel:
                self.stats["cultivos"] += 1
                self.inventario["moedas"] += 1
                self.pontos_acao -= CUSTO_AGIR
                self.acoes_turno.append("Colheu cultivo (+1 cultivo, +1 moeda)")
                return True, "+1 Cultivo Colhido | +1 Moeda Ecologica!"
            else:
                return False, "Cultivo já colhido nesta casa."

        elif tipo == TIPO_ANIMAIS:
            self.stats["biodiversidade"] += 1
            self.modificar_sustentabilidade(1)
            self.pontos_acao -= CUSTO_AGIR
            self.acoes_turno.append("Protegeu animais (+1 biodiversidade)")
            return True, "+1 Biodiversidade | +1 Sustentabilidade!"

        elif tipo == TIPO_MERCADO:
            if self.inventario.get("cultivos", 0) >= 2 or self.stats["cultivos"] >= 2:
                # Negocia cultivos por moedas
                self.inventario["moedas"] += 3
                self.modificar_sustentabilidade(1)
                self.stats["mercado_visitado"] += 1
                self.pontos_acao -= CUSTO_AGIR
                self.acoes_turno.append("Negociou no mercado (+3 moedas)")
                return True, "+3 Moedas Ecologicas | Mercado visitado!"
            else:
                # Mesmo sem cultivos suficientes, registra visita
                self.stats["mercado_visitado"] += 1
                self.inventario["moedas"] += 1
                self.pontos_acao -= CUSTO_AGIR
                return True, "+1 Moeda | Precisa de mais cultivos para negociar melhor."

        elif tipo == TIPO_COMPOSTAGEM:
            if self.inventario["materia_organica"] >= 1:
                self.inventario["materia_organica"] -= 1
                self.modificar_sustentabilidade(3)
                self.stats["compostagem_ativa"] += 1
                self.pontos_acao -= CUSTO_AGIR
                self.acoes_turno.append("Compostagem ativada (+3 sustentabilidade)")
                return True, "Compostagem! -1 Mat.Organica | +3 Sustentabilidade!"
            else:
                return False, "Sem matéria orgânica para compostar."

        elif tipo == TIPO_DEGRADACAO:
            custo_agua = 1
            custo_materia = 1
            if (self.inventario["agua"] >= custo_agua
                    and self.inventario["materia_organica"] >= custo_materia):
                self.inventario["agua"] -= custo_agua
                self.inventario["materia_organica"] -= custo_materia
                self.modificar_sustentabilidade(4)
                self.stats["areas_recuperadas"] += 1
                self.pontos_acao -= CUSTO_AGIR
                self.acoes_turno.append("Recuperou área degradada!")
                return True, "Área recuperada! +4 Sustentabilidade | Área Recuperada +1!"
            else:
                return False, "Precisa de 1 Água e 1 Mat. Orgânica para recuperar."

        elif tipo == TIPO_RECUPERACAO:
            # Automatica ao passar: bonus de sustentabilidade
            self.modificar_sustentabilidade(2)
            self.pontos_acao -= CUSTO_AGIR
            self.acoes_turno.append("Exploração de recuperação (+2 sustentabilidade)")
            return True, "+2 Sustentabilidade na área de recuperação!"

        elif tipo == TIPO_FINAL:
            # A acao no final e verificar a vitoria (tratado pelo Jogo)
            return True, "Você chegou ao final! Verificando objetivo..."

        return False, f"Nenhuma ação disponível nesta casa ({tipo})."

    def plantar(self, tipo_casa: str) -> tuple[bool, str]:
        """Planta na casa atual. Requer casa de plantio e sementes/mudas."""
        if tipo_casa != TIPO_PLANTIO:
            return False, "Pode plantar apenas em casas de Plantio!"

        if not self.pode_plantar():
            return False, "Sem pontos de ação ou recursos para plantar!"

        if self.inventario["mudas"] > 0:
            self.inventario["mudas"] -= 1
            self.stats["arvores"] += 2   # Muda = 2 arvores (mais eficiente)
            msg = "+2 Árvores plantadas (muda)!"
        else:
            self.inventario["sementes"] -= 1
            self.stats["arvores"] += 1
            msg = "+1 Árvore plantada (semente)!"

        self.modificar_sustentabilidade(2)
        self.pontos_acao -= CUSTO_PLANTAR
        self.acoes_turno.append(f"Plantou: {msg}")
        return True, msg + " | +2 Sustentabilidade"

    # ─────────────────────────────────────────────────────────────────────
    # SUSTENTABILIDADE
    # ─────────────────────────────────────────────────────────────────────

    def modificar_sustentabilidade(self, delta: int):
        """Altera a sustentabilidade, mantendo dentro dos limites."""
        self.sustentabilidade = max(
            SUSTENTABILIDADE_MINIMA,
            self.sustentabilidade + delta,
        )

    def esta_vivo(self) -> bool:
        return self.sustentabilidade > SUSTENTABILIDADE_MINIMA

    # ─────────────────────────────────────────────────────────────────────
    # TURNO
    # ─────────────────────────────────────────────────────────────────────

    def iniciar_turno(self, resultado_dado: int):
        """Configura o novo turno com base no resultado do dado D12.
        Formula: PA = dado // 2  (minimo 3)
        Dado  1-7  -> 3 PA   |  Dado 8-9  -> 4 PA
        Dado 10-11 -> 5 PA   |  Dado 12   -> 6 PA
        """
        self.ultimo_dado = resultado_dado
        pontos = REGRAS_PERSONALIZADAS.calcular_pa(resultado_dado)
        self.pontos_acao = pontos
        self.acoes_turno = []

    def encerrar_turno(self):
        """Incrementa o contador de turnos."""
        self.turno += 1

    def adicionar_pontos_acao(self, bonus: int):
        """Adiciona pontos de acao extras (de eventos positivos)."""
        self.pontos_acao = min(self.pontos_acao + bonus, PONTOS_ACAO_MAX + 4)

    # ─────────────────────────────────────────────────────────────────────
    # APLICAR EVENTO
    # ─────────────────────────────────────────────────────────────────────

    def aplicar_efeito_evento(self, efeito: dict) -> list[str]:
        """
        Aplica os efeitos de um evento ao jogador.
        Retorna lista de mensagens descrevendo o que aconteceu.
        """
        msgs = []

        for chave, valor in efeito.items():
            if chave == "sustentabilidade":
                self.modificar_sustentabilidade(valor)
                sinal = "+" if valor >= 0 else ""
                msgs.append(f"{sinal}{valor} Sustentabilidade")

            elif chave == "agua":
                self.inventario["agua"] = max(0, self.inventario["agua"] + valor)
                sinal = "+" if valor >= 0 else ""
                msgs.append(f"{sinal}{valor} Água")

            elif chave == "sementes":
                self.inventario["sementes"] = max(0, self.inventario["sementes"] + valor)
                sinal = "+" if valor >= 0 else ""
                msgs.append(f"{sinal}{valor} Sementes")

            elif chave == "mudas":
                self.inventario["mudas"] = max(0, self.inventario["mudas"] + valor)
                sinal = "+" if valor >= 0 else ""
                msgs.append(f"{sinal}{valor} Mudas")

            elif chave == "materia_organica":
                self.inventario["materia_organica"] = max(
                    0, self.inventario["materia_organica"] + valor
                )
                sinal = "+" if valor >= 0 else ""
                msgs.append(f"{sinal}{valor} Mat. Orgânica")

            elif chave == "biodiversidade":
                self.stats["biodiversidade"] = max(0, self.stats["biodiversidade"] + valor)
                sinal = "+" if valor >= 0 else ""
                msgs.append(f"{sinal}{valor} Biodiversidade")

            elif chave == "moedas":
                self.inventario["moedas"] = max(0, self.inventario["moedas"] + valor)
                msgs.append(f"+{valor} Moedas")

            elif chave == "pontos_acao_bonus":
                self.adicionar_pontos_acao(valor)
                msgs.append(f"+{valor} Pontos de Ação extras!")

            elif chave == "praga":
                # Praga: perde 1 cultivo se biodiversidade < 3
                if self.stats["biodiversidade"] < 3:
                    self.stats["cultivos"] = max(0, self.stats["cultivos"] - 1)
                    msgs.append("-1 Cultivo (praga sem biodiversidade)")
                else:
                    msgs.append("Praga neutralizada pela biodiversidade!")

        return msgs

    # ─────────────────────────────────────────────────────────────────────
    # VERIFICACAO DE OBJETIVO
    # ─────────────────────────────────────────────────────────────────────

    def verificar_objetivo(self, objetivo: dict) -> tuple[bool, list[str]]:
        """
        Verifica se os requisitos do objetivo foram cumpridos.
        Retorna (cumprido, lista_de_status_por_requisito).
        """
        requisitos = objetivo.get("requisitos", {})
        status = []
        todos_cumpridos = True

        for chave, meta in requisitos.items():
            # Busca o valor atual: stats ou inventario
            atual = self.stats.get(chave, self.inventario.get(chave, 0))
            cumprido = atual >= meta
            if not cumprido:
                todos_cumpridos = False
            marca = "[OK]" if cumprido else "[ ]"
            # Obtem nome amigavel da chave
            nomes = {
                "arvores": "Árvores", "cultivos": "Cultivos",
                "agua_coletada_total": "Água coletada", "floresta_visitada": "Floresta visitada",
                "solo_fertil_visitado": "Solo fértil", "mercado_visitado": "Mercado",
                "compostagem_ativa": "Compostagem", "areas_recuperadas": "Áreas recuperadas",
                "biodiversidade": "Biodiversidade",
            }
            nome = nomes.get(chave, chave)
            status.append(f"{marca} {nome}: {atual}/{meta}")

        return todos_cumpridos, status

    # ─────────────────────────────────────────────────────────────────────
    # RESUMO
    # ─────────────────────────────────────────────────────────────────────

    def resumo(self) -> dict:
        """Retorna um dicionario com o estado completo para exibicao."""
        return {
            "posicao":         self.posicao,
            "turno":           self.turno,
            "direcao":         self.direcao,
            "pontos_acao":     self.pontos_acao,
            "sustentabilidade": self.sustentabilidade,
            "inventario":      dict(self.inventario),
            "stats":           dict(self.stats),
            "ultimo_dado":     self.ultimo_dado,
        }
