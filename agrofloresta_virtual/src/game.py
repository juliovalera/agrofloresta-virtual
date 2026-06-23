# -*- coding: utf-8 -*-
"""
Motor principal do jogo AGROFLORESTA VIRTUAL.
Gerencia a maquina de estados, logica do jogo e renderizacao de todas as telas.

Estados do jogo:
  MENU         - Tela inicial com menu principal
  JOGANDO      - Partida em andamento
  COMO_JOGAR   - Tela de instrucoes
  SOBRE        - Tela "Sobre o projeto"
  CREDITOS     - Tela de creditos
  VITORIA      - Tela de vitoria
  DERROTA      - Tela de derrota

Fases durante JOGANDO:
  ROLAR_DADO       - Aguardando rolar o dado
  ESCOLHER_ACOES   - Jogador utiliza pontos de acao
  POPUP_EVENTO     - Mostrando carta de evento
  POPUP_DESAFIO    - Mostrando desafio de PC
  FIM_TURNO        - Processando fim de turno
"""

import pygame
import random
import math

from .config import (
    LARGURA, ALTURA, FPS, TITULO,
    COR_FUNDO, COR_HEADER, COR_PAINEL, COR_BORDA, COR_CONSOLE,
    BRANCO, PRETO, DOURADO, AMARELO, LARANJA, VERMELHO,
    VERDE_MEDIO, VERDE_CLARO, CINZA_CLARO, CINZA_MEDIO,
    BTN_NORMAL, BTN_HOVER, BTN_ATIVO, BTN_PERIGO,
    OFFSET_X, OFFSET_Y, PAINEL_X, PAINEL_LARGURA, CONSOLE_Y, CONSOLE_ALTURA,
    TURNOS_MAXIMOS, TURNOS_DEMO,
    SUSTENTABILIDADE_VITORIA, SUSTENTABILIDADE_MINIMA,
    TIPOS_CAMINHO, TIPO_EVENTO, TIPO_DESAFIO, TIPO_FINAL, TIPO_RECUPERACAO,
)
from .board import Tabuleiro
from .player import Jogador
from .cards import Baralho, PopupCarta
from .ui import (
    Botao, PainelLateral, ConsoleMsg, PopupUI,
    desenhar_header, renderizar_texto_multilinha, fonte,
)
from .lab_ui import LaboratorioPythonUI
from .asset_generator import (
    fundo_menu, dado_surface, barra_progresso, peao_surface,
)
from .audio import GerenciadorAudio, definir_audio_padrao
from .data import MENSAGENS_PEDAGOGICAS
from .modding import REGRAS_PERSONALIZADAS

# ─────────────────────────────────────────────────────────────────────────────
# CONSTANTES DE ESTADO
# ─────────────────────────────────────────────────────────────────────────────
MENU        = "menu"
JOGANDO     = "jogando"
COMO_JOGAR  = "como_jogar"
SOBRE       = "sobre"
CREDITOS    = "creditos"
LABORATORIO = "laboratorio"
VITORIA     = "vitoria"
DERROTA     = "derrota"

ROLAR_DADO      = "rolar_dado"
ESCOLHER_ACOES  = "escolher_acoes"
POPUP_EVENTO    = "popup_evento"
POPUP_DESAFIO   = "popup_desafio"
FIM_TURNO       = "fim_turno"


class Jogo:
    """
    Classe central do jogo.
    Coordena tabuleiro, jogador, cartas, interface e maquina de estados.
    """

    def __init__(self, tela: pygame.Surface):
        self.tela = tela
        self.estado = MENU
        self.fase = ROLAR_DADO
        self.modo_demo = False

        # Componentes principais (inicializados em iniciar_partida)
        self.tabuleiro: Tabuleiro = None
        self.jogador: Jogador = None
        self.baralho: Baralho = None
        self.popup_carta: PopupCarta = PopupCarta()
        self.popup_ui: PopupUI = PopupUI(LARGURA, ALTURA)
        self.audio = GerenciadorAudio()
        definir_audio_padrao(self.audio)
        self.laboratorio = LaboratorioPythonUI(LARGURA, ALTURA)
        self.laboratorio.definir_codigos(
            REGRAS_PERSONALIZADAS.codigo_pa,
            REGRAS_PERSONALIZADAS.codigo_eventos,
        )

        # UI permanente
        self.painel = PainelLateral(PAINEL_X, OFFSET_Y, PAINEL_LARGURA, CONSOLE_Y - OFFSET_Y)
        self.console = ConsoleMsg(0, CONSOLE_Y, LARGURA, CONSOLE_ALTURA)

        # Botoes do menu principal
        self._botoes_menu: list[Botao] = []
        self._criar_botoes_menu()

        # Botoes durante o jogo
        self._botoes_jogo: dict[str, Botao] = {}
        self._criar_botoes_jogo()

        # Botao "Voltar" para telas secundarias
        # Botao fixo no cabecalho: sempre visivel independente do scroll
        self._botao_voltar = Botao(
            LARGURA - 162, 18, 152, 40, "  < VOLTAR",
            (55, 130, 50), (85, 175, 65), tamanho_fonte=15,
        )

        # Botao de tela cheia (visivel em todas as telas)
        self._btn_fullscreen = Botao(
            LARGURA - 320, 20, 148, 36, "[ ] Tela Cheia",
            (40, 80, 40), (65, 120, 60), tamanho_fonte=13,
            tooltip="F11 - Alternar tela cheia",
        )
        self._btn_audio = Botao(
            LARGURA - 638, 20, 100, 36, "",
            (38, 88, 52), (62, 125, 74), tamanho_fonte=13,
        )
        self._btn_ajuda_jogo = Botao(
            LARGURA - 530, 20, 96, 36, "Ajuda",
            (45, 95, 45), (70, 135, 65), tamanho_fonte=13,
            tooltip="Abre as instrucoes e volta para a partida",
        )
        self._btn_menu_jogo = Botao(
            LARGURA - 426, 20, 96, 36, "Menu",
            (90, 58, 18), (130, 85, 30), tamanho_fonte=13,
            tooltip="Volta ao menu inicial e abandona a partida atual",
        )
        self._atualizar_botao_audio()
        self._estado_retorno_info = MENU

        # Animacao do dado
        self._dado_animando = False
        self._dado_timer = 0.0
        self._dado_valor_anim = 0
        self._dado_duracao = 0.8   # segundos de animacao

        # Mensagem pedagogica rotativa
        self._msg_ped_idx = 0
        self._msg_ped_timer = 0.0
        self._msg_ped_intervalo = 8.0  # trocar a cada 8s

        # Informacoes da ultima partida (para tela de vitoria/derrota)
        self._info_fim: dict = {}

        # Scroll de telas de texto
        self._scroll_y = 0

        # Cache do fundo do menu
        self._fundo_menu_surf: pygame.Surface = None

    # ─────────────────────────────────────────────────────────────────────
    # CRIACAO DE BOTOES
    # ─────────────────────────────────────────────────────────────────────

    def _criar_botoes_menu(self):
        cx = LARGURA // 2
        configs = [
            ("Jogar",       BTN_NORMAL,  BTN_HOVER),
            ("Modo Demo",   (60, 130, 80), (80, 165, 100)),
            ("Como Jogar",  BTN_NORMAL,  BTN_HOVER),
            ("Laboratorio Python", BTN_NORMAL, BTN_HOVER),
            ("Sobre",       BTN_NORMAL,  BTN_HOVER),
            ("Créditos",    BTN_NORMAL,  BTN_HOVER),
            ("Sair",        BTN_PERIGO,  (220, 60, 60)),
        ]
        larg, alt = 240, 46
        y_start = ALTURA // 2 - (len(configs) * (alt + 10)) // 2 + 30
        self._botoes_menu = []
        for i, (texto, cn, ch) in enumerate(configs):
            bx = cx - larg // 2
            by = y_start + i * (alt + 10)
            self._botoes_menu.append(Botao(bx, by, larg, alt, texto, cn, ch, tamanho_fonte=18))

    def _criar_botoes_jogo(self):
        """Cria os botoes de acao usados durante a partida."""
        # Dimensoes base
        bx0   = PAINEL_X + 4
        bfull = PAINEL_LARGURA - 8        # largura total disponivel (591 px)
        bh    = 42                        # altura uniforme dos botoes
        gap   = 5                         # espaco entre linhas/colunas
        bhalf = (bfull - gap) // 2        # largura de metade (293 px)
        bthird= (bfull - gap * 2) // 3   # largura de um terco (193 px)

        # Ancora na base do painel (acima do console)
        # 4 linhas: y4 (baixo) -> y1 (cima)
        y4 = CONSOLE_Y - bh - 4                     # linha 4: encerrar + reiniciar
        y3 = y4 - bh - gap                           # linha 3: plantar
        y2 = y3 - bh - gap                           # linha 2: avancar + agir
        y1 = y2 - bh - gap                           # linha 1: rolar dado

        self._botoes_jogo = {
            # Botao rolar dado: ocupa linha 1 completa
            "rolar_dado": Botao(
                bx0, y1, bfull, bh,
                "ROLAR DADO  (D12)",
                (160, 110, 15), (210, 155, 25),
                tamanho_fonte=18,
                tooltip="Rola o dado de 12 faces para obter pontos de ação",
            ),
            # Linha 2: avancar | agir
            "avancar": Botao(
                bx0, y2, bhalf, bh,
                "Avançar  [1 PA]",
                BTN_NORMAL, BTN_HOVER, tamanho_fonte=14,
                tooltip="Avança 1 casa no caminho (1 ponto de ação)",
            ),
            "agir": Botao(
                bx0 + bhalf + gap, y2, bhalf, bh,
                "Agir na Casa  [1 PA]",
                BTN_NORMAL, BTN_HOVER, tamanho_fonte=14,
                tooltip="Executa a ação da casa atual",
            ),
            # Linha 3: plantar ocupa a largura total
            "plantar": Botao(
                bx0, y3, bfull, bh,
                "Plantar  [2 PA]",
                (50, 130, 45), (80, 170, 60), tamanho_fonte=14,
                tooltip="Planta na casa de Plantio (requer sementes ou mudas)",
            ),
            # Linha 4: encerrar turno (3/4) | reiniciar (1/4)
            "encerrar": Botao(
                bx0, y4, bfull - bthird - gap, bh,
                "Encerrar Turno  (próxima rodada)",
                (90, 58, 18), (130, 85, 30), tamanho_fonte=14,
                tooltip="Finaliza as ações deste turno",
            ),
            "reiniciar": Botao(
                bx0 + bfull - bthird, y4, bthird, bh,
                "Reiniciar",
                BTN_PERIGO, (220, 60, 60), tamanho_fonte=13,
                tooltip="Reinicia a partida do zero",
            ),
        }

    # ─────────────────────────────────────────────────────────────────────
    # INICIAR PARTIDA
    # ─────────────────────────────────────────────────────────────────────

    def iniciar_partida(self, demo: bool = False):
        """Inicia (ou reinicia) uma partida."""
        self.modo_demo = demo
        self.tabuleiro = Tabuleiro()
        self.jogador = Jogador()
        self.baralho = Baralho()
        self.baralho.sortear_objetivo()
        self.popup_carta = PopupCarta()
        self.popup_ui = PopupUI(LARGURA, ALTURA)
        self.console.limpar()
        self.fase = ROLAR_DADO
        self.estado = JOGANDO
        self._dado_animando = False
        self._info_fim = {}

        obj_titulo = self.baralho.objetivo_titulo()
        self.console.adicionar(
            f"Partida iniciada! Objetivo: {obj_titulo}", (180, 230, 180)
        )
        self.console.adicionar(
            "Dica: Role o dado para começar seu primeiro turno!", CINZA_CLARO
        )
        if demo:
            self.console.adicionar(
                "[MODO DEMO] Partida rápida com foco na demonstração.", (255, 220, 80)
            )

    # ─────────────────────────────────────────────────────────────────────
    # LOOP PRINCIPAL: PROCESSAR EVENTO
    # ─────────────────────────────────────────────────────────────────────

    def _abrir_tela_info(self, estado_destino: str, retorno: str = MENU):
        """Abre uma tela secundaria e registra o estado de retorno."""
        self._estado_retorno_info = retorno
        self._scroll_y = 0
        self.estado = estado_destino

    def _abrir_laboratorio(self, retorno: str = MENU):
        """Abre o laboratorio Python sincronizado com as regras atuais."""
        self._estado_retorno_info = retorno
        self.laboratorio.definir_codigos(
            REGRAS_PERSONALIZADAS.codigo_pa,
            REGRAS_PERSONALIZADAS.codigo_eventos,
        )
        self.laboratorio.set_status(
            REGRAS_PERSONALIZADAS.status_inicial,
            (190, 220, 180),
        )
        self.estado = LABORATORIO

    def _voltar_tela_info(self):
        """Retorna da tela secundaria para o estado de origem."""
        self.estado = self._estado_retorno_info

    def _voltar_menu_inicial(self):
        """Volta ao menu inicial e interrompe a partida atual."""
        self._dado_animando = False
        self.popup_carta.fechar()
        self._scroll_y = 0
        self.estado = MENU

    def _atualizar_botao_audio(self):
        """Sincroniza o botao de audio com o estado atual do mixer."""
        self._btn_audio.texto = self.audio.rotulo_botao
        self._btn_audio.tooltip = self.audio.tooltip_botao
        self._btn_audio.habilitado = self.audio.disponivel

    def _alternar_audio(self):
        """Liga ou desliga os efeitos sonoros."""
        self.audio.alternar()
        self._atualizar_botao_audio()

    def _desenhar_controles_globais(self):
        """Desenha controles globais do cabecalho."""
        self._btn_audio.desenhar(self.tela)
        self._btn_fullscreen.desenhar(self.tela)

    def _toggle_fullscreen(self):
        """Alterna entre modo janela e tela cheia.
        Usa pygame.SCALED para que o conteudo 1200x750 seja automaticamente
        escalado para preencher a tela real, sem distorcer coordenadas do mouse.
        """
        flags = self.tela.get_flags()
        if flags & pygame.FULLSCREEN:
            pygame.display.set_mode((LARGURA, ALTURA), pygame.RESIZABLE | pygame.SCALED)
            self._btn_fullscreen.texto = "[ ] Tela Cheia"
        else:
            pygame.display.set_mode((LARGURA, ALTURA), pygame.FULLSCREEN | pygame.SCALED)
            self._btn_fullscreen.texto = "[X] Sair Tela Cheia"
        self.tela = pygame.display.get_surface()

    def processar_evento(self, event: pygame.event.Event):
        """Roteia eventos para o handler do estado atual."""
        # F11 = fullscreen toggle
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
            self._toggle_fullscreen()
            return

        if self._btn_audio.processar_evento(event):
            self._alternar_audio()
            return

        # Botao fullscreen visivel em todas as telas
        if self._btn_fullscreen.processar_evento(event):
            self._toggle_fullscreen()
            return

        if self.estado == MENU:
            self._evento_menu(event)
        elif self.estado == JOGANDO:
            self._evento_jogo(event)
        elif self.estado == LABORATORIO:
            self._evento_laboratorio(event)
        elif self.estado in (COMO_JOGAR, SOBRE, CREDITOS):
            self._evento_tela_info(event)
        elif self.estado in (VITORIA, DERROTA):
            self._evento_fim(event)

    # ─────────────────────────────────────────────────────────────────────
    # ATUALIZAR (chamado a cada frame)
    # ─────────────────────────────────────────────────────────────────────

    def atualizar(self, dt: float):
        """Atualiza logica dependente de tempo."""
        pos = pygame.mouse.get_pos()

        # Rotacao da mensagem pedagogica
        self._msg_ped_timer += dt
        if self._msg_ped_timer >= self._msg_ped_intervalo:
            self._msg_ped_timer = 0
            self._msg_ped_idx = (self._msg_ped_idx + 1) % len(MENSAGENS_PEDAGOGICAS)

        # Animacao do dado (pausada fora da tela de jogo)
        if self.estado == JOGANDO and self._dado_animando:
            self._dado_timer += dt
            self._dado_valor_anim = random.randint(1, 12)
            if self._dado_timer >= self._dado_duracao:
                self._dado_animando = False
                self._finalizar_rolagem_dado()

        # Hover dos botoes ativos
        if self.estado == MENU:
            for btn in self._botoes_menu:
                btn.atualizar_hover(pos)
        elif self.estado == JOGANDO:
            for btn in self._botoes_jogo.values():
                btn.atualizar_hover(pos)
            self._btn_ajuda_jogo.atualizar_hover(pos)
            self._btn_menu_jogo.atualizar_hover(pos)
        elif self.estado == LABORATORIO:
            self._botao_voltar.atualizar_hover(pos)
            self.laboratorio.atualizar(pos)
        elif self.estado in (COMO_JOGAR, SOBRE, CREDITOS):
            self._botao_voltar.atualizar_hover(pos)
        self._btn_audio.atualizar_hover(pos)
        # Fullscreen button hover em todos os estados
        self._btn_fullscreen.atualizar_hover(pos)

    # ─────────────────────────────────────────────────────────────────────
    # DESENHAR
    # ─────────────────────────────────────────────────────────────────────

    def desenhar(self):
        """Roteia o desenho para o estado atual."""
        if self.estado == MENU:
            self._desenhar_menu()
        elif self.estado == JOGANDO:
            self._desenhar_jogo()
        elif self.estado == LABORATORIO:
            self._desenhar_laboratorio()
        elif self.estado == COMO_JOGAR:
            self._desenhar_como_jogar()
        elif self.estado == SOBRE:
            self._desenhar_sobre()
        elif self.estado == CREDITOS:
            self._desenhar_creditos()
        elif self.estado == VITORIA:
            self._desenhar_vitoria()
        elif self.estado == DERROTA:
            self._desenhar_derrota()

    # ─────────────────────────────────────────────────────────────────────
    # MENU PRINCIPAL
    # ─────────────────────────────────────────────────────────────────────

    def _evento_menu(self, event):
        acoes = ["jogar", "demo", "como_jogar", "laboratorio", "sobre", "creditos", "sair"]
        for i, btn in enumerate(self._botoes_menu):
            if btn.processar_evento(event):
                acao = acoes[i]
                if acao == "jogar":
                    self.iniciar_partida(demo=False)
                elif acao == "demo":
                    self.iniciar_partida(demo=True)
                elif acao == "como_jogar":
                    self._abrir_tela_info(COMO_JOGAR, MENU)
                elif acao == "laboratorio":
                    self._abrir_laboratorio(MENU)
                elif acao == "sobre":
                    self._abrir_tela_info(SOBRE, MENU)
                elif acao == "creditos":
                    self._abrir_tela_info(CREDITOS, MENU)
                elif acao == "sair":
                    pygame.quit()
                    import sys; sys.exit()
                break

        # Scroll com roda do mouse
        if event.type == pygame.MOUSEWHEEL:
            self._scroll_y = max(0, self._scroll_y - event.y * 20)

    def _desenhar_menu(self):
        # Fundo com arvores decorativas
        if self._fundo_menu_surf is None:
            self._fundo_menu_surf = fundo_menu(LARGURA, ALTURA)
        self.tela.blit(self._fundo_menu_surf, (0, 0))

        # Controles globais do cabecalho
        self._desenhar_controles_globais()

        # Titulo principal
        fnt_titulo = fonte(38, True)
        fnt_sub    = fonte(18)
        fnt_msg    = fonte(14)

        titulo = "AGROFLORESTA VIRTUAL"
        sub1   = "Faça o Seu Jogo"
        t1 = fnt_titulo.render(titulo, True, DOURADO)
        t2 = fnt_sub.render(sub1, True, (180, 240, 140))

        # Sombra do titulo
        sombra = fnt_titulo.render(titulo, True, (0, 0, 0))
        self.tela.blit(sombra, (LARGURA // 2 - t1.get_width() // 2 + 2, 62))
        self.tela.blit(t1, (LARGURA // 2 - t1.get_width() // 2, 60))
        self.tela.blit(t2, (LARGURA // 2 - t2.get_width() // 2, 104))

        # Linha decorativa
        pygame.draw.line(self.tela, (80, 160, 60),
                         (LARGURA // 2 - 200, 132), (LARGURA // 2 + 200, 132), 2)

        # Botoes
        for btn in self._botoes_menu:
            btn.desenhar(self.tela)

        # Mensagem pedagogica rotativa na base
        msg = MENSAGENS_PEDAGOGICAS[self._msg_ped_idx]
        mt = fnt_msg.render(msg, True, (160, 220, 160))
        self.tela.blit(mt, (LARGURA // 2 - mt.get_width() // 2, ALTURA - 28))

        # Linha de rodape
        fnt_rd = fonte(11)
        rd = "Projeto educacional  |  CIEBP / Secretaria da Educação de SP  |  Desenvolvido por Julio Cesar Valera"
        rdt = fnt_rd.render(rd, True, (100, 140, 100))
        self.tela.blit(rdt, (LARGURA // 2 - rdt.get_width() // 2, ALTURA - 14))

    def _evento_laboratorio(self, event):
        if self._botao_voltar.processar_evento(event):
            self._voltar_tela_info()
            return

        acao = self.laboratorio.processar_evento(event)
        if acao == "consumido":
            return

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._voltar_tela_info()
            return

        if acao == "validar":
            if self.laboratorio.aba_ativa == "pa":
                ok, msg, _ = REGRAS_PERSONALIZADAS.validar_pa(
                    self.laboratorio.codigo_pa_atual()
                )
            else:
                ok, msg, _ = REGRAS_PERSONALIZADAS.validar_eventos(
                    self.laboratorio.codigo_eventos_atual()
                )
            self.laboratorio.set_status(
                msg,
                (120, 220, 120) if ok else (230, 140, 100),
            )
            return

        if acao == "aplicar":
            ok, msg = REGRAS_PERSONALIZADAS.aplicar(
                self.laboratorio.codigo_pa_atual(),
                self.laboratorio.codigo_eventos_atual(),
            )
            if ok:
                if self.baralho is not None:
                    self.baralho.recarregar_eventos_ativos()
                self.laboratorio.set_status(
                    "Regras aplicadas com sucesso. Novos turnos e novos eventos usarao esse codigo.",
                    (120, 220, 120),
                )
            else:
                self.laboratorio.set_status(msg, (230, 140, 100))
            return

        if acao == "resetar":
            REGRAS_PERSONALIZADAS.resetar()
            self.laboratorio.definir_codigos(
                REGRAS_PERSONALIZADAS.codigo_pa,
                REGRAS_PERSONALIZADAS.codigo_eventos,
            )
            if self.baralho is not None:
                self.baralho.recarregar_eventos_ativos()
            self.laboratorio.set_status(
                "Codigo original restaurado com sucesso.",
                (200, 220, 160),
            )
            return

    def _desenhar_laboratorio(self):
        self.tela.fill((14, 36, 14))
        desenhar_header(
            self.tela,
            "LABORATORIO PYTHON",
            "Edite regras do jogo sem sair da aplicacao",
        )
        self._desenhar_controles_globais()
        self._botao_voltar.desenhar(self.tela)
        self.laboratorio.desenhar(
            self.tela,
            REGRAS_PERSONALIZADAS.amostra_pa(),
            len(REGRAS_PERSONALIZADAS.eventos_ativos()),
            (
                REGRAS_PERSONALIZADAS.codigo_pa != REGRAS_PERSONALIZADAS.codigo_pa_padrao
                or REGRAS_PERSONALIZADAS.codigo_eventos
                != REGRAS_PERSONALIZADAS.codigo_eventos_padrao
            ),
        )

    # ─────────────────────────────────────────────────────────────────────
    # JOGO EM ANDAMENTO
    # ─────────────────────────────────────────────────────────────────────

    def _evento_jogo(self, event):
        """Processa eventos durante a partida."""
        # Popup ativo: redireciona eventos para o popup
        if self.popup_carta.ativo:
            resultado = self.popup_ui.processar_evento(event, self.popup_carta)
            if resultado == "ok":
                self._fechar_popup_e_continuar()
            elif resultado.startswith("opcao_"):
                idx = int(resultado.split("_")[1])
                acertou = self.popup_carta.responder_desafio(idx)
                # Habilita botao confirmar
                self.popup_ui.botao_ok.habilitado = True
                if acertou:
                    bonus_s = self.popup_carta.carta.get("bonus_sustentabilidade", 2)
                    bonus_m = self.popup_carta.carta.get("bonus_moedas", 2)
                    self.jogador.modificar_sustentabilidade(bonus_s)
                    self.jogador.inventario["moedas"] += bonus_m
                    self.popup_carta.msgs_efeito = [
                        f"+{bonus_s} Sustentabilidade", f"+{bonus_m} Moedas"
                    ]
                    self.console.adicionar("Desafio correto! Bônus ganho.", (80, 230, 80))
                    self.audio.tocar("correct")
                else:
                    self.console.adicionar("Resposta incorreta. Continue estudando!", (230, 150, 80))
                    self.audio.tocar("wrong")
            return

        if self._btn_ajuda_jogo.processar_evento(event):
            self._abrir_tela_info(COMO_JOGAR, JOGANDO)
            return

        if self._btn_menu_jogo.processar_evento(event):
            self._voltar_menu_inicial()
            return

        # Botao reiniciar (sempre visivel durante jogo)
        if self._botoes_jogo["reiniciar"].processar_evento(event):
            self.iniciar_partida(self.modo_demo)
            return

        if self.fase == ROLAR_DADO:
            if self._botoes_jogo["rolar_dado"].processar_evento(event):
                self._iniciar_rolagem_dado()

        elif self.fase == ESCOLHER_ACOES:
            self._processar_acoes_jogo(event)

    def _iniciar_rolagem_dado(self):
        """Inicia a animacao de rolagem do dado."""
        self._dado_animando = True
        self._dado_timer = 0.0
        self.fase = ROLAR_DADO   # mantido durante animacao
        self.audio.tocar("roll")

    def _finalizar_rolagem_dado(self):
        """Apos a animacao, define o resultado definitivo do dado."""
        resultado = random.randint(1, 12)
        self.jogador.iniciar_turno(resultado)
        self.fase = ESCOLHER_ACOES

        # Atualiza habilitacao dos botoes
        self._atualizar_habilitacao_botoes()
        self.console.adicionar(
            f"Turno {self.jogador.turno} | Dado: {resultado} | "
            f"Pontos de ação: {self.jogador.pontos_acao}",
            (220, 220, 100),
        )

    def _processar_acoes_jogo(self, event):
        """Processa as acoes do jogador durante o turno."""
        total = self.tabuleiro.total_casas()
        tipo_atual = TIPOS_CAMINHO[self.jogador.posicao]

        if self._botoes_jogo["avancar"].processar_evento(event):
            if self.jogador.avancar(total):
                self.tabuleiro.marcar_visitada(self.jogador.posicao)
                tipo_novo = TIPOS_CAMINHO[self.jogador.posicao]
                self.console.adicionar(
                    f"Avançou para casa {self.jogador.posicao}: {tipo_novo.replace('_',' ').upper()}",
                    (180, 220, 180),
                )
                self.audio.tocar("advance")
                # Efeito automatico ao entrar em casa de recuperacao
                if tipo_novo == TIPO_RECUPERACAO:
                    self.jogador.modificar_sustentabilidade(2)
                    self.console.adicionar("Área de recuperação! +2 Sustentabilidade.", (80, 230, 120))
                    self.audio.tocar("positive")

                # Verificar se chegou ao final
                if tipo_novo == TIPO_FINAL:
                    self._verificar_condicao_fim()
                    return

                # Disparar evento automatico ao entrar em casa de evento
                if tipo_novo == TIPO_EVENTO:
                    self._abrir_evento()
                    return
            else:
                self.console.adicionar("Nao e possivel avancar agora.", (200, 150, 80))
                self.audio.tocar("negative")
            self._atualizar_habilitacao_botoes()

        elif self._botoes_jogo["agir"].processar_evento(event):
            recurso_disp = self.tabuleiro.recurso_esta_disponivel(self.jogador.posicao)
            ok, msg = self.jogador.agir_na_casa(tipo_atual, recurso_disp)
            if ok:
                self.tabuleiro.usar_recurso(self.jogador.posicao)
                self.console.adicionar(msg, (140, 220, 140))
                self.audio.tocar("positive")
            else:
                self.console.adicionar(msg, (200, 150, 80))
                self.audio.tocar("negative")
            self._atualizar_habilitacao_botoes()

        elif self._botoes_jogo["plantar"].processar_evento(event):
            ok, msg = self.jogador.plantar(tipo_atual)
            if ok:
                self.console.adicionar(msg, (100, 230, 100))
                self.audio.tocar("positive")
            else:
                self.console.adicionar(msg, (200, 150, 80))
                self.audio.tocar("negative")
            self._atualizar_habilitacao_botoes()

        elif self._botoes_jogo["encerrar"].processar_evento(event):
            self._encerrar_turno()

        # Se ficou sem pontos de acao, encerra o turno automaticamente
        elif self.jogador.pontos_acao <= 0:
            self._encerrar_turno()

        # Verificar se casa atual e desafio e o jogador ainda nao interagiu
        if (self.fase == ESCOLHER_ACOES
                and tipo_atual == TIPO_DESAFIO
                and self.tabuleiro.recurso_esta_disponivel(self.jogador.posicao)):
            # Disparar desafio ao entrar pela primeira vez
            pass   # O desafio e ativado pela acao "Agir na Casa"

    def _atualizar_habilitacao_botoes(self):
        """Habilita/desabilita botoes com base no estado atual do jogador."""
        if self.fase != ESCOLHER_ACOES:
            for key in ("avancar", "agir", "plantar", "encerrar"):
                self._botoes_jogo[key].habilitado = False
            return

        j = self.jogador
        total = self.tabuleiro.total_casas()
        tipo = TIPOS_CAMINHO[j.posicao]

        self._botoes_jogo["avancar"].habilitado = j.pode_avancar(total)
        self._botoes_jogo["agir"].habilitado = (
            j.pode_agir() and tipo not in (TIPO_EVENTO, TIPO_FINAL)
        )
        self._botoes_jogo["plantar"].habilitado = (
            j.pode_plantar() and tipo == "plantio"
        )
        self._botoes_jogo["encerrar"].habilitado = True

    def _abrir_evento(self):
        """Sorteia e exibe uma carta de evento."""
        evento = self.baralho.proximo_evento()
        self.popup_carta.abrir_evento(evento)
        self.popup_ui.preparar(self.popup_carta)
        self.fase = POPUP_EVENTO
        self.audio.tocar("event")

    def _abrir_desafio(self):
        """Sorteia e exibe um desafio de PC."""
        desafio = self.baralho.proximo_desafio()
        self.popup_carta.abrir_desafio(desafio)
        self.popup_ui.preparar(self.popup_carta)
        self.fase = POPUP_DESAFIO
        self.audio.tocar("challenge")

    def _fechar_popup_e_continuar(self):
        """Fecha o popup ativo e aplica seus efeitos."""
        if self.popup_carta.tipo == "evento":
            efeito = self.popup_carta.carta.get("efeito", {})
            msgs = self.jogador.aplicar_efeito_evento(efeito)
            for m in msgs:
                self.console.adicionar(m, (200, 230, 200))
            self.tabuleiro.usar_recurso(self.jogador.posicao)
            if self.popup_carta.carta.get("tipo") == "positivo":
                self.audio.tocar("positive")
            else:
                self.audio.tocar("negative")

        self.popup_carta.fechar()
        self.fase = ESCOLHER_ACOES
        self._atualizar_habilitacao_botoes()

        # Verificar condicoes de derrota apos evento negativo
        if not self.jogador.esta_vivo():
            self._finalizar_partida(vitoria=False, motivo="sustentabilidade_zero")

    def _encerrar_turno(self):
        """Finaliza o turno e verifica condicoes de fim de jogo."""
        self.audio.tocar("turn_end")
        self.jogador.encerrar_turno()
        self.fase = ROLAR_DADO
        self._atualizar_habilitacao_botoes()

        maxturno = TURNOS_DEMO if self.modo_demo else TURNOS_MAXIMOS

        # Verificar se esgotou os turnos
        if self.jogador.turno > maxturno:
            # Verificar se cumpriu o objetivo antes de decretar derrota
            cumprido, _ = self.jogador.verificar_objetivo(self.baralho.objetivo_atual or {})
            if cumprido and self.jogador.sustentabilidade >= SUSTENTABILIDADE_VITORIA:
                self._finalizar_partida(vitoria=True)
            else:
                self._finalizar_partida(vitoria=False, motivo="turnos_esgotados")
            return

        # Exibir mensagem pedagogica periodica
        if self.jogador.turno % 3 == 0:
            idx = (self.jogador.turno // 3) % len(MENSAGENS_PEDAGOGICAS)
            self.console.adicionar(
                MENSAGENS_PEDAGOGICAS[idx], (160, 220, 180)
            )

        self.console.adicionar(
            f"Fim do turno {self.jogador.turno - 1}. Proximo turno: {self.jogador.turno}/{maxturno}",
            (180, 180, 200),
        )

    def _verificar_condicao_fim(self):
        """Verifica vitoria ao chegar na casa final."""
        cumprido, status = self.jogador.verificar_objetivo(self.baralho.objetivo_atual or {})
        sust_ok = self.jogador.sustentabilidade >= SUSTENTABILIDADE_VITORIA
        if cumprido and sust_ok:
            self._finalizar_partida(vitoria=True)
        elif cumprido:
            self.console.adicionar(
                f"Chegou ao final! Objetivo cumprido, mas sustentabilidade insuficiente: "
                f"{self.jogador.sustentabilidade}/{SUSTENTABILIDADE_VITORIA}",
                (230, 180, 80),
            )
            self.fase = ESCOLHER_ACOES
            self._atualizar_habilitacao_botoes()
        else:
            self.console.adicionar(
                "Chegou ao final, mas o objetivo não foi cumprido!", (230, 120, 80)
            )
            self.fase = ESCOLHER_ACOES
            self._atualizar_habilitacao_botoes()

    def _finalizar_partida(self, vitoria: bool, motivo: str = ""):
        """Finaliza a partida e prepara informacoes de resumo."""
        cumprido, status = self.jogador.verificar_objetivo(self.baralho.objetivo_atual or {})
        self._info_fim = {
            "vitoria": vitoria,
            "motivo": motivo,
            "turno": self.jogador.turno,
            "sustentabilidade": self.jogador.sustentabilidade,
            "objetivo": self.baralho.objetivo_titulo(),
            "status_objetivo": status,
            "stats": dict(self.jogador.stats),
            "inventario": dict(self.jogador.inventario),
            "bonus": self.baralho.objetivo_bonus_pontos() if vitoria else 0,
            "mensagem": (
                self.baralho.objetivo_mensagem_vitoria()
                if vitoria
                else "Continue praticando! Cada tentativa e um aprendizado."
            ),
        }
        self.audio.tocar("victory" if vitoria else "defeat")
        self.estado = VITORIA if vitoria else DERROTA

    def _desenhar_jogo(self):
        """Desenha o estado de jogo em andamento."""
        self.tela.fill(COR_FUNDO)
        desenhar_header(
            self.tela,
            TITULO,
            f"Turno {self.jogador.turno}  |  {self.baralho.objetivo_titulo()}",
        )

        self._btn_ajuda_jogo.desenhar(self.tela)
        self._btn_menu_jogo.desenhar(self.tela)

        # Controles globais do cabecalho
        self._desenhar_controles_globais()

        # Tabuleiro
        self.tabuleiro.desenhar(
            self.tela,
            self.jogador.posicao,
        )

        # Painel lateral:
        # 1) Fundo escuro em altura total (sem clip) — evita faixa bege abaixo do painel
        pygame.draw.rect(self.tela, COR_PAINEL, self.painel.rect, border_radius=8)
        pygame.draw.rect(self.tela, COR_BORDA,  self.painel.rect, 2, border_radius=8)
        # 2) Conteudo clipa acima da area dos botoes para nao sobrepor
        _btn_top = self._botoes_jogo["rolar_dado"].rect.top
        _clip_painel = pygame.Rect(
            PAINEL_X, OFFSET_Y,
            PAINEL_LARGURA,
            _btn_top - OFFSET_Y - 4,
        )
        self.tela.set_clip(_clip_painel)
        self.painel.desenhar(
            self.tela, self.jogador, self.baralho, self.modo_demo,
            max_y=_clip_painel.bottom,
        )
        self.tela.set_clip(None)

        # Botoes de acao
        self._desenhar_botoes_jogo()

        # Console
        self.console.desenhar(self.tela)

        # Popup (se ativo)
        if self.popup_carta.ativo:
            self.popup_ui.desenhar(self.tela, self.popup_carta)

    def _desenhar_botoes_jogo(self):
        """Desenha os botoes de acao no painel."""
        btns = self._botoes_jogo
        if self.fase == ROLAR_DADO and not self._dado_animando:
            # Exibe apenas o botao rolar dado e o dado anterior
            btns["rolar_dado"].desenhar(self.tela)
            dado_surf = dado_surface(self.jogador.ultimo_dado, 56)
            dx = btns["rolar_dado"].rect.right - 66
            dy = btns["rolar_dado"].rect.y - 4
            self.tela.blit(dado_surf, (dx, dy))

        elif self._dado_animando:
            dado_surf = dado_surface(self._dado_valor_anim, 56)
            cx = PAINEL_X + PAINEL_LARGURA // 2 - 28
            self.tela.blit(dado_surf, (cx, btns["rolar_dado"].rect.y - 4))
            fnt_a = fonte(16)
            at = fnt_a.render("Rolando...", True, AMARELO)
            self.tela.blit(at, (PAINEL_X + 14, btns["rolar_dado"].rect.y + 10))

        elif self.fase == ESCOLHER_ACOES:
            # Dado com valor atual no canto do painel
            dado_surf = dado_surface(self.jogador.ultimo_dado, 50)
            self.tela.blit(dado_surf, (PAINEL_X + PAINEL_LARGURA - 58, OFFSET_Y + 6))

            for key in ("avancar", "agir", "plantar", "encerrar"):
                btns[key].desenhar(self.tela)

        # Reiniciar sempre visivel (linha 4, lado direito)
        btns["reiniciar"].desenhar(self.tela)

    # ─────────────────────────────────────────────────────────────────────
    # TELA: COMO JOGAR
    # ─────────────────────────────────────────────────────────────────────

    def _evento_tela_info(self, event):
        if self._botao_voltar.processar_evento(event):
            self._voltar_tela_info()
        if event.type == pygame.MOUSEWHEEL:
            self._scroll_y = max(0, self._scroll_y - event.y * 25)
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                self._voltar_tela_info()

    def _desenhar_como_jogar(self):
        self.tela.fill((14, 36, 14))
        desenhar_header(self.tela, "COMO JOGAR", "Aprenda as regras do jogo")
        self._desenhar_controles_globais()
        self._botao_voltar.desenhar(self.tela)
        area_conteudo = pygame.Rect(10, OFFSET_Y + 4, LARGURA - 20, ALTURA - OFFSET_Y - 68)
        pygame.draw.rect(self.tela, (20, 50, 20), area_conteudo, border_radius=6)
        pygame.draw.rect(self.tela, (60, 130, 55), area_conteudo, 1, border_radius=6)

        surf_txt = pygame.Surface((LARGURA - 60, 3000))
        surf_txt.fill((20, 50, 20))
        fnt_h = fonte(22, True)

        y = 12
        secoes = [
            ("OBJETIVO DO JOGO",
             "Complete a carta de objetivo sorteada no início da partida E alcance "
             "pontuação mínima de 40 de Sustentabilidade para vencer!"),
            ("ESTRUTURA DO TURNO",
             "1. Role o Dado D12\n"
             "2. Receba Pontos de Ação (mín 3, máx 6)\n"
             "3. Use ações: Avançar (1PA), Agir na Casa (1PA), Plantar (2PA)\n"
             "4. Encerre o turno (ou quando os pontos acabam)"),
            ("TIPOS DE CASA",
             "FLORESTA: Observar (+1 biodiversidade, +1 sustentabilidade)\n"
             "ÁGUA: Coletar (+1 água no inventário)\n"
             "SOLO FÉRTIL: Examinar (+1 matéria orgânica)\n"
             "PLANTIO: Plantar (gasta sementes/mudas, ganha árvores)\n"
             "CULTIVO: Colher (+1 cultivo, +1 moeda)\n"
             "ANIMAIS: Proteger (+1 biodiversidade)\n"
             "MERCADO: Negociar (cultivos por moedas)\n"
             "DESAFIO: Responder questão de Pensamento Computacional\n"
             "EVENTO: Carta de evento (positivo ou negativo!)\n"
             "DEGRADAÇÃO: Recuperar (gasta 1 água + 1 mat.org, +4 sustentabilidade)\n"
             "COMPOSTAGEM: Compostar (gasta 1 mat.org, +3 sustentabilidade)\n"
             "RECUPERAÇÃO: Bônus automático (+2 sustentabilidade)"),
            ("RECURSOS (INVENTÁRIO)",
             "Água, Sementes, Mudas, Matéria Orgânica, Moedas Ecológicas\n"
             "Estatísticas: Árvores, Cultivos, Biodiversidade (são cumulativas)"),
            ("VITÓRIA",
             "Cumpra todos os requisitos da sua carta de objetivo E tenha\n"
             "pelo menos 40 pontos de Sustentabilidade ao encerrar o turno ou chegar ao final."),
            ("DERROTA",
             "Sustentabilidade zera - cuide do ambiente!\n"
             "Ou: esgote todos os turnos sem cumprir o objetivo."),
            ("PENSAMENTO COMPUTACIONAL",
             "As ações formam uma sequência de decisões: Avançar, Agir e Plantar quando possível.\n"
             "Cada turno é como programar um agente para tomar decisões!\n"
             "Desafios testam conceitos de decomposição, padrões e algoritmos."),
            ("DICAS",
             "- Comece coletando água e matéria orgânica\n"
             "- Plante cedo para acumular árvores\n"
             "- Visite florestas e animais para ganhar biodiversidade\n"
             "- Biodiversidade protege contra pragas (eventos negativos)\n"
             "- Compostar é uma forma eficiente de ganhar sustentabilidade"),
        ]

        COR_TEXTO = (220, 240, 210)
        for titulo_sec, conteudo in secoes:
            t = fnt_h.render(titulo_sec, True, DOURADO)
            surf_txt.blit(t, (8, y)); y += t.get_height() + 5
            pygame.draw.line(surf_txt, (80, 160, 60), (8, y), (LARGURA - 80, y), 2)
            y += 6
            y = renderizar_texto_multilinha(
                surf_txt, conteudo, 14, y, LARGURA - 100, 17, COR_TEXTO, espacamento=6
            )
            y += 18

        altura_visivel = ALTURA - OFFSET_Y - 76
        max_scroll = max(0, y - altura_visivel)
        self._scroll_y = min(self._scroll_y, max_scroll)

        area = pygame.Rect(0, self._scroll_y, LARGURA - 60, altura_visivel)
        self.tela.blit(surf_txt, (14, OFFSET_Y + 8), area)

        # Barra de scroll
        if max_scroll > 0:
            barra_h = max(30, int(altura_visivel * altura_visivel / max(1, y)))
            barra_y = OFFSET_Y + 8 + int(self._scroll_y / max_scroll * (altura_visivel - barra_h))
            pygame.draw.rect(self.tela, (30, 60, 30), (LARGURA - 16, OFFSET_Y + 8, 10, altura_visivel), border_radius=5)
            pygame.draw.rect(self.tela, (80, 180, 80), (LARGURA - 16, barra_y, 10, barra_h), border_radius=5)

    # ─────────────────────────────────────────────────────────────────────
    # TELA: SOBRE
    # ─────────────────────────────────────────────────────────────────────

    def _desenhar_sobre(self):
        self.tela.fill((14, 36, 14))
        desenhar_header(self.tela, "SOBRE O PROJETO")
        self._desenhar_controles_globais()
        self._botao_voltar.desenhar(self.tela)

        area_conteudo = pygame.Rect(10, OFFSET_Y + 4, LARGURA - 20, ALTURA - OFFSET_Y - 68)
        pygame.draw.rect(self.tela, (20, 50, 20), area_conteudo, border_radius=6)
        pygame.draw.rect(self.tela, (60, 130, 55), area_conteudo, 1, border_radius=6)

        surf_txt = pygame.Surface((LARGURA - 60, 2400))
        surf_txt.fill((20, 50, 20))

        COR_TEXTO  = (220, 240, 210)
        COR_AVISO  = (255, 230, 160)

        y = 12
        linhas = [
            ("AGROFLORESTA VIRTUAL - Faça o Seu Jogo", 22, True, DOURADO),
            ("Versão 1.0.0  |  Ano: 2026", 16, False, (180, 200, 180)),
            ("", 10, False, BRANCO),
            ("FINALIDADE DO PROJETO", 20, True, (120, 230, 110)),
            ("Este projeto é um protótipo funcional de jogo digital educacional sobre", 17, False, COR_TEXTO),
            ("agrofloresta, sustentabilidade e pensamento computacional.", 17, False, COR_TEXTO),
            ("Foi desenvolvido para apresentação em mentoria presencial do CIEBP.", 17, False, COR_TEXTO),
            ("", 10, False, BRANCO),
            ("OBSERVAÇÃO IMPORTANTE", 20, True, (240, 180, 60)),
            ("Este software é uma ADAPTAÇÃO DIGITAL AUTORAL de caráter educacional,", 17, False, COR_AVISO),
            ("inspirada em materiais pedagógicos preexistentes do CIEBP, sem pretensão", 17, False, COR_AVISO),
            ("de substituir oficialmente o material original.", 17, False, COR_AVISO),
            ("", 10, False, BRANCO),
            ("TEMAS ABORDADOS", 20, True, (120, 230, 110)),
            ("- Agrofloresta e sistemas agroflorestais", 17, False, COR_TEXTO),
            ("- Sustentabilidade e preservação da biodiversidade", 17, False, COR_TEXTO),
            ("- Produção agrícola sustentável", 17, False, COR_TEXTO),
            ("- Pensamento Computacional (decomposição, algoritmos, padrões)", 17, False, COR_TEXTO),
            ("- Lógica de programação aplicada a jogos pedagógicos", 17, False, COR_TEXTO),
            ("", 10, False, BRANCO),
            ("CONTEXTO PEDAGÓGICO", 20, True, (120, 230, 110)),
            ("Adequado para uso com estudantes dos anos finais do Ensino Fundamental", 17, False, COR_TEXTO),
            ("e do Ensino Médio, bem como para apresentações em formações de professores.", 17, False, COR_TEXTO),
            ("", 10, False, BRANCO),
            ("TECNOLOGIA", 20, True, (120, 230, 110)),
            ("Desenvolvido em Python 3 com Pygame.", 17, False, COR_TEXTO),
            ("Todos os gráficos foram criados por código (sem imagens externas).", 17, False, COR_TEXTO),
        ]

        for linha, tam, neg, cor in linhas:
            if not linha:
                y += tam
                continue
            fnt_l = fonte(tam, neg)
            t = fnt_l.render(linha, True, cor)
            surf_txt.blit(t, (10, y))
            y += t.get_height() + 5

        altura_visivel = ALTURA - OFFSET_Y - 76
        max_scroll = max(0, y - altura_visivel)
        self._scroll_y = min(self._scroll_y, max_scroll)
        area = pygame.Rect(0, self._scroll_y, LARGURA - 60, altura_visivel)
        self.tela.blit(surf_txt, (14, OFFSET_Y + 8), area)

        if max_scroll > 0:
            barra_h = max(30, int(altura_visivel * altura_visivel / max(1, y)))
            barra_y = OFFSET_Y + 8 + int(self._scroll_y / max_scroll * (altura_visivel - barra_h))
            pygame.draw.rect(self.tela, (50, 50, 50), (LARGURA - 14, OFFSET_Y + 8, 10, altura_visivel), border_radius=5)
            pygame.draw.rect(self.tela, (80, 180, 80), (LARGURA - 14, barra_y, 10, barra_h), border_radius=5)

    # ─────────────────────────────────────────────────────────────────────
    # TELA: CREDITOS
    # ─────────────────────────────────────────────────────────────────────

    def _desenhar_creditos(self):
        self.tela.fill((14, 36, 14))
        desenhar_header(self.tela, "CRÉDITOS")
        self._desenhar_controles_globais()
        self._botao_voltar.desenhar(self.tela)

        area_conteudo = pygame.Rect(10, OFFSET_Y + 4, LARGURA - 20, ALTURA - OFFSET_Y - 68)
        pygame.draw.rect(self.tela, (20, 50, 20), area_conteudo, border_radius=6)
        pygame.draw.rect(self.tela, (60, 130, 55), area_conteudo, 1, border_radius=6)

        surf_txt = pygame.Surface((LARGURA - 60, 2400))
        surf_txt.fill((20, 50, 20))

        COR_TEXTO  = (220, 240, 210)
        COR_AVISO  = (255, 230, 160)

        y = 12
        blocos = [
            ("DESENVOLVIMENTO E ADAPTAÇÃO DIGITAL", 20, True, DOURADO),
            ("Júlio César Valera", 26, True, BRANCO),
            ("", 8, False, BRANCO),
            ("Projeto educacional com finalidade pedagógica e demonstrativa,", 17, False, COR_TEXTO),
            ("adaptado a partir de materiais formativos do CIEBP relacionados", 17, False, COR_TEXTO),
            ("ao tema Agro Floresta e à criação de jogos pedagógicos.", 17, False, COR_TEXTO),
            ("", 14, False, BRANCO),
            ("CRÉDITOS DE ADAPTAÇÃO E REFERÊNCIAS PEDAGÓGICAS", 20, True, DOURADO),
            ("", 6, False, BRANCO),
            ("Secretaria da Educação do Estado de São Paulo", 18, True, (160, 230, 160)),
            ("CIEBP - Centro de Inovação da Educação Básica Paulista", 18, True, (160, 230, 160)),
            ("", 8, False, BRANCO),
            ("Jonatas Varela dos Santos Fernandes", 17, False, COR_TEXTO),
            ("Lygia Donato de Mello", 17, False, COR_TEXTO),
            ("Rodrigo Ferreira", 17, False, COR_TEXTO),
            ("", 14, False, BRANCO),
            ("TECNOLOGIA", 20, True, DOURADO),
            ("Python 3  +  Pygame  |  Gráficos criados por código", 17, False, COR_TEXTO),
            ("", 14, False, BRANCO),
            ("OBSERVAÇÃO LEGAL", 20, True, (240, 190, 70)),
            ("Este software é uma adaptação digital autoral de caráter educacional,", 16, False, COR_AVISO),
            ("inspirada em materiais pedagógicos preexistentes, sem pretensão de", 16, False, COR_AVISO),
            ("substituir oficialmente o material original.", 16, False, COR_AVISO),
            ("Uso permitido exclusivamente para fins educacionais não comerciais.", 16, False, COR_AVISO),
            ("", 14, False, BRANCO),
            ("Agrofloresta Virtual  -  2026", 18, True, (120, 210, 110)),
        ]

        cx = (LARGURA - 60) // 2
        for linha, tam, neg, cor in blocos:
            if not linha:
                y += tam
                continue
            fnt_l = fonte(tam, neg)
            t = fnt_l.render(linha, True, cor)
            surf_txt.blit(t, (cx - t.get_width() // 2, y))
            y += t.get_height() + 5

        altura_visivel = ALTURA - OFFSET_Y - 76
        max_scroll = max(0, y - altura_visivel)
        self._scroll_y = min(self._scroll_y, max_scroll)
        area = pygame.Rect(0, self._scroll_y, LARGURA - 60, altura_visivel)
        self.tela.blit(surf_txt, (14, OFFSET_Y + 8), area)

        if max_scroll > 0:
            barra_h = max(30, int(altura_visivel * altura_visivel / max(1, y)))
            barra_y = OFFSET_Y + 8 + int(self._scroll_y / max_scroll * (altura_visivel - barra_h))
            pygame.draw.rect(self.tela, (50, 50, 50), (LARGURA - 14, OFFSET_Y + 8, 10, altura_visivel), border_radius=5)
            pygame.draw.rect(self.tela, (80, 180, 80), (LARGURA - 14, barra_y, 10, barra_h), border_radius=5)

    # ─────────────────────────────────────────────────────────────────────
    # TELA: VITORIA
    # ─────────────────────────────────────────────────────────────────────

    def _evento_fim(self, event):
        if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
            self.estado = MENU

    def _desenhar_vitoria(self):
        self.tela.fill((10, 40, 10))
        info = self._info_fim
        self._desenhar_controles_globais()

        # Brilhos animados
        t_ms = pygame.time.get_ticks()
        for i in range(30):
            import random as _r
            _r.seed(i + t_ms // 200)
            px = _r.randint(0, LARGURA)
            py = _r.randint(0, ALTURA // 2)
            r = _r.randint(2, 6)
            cor_p = (_r.randint(180, 255), _r.randint(180, 255), _r.randint(50, 100))
            pygame.draw.circle(self.tela, cor_p, (px, py), r)

        fnt_t = fonte(48, True)
        fnt_h = fonte(22, True)
        fnt_m = fonte(16)
        fnt_s = fonte(14)

        t_vit = fnt_t.render("VITÓRIA!", True, DOURADO)
        self.tela.blit(t_vit, (LARGURA // 2 - t_vit.get_width() // 2, 30))

        t_obj = fnt_h.render(f"Objetivo concluído: {info.get('objetivo', '')}", True, (180, 240, 180))
        self.tela.blit(t_obj, (LARGURA // 2 - t_obj.get_width() // 2, 95))

        t_msg = fnt_m.render(info.get("mensagem", "Parabéns!"), True, CINZA_CLARO)
        self.tela.blit(t_msg, (LARGURA // 2 - t_msg.get_width() // 2, 130))

        # Resumo
        y = 175
        pygame.draw.line(self.tela, (60, 150, 60), (LARGURA // 4, y), (3 * LARGURA // 4, y), 1)
        y += 8

        resumo = [
            f"Turnos utilizados: {info.get('turno', 0)}",
            f"Sustentabilidade final: {info.get('sustentabilidade', 0)} pts",
            f"Bônus de objetivo: +{info.get('bonus', 0)} pts",
        ]
        for linha in resumo:
            t = fnt_m.render(linha, True, CINZA_CLARO)
            self.tela.blit(t, (LARGURA // 2 - t.get_width() // 2, y)); y += t.get_height() + 6

        y += 8
        # Status dos requisitos
        for st in info.get("status_objetivo", []):
            cor_st = (100, 230, 100) if "[OK]" in st else (230, 150, 80)
            t = fnt_s.render(st, True, cor_st)
            self.tela.blit(t, (LARGURA // 2 - t.get_width() // 2, y)); y += t.get_height() + 4

        # Mensagem pedagogica
        msg_ped = MENSAGENS_PEDAGOGICAS[self._msg_ped_idx]
        y += 20
        t_ped = fnt_s.render(f'"{msg_ped}"', True, (160, 220, 160))
        self.tela.blit(t_ped, (LARGURA // 2 - t_ped.get_width() // 2, y))

        # Instrucao para continuar
        t_cont = fnt_m.render("Pressione qualquer tecla para voltar ao menu.", True, (140, 180, 140))
        self.tela.blit(t_cont, (LARGURA // 2 - t_cont.get_width() // 2, ALTURA - 40))

    # ─────────────────────────────────────────────────────────────────────
    # TELA: DERROTA
    # ─────────────────────────────────────────────────────────────────────

    def _desenhar_derrota(self):
        self.tela.fill((35, 10, 10))
        info = self._info_fim
        self._desenhar_controles_globais()

        fnt_t = fonte(44, True)
        fnt_h = fonte(20, True)
        fnt_m = fonte(16)
        fnt_s = fonte(14)

        t_der = fnt_t.render("JOGO ENCERRADO", True, (230, 80, 50))
        self.tela.blit(t_der, (LARGURA // 2 - t_der.get_width() // 2, 35))

        motivos = {
            "sustentabilidade_zero": "A sustentabilidade chegou a zero...",
            "turnos_esgotados": "Os turnos acabaram sem cumprir o objetivo.",
            "": "A partida não foi concluída com sucesso.",
        }
        msg_motivo = motivos.get(info.get("motivo", ""), "A missão não foi cumprida.")
        t_mot = fnt_h.render(msg_motivo, True, (220, 180, 140))
        self.tela.blit(t_mot, (LARGURA // 2 - t_mot.get_width() // 2, 92))

        t_enc = fnt_m.render(info.get("mensagem", ""), True, CINZA_CLARO)
        self.tela.blit(t_enc, (LARGURA // 2 - t_enc.get_width() // 2, 128))

        y = 170
        pygame.draw.line(self.tela, (120, 50, 50), (LARGURA // 4, y), (3 * LARGURA // 4, y), 1)
        y += 10

        resumo = [
            f"Objetivo: {info.get('objetivo', '')}",
            f"Turnos jogados: {info.get('turno', 0)}",
            f"Sustentabilidade final: {info.get('sustentabilidade', 0)} pts",
        ]
        for linha in resumo:
            t = fnt_m.render(linha, True, CINZA_CLARO)
            self.tela.blit(t, (LARGURA // 2 - t.get_width() // 2, y)); y += t.get_height() + 6

        y += 6
        for st in info.get("status_objetivo", []):
            cor_st = (100, 200, 100) if "[OK]" in st else (200, 100, 80)
            t = fnt_s.render(st, True, cor_st)
            self.tela.blit(t, (LARGURA // 2 - t.get_width() // 2, y)); y += t.get_height() + 4

        # Dica para próxima tentativa
        y += 16
        t_dica = fnt_s.render(
            "Dica: aumente a biodiversidade e composte para ganhar mais sustentabilidade!",
            True, (180, 200, 180)
        )
        self.tela.blit(t_dica, (LARGURA // 2 - t_dica.get_width() // 2, y))

        # Instrucao
        t_cont = fnt_m.render(
            "Pressione qualquer tecla para voltar ao menu e tentar novamente.",
            True, (160, 140, 140)
        )
        self.tela.blit(t_cont, (LARGURA // 2 - t_cont.get_width() // 2, ALTURA - 40))
