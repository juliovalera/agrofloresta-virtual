# -*- coding: utf-8 -*-
"""
Componentes de Interface do Usuario (UI).
Botoes, paineis, caixas de texto, popups e utilitarios de renderizacao.
"""

import pygame
from .config import (
    BRANCO, PRETO, CINZA_CLARO, CINZA_ESCURO, CINZA_MEDIO,
    BTN_NORMAL, BTN_HOVER, BTN_ATIVO, BTN_INATIVO, BTN_PERIGO, BTN_TEXTO,
    COR_PAINEL, COR_PAINEL_CLARO, COR_BORDA, DOURADO, VERDE_MEDIO,
    VERMELHO, AMARELO, LARANJA, AZUL_AGUA,
)
from .audio import tocar_click_ui
from .modding import REGRAS_PERSONALIZADAS


# ─────────────────────────────────────────────────────────────────────────────
# UTILITARIOS DE FONTE
# ─────────────────────────────────────────────────────────────────────────────

_cache_fontes: dict = {}


def fonte(tamanho: int, negrito: bool = False) -> pygame.font.Font:
    """Retorna (com cache) uma fonte do sistema no tamanho solicitado."""
    key = (tamanho, negrito)
    if key in _cache_fontes:
        return _cache_fontes[key]
    for nome in ("arial", "segoeui", "calibri", ""):
        try:
            f = pygame.font.SysFont(nome, tamanho, bold=negrito)
            _cache_fontes[key] = f
            return f
        except Exception:
            pass
    f = pygame.font.Font(None, tamanho)
    _cache_fontes[key] = f
    return f


def renderizar_texto_multilinha(
    surf: pygame.Surface,
    texto: str,
    x: int, y: int,
    largura_max: int,
    tam_fonte: int = 15,
    cor: tuple = BRANCO,
    neg: bool = False,
    espacamento: int = 4,
) -> int:
    """
    Renderiza texto com quebra automatica de linha.
    Retorna o y final apos todo o texto.
    """
    fnt = fonte(tam_fonte, neg)
    palavras = texto.split(" ")
    linha_atual = ""
    ly = y

    for palavra in palavras:
        # Aceitar \n no texto
        if "\n" in palavra:
            partes = palavra.split("\n")
            for pi, parte in enumerate(partes):
                teste = (linha_atual + " " + parte).strip()
                if fnt.size(teste)[0] > largura_max:
                    if linha_atual:
                        t = fnt.render(linha_atual, True, cor)
                        surf.blit(t, (x, ly))
                        ly += t.get_height() + espacamento
                    linha_atual = parte
                else:
                    linha_atual = teste
                if pi < len(partes) - 1:
                    t = fnt.render(linha_atual, True, cor)
                    surf.blit(t, (x, ly))
                    ly += t.get_height() + espacamento
                    linha_atual = ""
        else:
            teste = (linha_atual + " " + palavra).strip()
            if fnt.size(teste)[0] > largura_max:
                if linha_atual:
                    t = fnt.render(linha_atual, True, cor)
                    surf.blit(t, (x, ly))
                    ly += t.get_height() + espacamento
                linha_atual = palavra
            else:
                linha_atual = teste

    if linha_atual:
        t = fnt.render(linha_atual, True, cor)
        surf.blit(t, (x, ly))
        ly += t.get_height() + espacamento

    return ly


# ─────────────────────────────────────────────────────────────────────────────
# BOTAO
# ─────────────────────────────────────────────────────────────────────────────

class Botao:
    """
    Botao clicavel com estados: normal, hover, ativo (pressionado), inativo.
    """

    def __init__(
        self,
        x: int, y: int,
        largura: int, altura: int,
        texto: str,
        cor_normal: tuple = BTN_NORMAL,
        cor_hover: tuple = BTN_HOVER,
        cor_texto: tuple = BTN_TEXTO,
        tamanho_fonte: int = 16,
        arredondamento: int = 8,
        habilitado: bool = True,
        tooltip: str = "",
    ):
        self.rect = pygame.Rect(x, y, largura, altura)
        self.texto = texto
        self.cor_normal = cor_normal
        self.cor_hover = cor_hover
        self.cor_texto = cor_texto
        self.tamanho_fonte = tamanho_fonte
        self.arredondamento = arredondamento
        self.habilitado = habilitado
        self.tooltip = tooltip
        self._hover = False
        self._pressionado = False

    def processar_evento(self, event: pygame.event.Event) -> bool:
        """
        Processa evento do mouse.
        Retorna True se o botao foi clicado neste frame.
        """
        if not self.habilitado:
            return False

        if event.type == pygame.MOUSEMOTION:
            self._hover = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self._pressionado = True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self._pressionado and self.rect.collidepoint(event.pos):
                self._pressionado = False
                tocar_click_ui()
                return True
            self._pressionado = False

        return False

    def atualizar_hover(self, pos_mouse: tuple):
        """Atualiza estado de hover (chamado no loop principal)."""
        self._hover = self.rect.collidepoint(pos_mouse) and self.habilitado

    def desenhar(self, surf: pygame.Surface):
        """Desenha o botao na superfice fornecida."""
        if not self.habilitado:
            cor = BTN_INATIVO
        elif self._pressionado:
            cor = BTN_ATIVO
        elif self._hover:
            cor = self.cor_hover
        else:
            cor = self.cor_normal

        # Sombra
        sombra_rect = self.rect.move(2, 3)
        pygame.draw.rect(surf, (10, 10, 10, 120), sombra_rect, border_radius=self.arredondamento)

        pygame.draw.rect(surf, cor, self.rect, border_radius=self.arredondamento)
        # Borda
        borda_cor = DOURADO if self._hover and self.habilitado else (80, 80, 80)
        pygame.draw.rect(surf, borda_cor, self.rect, 2, border_radius=self.arredondamento)

        # Texto
        fnt = fonte(self.tamanho_fonte, True)
        txt = fnt.render(self.texto, True, self.cor_texto if self.habilitado else CINZA_MEDIO)
        tx = self.rect.centerx - txt.get_width() // 2
        ty = self.rect.centery - txt.get_height() // 2
        surf.blit(txt, (tx, ty))

        # Tooltip
        if self._hover and self.tooltip:
            tip_fnt = fonte(12)
            tip = tip_fnt.render(self.tooltip, True, PRETO)
            tip_bg = pygame.Surface((tip.get_width() + 8, tip.get_height() + 4))
            tip_bg.fill((255, 255, 220))
            pygame.draw.rect(tip_bg, (100, 100, 0), tip_bg.get_rect(), 1)
            tx2 = min(self.rect.right, surf.get_width() - tip_bg.get_width() - 4)
            ty2 = self.rect.top - tip_bg.get_height() - 4
            surf.blit(tip_bg, (tx2, ty2))
            surf.blit(tip, (tx2 + 4, ty2 + 2))


# ─────────────────────────────────────────────────────────────────────────────
# PAINEL LATERAL
# ─────────────────────────────────────────────────────────────────────────────

class PainelLateral:
    """
    Painel informativo lateral direito durante o jogo.
    Exibe: turno, dado, objetivo, inventario, sustentabilidade, acoes.
    """

    def __init__(self, x: int, y: int, largura: int, altura: int):
        self.rect = pygame.Rect(x, y, largura, altura)
        self.x = x
        self.y = y
        self.larg = largura
        self.alt = altura

    def desenhar(
        self,
        surf: pygame.Surface,
        jogador,
        baralho,
        modo_demo: bool = False,
        max_y: int = None,
    ):
        """Desenha o painel completo com todas as informacoes.
        max_y: se fornecido, a barra de sustentabilidade e ancorada acima deste y,
               garantindo visibilidade independente do tamanho do bloco objetivo.
        """
        # Fundo do painel
        pygame.draw.rect(surf, COR_PAINEL, self.rect, border_radius=8)
        pygame.draw.rect(surf, COR_BORDA, self.rect, 2, border_radius=8)

        x0, larg = self.x + 8, self.larg - 16
        y = self.y + 6

        y = self._bloco_turno(surf, x0, y, larg, jogador, modo_demo)
        y += 2
        y = self._bloco_objetivo(surf, x0, y, larg, jogador, baralho)
        y += 2
        y = self._bloco_inventario(surf, x0, y, larg, jogador)
        y += 2

        # Sustentabilidade: ancora pelo final para garantir que a barra
        # sempre apareca completa, independente do numero de status items.
        # Altura do bloco: header ~19px + gap 3px + barra 16px + y+=22 = ~44px total
        if max_y is not None:
            y_sust = max_y - 46   # reserva 46px acima do limite
            if y_sust < y:        # se o conteudo acima ja ocupou muito, empurra para baixo
                y_sust = y
        else:
            y_sust = y
        self._bloco_sustentabilidade(surf, x0, y_sust, larg, jogador)
        y_sust_fim = y_sust + 46
        y = y_sust_fim + 2
        y = self._bloco_casa_atual(surf, x0, y, larg, jogador, baralho)

    # ── Bloco: turno e dado ────────────────────────────────────────────

    def _bloco_turno(self, surf, x, y, larg, jogador, modo_demo):
        from .config import TURNOS_MAXIMOS, TURNOS_DEMO
        maxturno = TURNOS_DEMO if modo_demo else TURNOS_MAXIMOS

        fnt_t = fonte(16, True)
        fnt_v = fonte(14)

        # Turno
        txt = fnt_t.render(f"TURNO  {jogador.turno} / {maxturno}", True, DOURADO)
        surf.blit(txt, (x, y));  y += txt.get_height() + 1

        # Barra de progresso de turnos
        from .asset_generator import barra_progresso
        barra_progresso(
            surf, x, y, larg, 8,
            jogador.turno, maxturno,
            cor_barra=(200, 160, 30),
        )
        y += 11

        # Dado rolado e PA Restante — labels claros com cor indicativa
        pa_total = REGRAS_PERSONALIZADAS.calcular_pa(jogador.ultimo_dado)
        dado_txt = f"Dado: {jogador.ultimo_dado}  ÷ 2 = {pa_total} PA iniciais"
        t_dado = fnt_v.render(dado_txt, True, CINZA_CLARO)
        surf.blit(t_dado, (x, y))
        y += t_dado.get_height() + 1

        pa = jogador.pontos_acao
        if pa >= pa_total:
            cor_pa = (60, 220, 60)
        elif pa > 0:
            cor_pa = (230, 190, 30)
        else:
            cor_pa = (230, 60, 40)
        t_pa = fonte(14, True).render(f"PA Restante: {pa} / {pa_total}", True, cor_pa)
        surf.blit(t_pa, (x, y))
        y += t_pa.get_height() + 1

        # Posicao
        pos_txt = f"Posição: {jogador.posicao}/42"
        t2 = fnt_v.render(pos_txt, True, CINZA_CLARO)
        surf.blit(t2, (x, y)); y += t2.get_height() + 1

        if modo_demo:
            dm = fonte(13).render("[ MODO DEMO ]", True, (255, 200, 50))
            surf.blit(dm, (x, y)); y += dm.get_height() + 1

        return y

    # ── Bloco: carta de objetivo ──────────────────────────────────────

    def _bloco_objetivo(self, surf, x, y, larg, jogador, baralho):
        fnt_h = fonte(15, True)
        fnt_s = fonte(13)

        hdr = fnt_h.render("OBJETIVO ATUAL:", True, DOURADO)
        surf.blit(hdr, (x, y)); y += hdr.get_height() + 2

        # Caixa colorida com o objetivo
        cor_obj = baralho.objetivo_cor()
        pygame.draw.rect(surf, tuple(c // 2 for c in cor_obj), (x, y, larg, 64), border_radius=5)
        pygame.draw.rect(surf, cor_obj, (x, y, larg, 64), 2, border_radius=5)

        titulo = fnt_h.render(baralho.objetivo_titulo(), True, BRANCO)
        surf.blit(titulo, (x + 4, y + 3))
        y2 = renderizar_texto_multilinha(
            surf, baralho.objetivo_descricao(),
            x + 4, y + 3 + titulo.get_height() + 2,
            larg - 8, 13, (220, 220, 220),
        )
        y = max(y + 66, y2 + 2)

        # Status dos requisitos — maximo 3 itens para garantir que a barra
        # de sustentabilidade sempre caiba dentro do clip (y < 455).
        _, status_list = jogador.verificar_objetivo(baralho.objetivo_atual or {})
        fnt_st = fonte(12)
        for st in status_list[:3]:
            cor_st = (120, 230, 120) if "[OK]" in st else (230, 150, 100)
            t = fnt_st.render(st, True, cor_st)
            surf.blit(t, (x + 4, y)); y += t.get_height() + 1

        return y

    # ── Bloco: inventario ─────────────────────────────────────────────

    def _bloco_inventario(self, surf, x, y, larg, jogador):
        from .asset_generator import icone_recurso
        fnt_h = fonte(15, True)
        fnt_s = fonte(14)

        hdr = fnt_h.render("INVENTÁRIO & ESTATÍSTICAS:", True, DOURADO)
        surf.blit(hdr, (x, y)); y += hdr.get_height() + 3

        # Linha inventario
        inv_items = [
            ("agua",             jogador.inventario["agua"],             (45, 148, 215)),
            ("sementes",         jogador.inventario["sementes"],         (130, 175, 60)),
            ("mudas",            jogador.inventario["mudas"],            (80, 170, 55)),
            ("materia_organica", jogador.inventario["materia_organica"], (135, 88, 38)),
            ("moedas",           jogador.inventario["moedas"],           (255, 210, 0)),
        ]
        stat_items = [
            ("arvores",          jogador.stats["arvores"],          (34, 108, 34)),
            ("cultivos",         jogador.stats["cultivos"],         (185, 155, 35)),
            ("biodiversidade",   jogador.stats["biodiversidade"],   (220, 160, 40)),
        ]

        nomes_amig = {
            "agua": "Água", "sementes": "Sementes", "mudas": "Mudas",
            "materia_organica": "Mat.Org.", "moedas": "Moedas",
            "arvores": "Árvores", "cultivos": "Cultivos", "biodiversidade": "Biodiv.",
        }

        ROW_H = 20
        col_w = larg // 2 - 2
        for i, (chave, val, cor) in enumerate(inv_items + stat_items):
            cx = x + (i % 2) * (col_w + 4)
            cy = y + (i // 2) * ROW_H
            ico = icone_recurso(chave, 18)
            surf.blit(ico, (cx, cy + 1))
            nome = nomes_amig.get(chave, chave)
            t = fnt_s.render(f"{nome}: {val}", True, CINZA_CLARO)
            surf.blit(t, (cx + 21, cy + 1))

        total_rows = ((len(inv_items) + len(stat_items)) + 1) // 2
        y += total_rows * ROW_H + 2

        return y

    # ── Bloco: sustentabilidade ───────────────────────────────────────

    def _bloco_sustentabilidade(self, surf, x, y, larg, jogador):
        from .asset_generator import barra_progresso
        from .config import SUSTENTABILIDADE_VITORIA
        fnt_h = fonte(15, True)

        sust = jogador.sustentabilidade
        meta = SUSTENTABILIDADE_VITORIA

        hdr = fnt_h.render(f"SUSTENTABILIDADE: {sust}/{meta}", True, DOURADO)
        surf.blit(hdr, (x, y)); y += hdr.get_height() + 3

        # Cor da barra: verde (bom) -> amarelo -> vermelho
        if sust >= meta * 0.6:
            cor_b = (50, 200, 80)
        elif sust >= meta * 0.3:
            cor_b = (220, 200, 20)
        else:
            cor_b = (220, 60, 40)

        barra_progresso(
            surf, x, y, larg, 16,
            sust, meta,
            cor_barra=cor_b,
            texto=f"{sust} pts",
            fonte_tamanho=13,
        )
        y += 22

        return y

    # ── Bloco: info da casa atual ─────────────────────────────────────

    def _bloco_casa_atual(self, surf, x, y, larg, jogador, baralho):
        from .data import DESCRICOES_CASAS
        from .config import TIPOS_CAMINHO, CORES_CASAS
        fnt_h = fonte(15, True)
        fnt_s = fonte(13)

        pos = jogador.posicao
        tipo = TIPOS_CAMINHO[pos] if pos < len(TIPOS_CAMINHO) else "inicio"
        cor_casa = CORES_CASAS.get(tipo, (80, 80, 80))

        hdr = fnt_h.render("CASA ATUAL:", True, DOURADO)
        surf.blit(hdr, (x, y)); y += hdr.get_height() + 2

        # Miniatura colorida da casa
        pygame.draw.rect(surf, cor_casa, (x, y, 20, 16), border_radius=3)
        pygame.draw.rect(surf, BRANCO, (x, y, 20, 16), 1, border_radius=3)

        nome_tipo = tipo.replace("_", " ").upper()
        t = fnt_h.render(nome_tipo, True, cor_casa)
        surf.blit(t, (x + 24, y))
        y += max(18, t.get_height()) + 2

        desc = DESCRICOES_CASAS.get(tipo, "")
        y = renderizar_texto_multilinha(surf, desc, x, y, larg, 13, (180, 220, 180))

        return y


# ─────────────────────────────────────────────────────────────────────────────
# CONSOLE DE MENSAGENS (barra inferior)
# ─────────────────────────────────────────────────────────────────────────────

class ConsoleMsg:
    """
    Exibe as ultimas N mensagens do jogo em uma barra na parte inferior da tela.
    """

    MAX_MSGS = 3

    def __init__(self, x: int, y: int, largura: int, altura: int):
        self.rect = pygame.Rect(x, y, largura, altura)
        self._mensagens: list[tuple[str, tuple]] = []   # (texto, cor)

    def adicionar(self, texto: str, cor: tuple = CINZA_CLARO):
        """Adiciona uma mensagem (mantem apenas as ultimas MAX_MSGS)."""
        self._mensagens.append((texto, cor))
        if len(self._mensagens) > self.MAX_MSGS:
            self._mensagens.pop(0)

    def limpar(self):
        self._mensagens.clear()

    def desenhar(self, surf: pygame.Surface):
        from .config import COR_CONSOLE
        pygame.draw.rect(surf, COR_CONSOLE, self.rect)
        pygame.draw.rect(surf, (40, 80, 40), self.rect, 2)

        fnt_hdr = fonte(15, True)
        fnt_msg = fonte(15)

        hdr = fnt_hdr.render(">> CONSOLE:", True, (80, 200, 80))
        surf.blit(hdr, (self.rect.x + 6, self.rect.y + 6))

        y = self.rect.y + 6
        x = self.rect.x + 105
        larg = self.rect.width - 115

        for texto, cor in self._mensagens[-self.MAX_MSGS:]:
            t = fnt_msg.render(texto[:130], True, cor)
            surf.blit(t, (x, y))
            y += t.get_height() + 4
            if y > self.rect.bottom - 4:
                break


# ─────────────────────────────────────────────────────────────────────────────
# POPUP DE CARTA (EVENTO OU DESAFIO)
# ─────────────────────────────────────────────────────────────────────────────

class PopupUI:
    """
    Caixa de dialogo flutuante para exibir cartas de evento e desafios.
    """

    def __init__(self, largura_tela: int, altura_tela: int):
        self.larg_tela = largura_tela
        self.alt_tela = altura_tela
        self.botoes_opcoes: list[Botao] = []
        self.botao_ok: Botao = None
        self._ultimo_tipo = ""

    def _criar_botoes_evento(self, rect_popup: pygame.Rect):
        """Cria botao OK para popup de evento."""
        bx = rect_popup.centerx - 90
        by = rect_popup.bottom - 52
        self.botao_ok = Botao(bx, by, 180, 42, "OK  (Continuar)", BTN_NORMAL, BTN_HOVER, tamanho_fonte=17)
        self.botoes_opcoes = []

    def _criar_botoes_desafio(self, rect_popup: pygame.Rect, opcoes: list):
        """Cria botoes A/B/C para cada opcao do desafio."""
        self.botoes_opcoes = []
        largura_btn = (rect_popup.width - 40) // 3 - 5
        by = rect_popup.bottom - 100
        letras = ["A", "B", "C"]
        for i, opcao in enumerate(opcoes[:3]):
            bx = rect_popup.x + 10 + i * (largura_btn + 7)
            texto_btn = f"{letras[i]}) {opcao[:26]}"
            self.botoes_opcoes.append(
                Botao(bx, by, largura_btn, 42, texto_btn,
                      BTN_NORMAL, BTN_HOVER, tamanho_fonte=15)
            )
        bx2 = rect_popup.centerx - 90
        by2 = rect_popup.bottom - 52
        self.botao_ok = Botao(bx2, by2, 180, 42, "Confirmar", BTN_ATIVO, DOURADO, tamanho_fonte=17)
        self.botao_ok.habilitado = False

    def preparar(self, popup_carta):
        """Prepara os botoes com base no tipo de carta ativa."""
        larg_popup = min(760, self.larg_tela - 60)
        alt_popup = 420
        rx = (self.larg_tela - larg_popup) // 2
        ry = (self.alt_tela - alt_popup) // 2
        rect = pygame.Rect(rx, ry, larg_popup, alt_popup)

        if popup_carta.tipo == "evento":
            self._criar_botoes_evento(rect)
        elif popup_carta.tipo == "desafio":
            opcoes = popup_carta.carta.get("opcoes", [])
            self._criar_botoes_desafio(rect, opcoes)
        self._ultimo_tipo = popup_carta.tipo

    def processar_evento(self, event: pygame.event.Event, popup_carta) -> str:
        """
        Processa cliques nos botoes do popup.
        Retorna: "ok" (fechar popup), "opcao_N" (opcao escolhida), "" (nenhum).
        """
        if popup_carta.resultado == "" and popup_carta.tipo == "desafio":
            for i, btn in enumerate(self.botoes_opcoes):
                if btn.processar_evento(event):
                    # Habilita botao confirmar
                    if self.botao_ok:
                        self.botao_ok.habilitado = True
                    return f"opcao_{i}"
        if self.botao_ok and self.botao_ok.processar_evento(event):
            return "ok"
        return ""

    def desenhar(self, surf: pygame.Surface, popup_carta):
        """Desenha o popup sobre a tela de jogo."""
        # Overlay escurecido
        overlay = pygame.Surface((self.larg_tela, self.alt_tela), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        surf.blit(overlay, (0, 0))

        larg_popup = min(760, self.larg_tela - 60)
        alt_popup = 420
        rx = (self.larg_tela - larg_popup) // 2
        ry = (self.alt_tela - alt_popup) // 2
        rect = pygame.Rect(rx, ry, larg_popup, alt_popup)

        # Fundo do popup
        tipo = popup_carta.tipo
        carta = popup_carta.carta
        cor_fundo = (30, 70, 30) if tipo == "evento" else (30, 40, 80)
        if tipo == "evento":
            cor_borda = (80, 200, 80) if carta.get("tipo") == "positivo" else (200, 80, 80)
        else:
            cor_borda = (100, 150, 250)

        pygame.draw.rect(surf, cor_fundo, rect, border_radius=12)
        pygame.draw.rect(surf, cor_borda, rect, 3, border_radius=12)

        fnt_cat   = fonte(15, True)
        fnt_titulo = fonte(24, True)
        fnt_desc  = fonte(17)
        fnt_ef    = fonte(16)
        fnt_ped   = fonte(15)

        # Tipo de carta
        cat = "EVENTO AMBIENTAL" if tipo == "evento" else "DESAFIO DE PENSAMENTO COMPUTACIONAL"
        cat_t = fnt_cat.render(cat, True, cor_borda)
        surf.blit(cat_t, (rx + 16, ry + 12))

        # Titulo
        titulo_str = carta.get("titulo", "")
        titulo_t = fnt_titulo.render(titulo_str, True, BRANCO)
        surf.blit(titulo_t, (rx + 16, ry + 12 + cat_t.get_height() + 6))

        # Linha separadora
        y_linha = ry + 12 + cat_t.get_height() + 6 + titulo_t.get_height() + 6
        pygame.draw.line(surf, cor_borda, (rx + 16, y_linha), (rx + larg_popup - 16, y_linha), 1)

        # Descricao / pergunta
        desc = carta.get("descricao", carta.get("pergunta", ""))
        y_cur = renderizar_texto_multilinha(
            surf, desc, rx + 16, y_linha + 10, larg_popup - 32, 17, (230, 230, 230)
        )

        # Para eventos: efeitos numericos (exclui booleanos como praga:True)
        if tipo == "evento":
            efeito = carta.get("efeito", {})
            partes = []
            for k, v in efeito.items():
                if isinstance(v, bool):
                    # booleano especial (ex: praga:True) — exibe como texto descritivo
                    partes.append(k.replace("_", " ").capitalize())
                elif isinstance(v, (int, float)):
                    sinal = "+" if v >= 0 else ""
                    partes.append(f"{sinal}{v} {k.replace('_', ' ')}")
            if partes:
                ef_t = fnt_ef.render("Efeito: " + "  |  ".join(partes), True, (180, 255, 160))
                surf.blit(ef_t, (rx + 16, y_cur + 8))
                y_cur += ef_t.get_height() + 14

        # Para desafios: opcoes e resultado
        elif tipo == "desafio":
            if popup_carta.resultado == "":
                pos = pygame.mouse.get_pos()
                for btn in self.botoes_opcoes:
                    btn.atualizar_hover(pos)
                    btn.desenhar(surf)
                if popup_carta.opcao_escolhida >= 0:
                    btn_sel = self.botoes_opcoes[popup_carta.opcao_escolhida]
                    pygame.draw.rect(surf, DOURADO, btn_sel.rect, 3, border_radius=8)
                y_cur = self.botoes_opcoes[0].rect.bottom + 8 if self.botoes_opcoes else y_cur
            else:
                cor_res = (80, 230, 80) if popup_carta.resultado == "certo" else (230, 80, 80)
                res_str = "Correto! Parabéns!" if popup_carta.resultado == "certo" else "Incorreto..."
                res_t = fnt_titulo.render(res_str, True, cor_res)
                surf.blit(res_t, (rx + 16, y_cur + 8))
                expl = popup_carta.carta.get("explicacao", "")
                y_cur = renderizar_texto_multilinha(
                    surf, expl, rx + 16, y_cur + 8 + res_t.get_height() + 6,
                    larg_popup - 32, 16, (200, 230, 200)
                )

        # Mensagem pedagogica — logo apos o conteudo (sem espaco vazio)
        msg_ped = carta.get("mensagem_pedagogica", "")
        if msg_ped:
            y_cur += 10
            pygame.draw.line(surf, (80, 120, 80), (rx + 16, y_cur), (rx + larg_popup - 16, y_cur), 1)
            y_cur += 8
            renderizar_texto_multilinha(
                surf, f"Sabia que... {msg_ped}",
                rx + 16, y_cur, larg_popup - 32, 15, (160, 210, 160)
            )

        # Botao OK
        if self.botao_ok:
            pos = pygame.mouse.get_pos()
            self.botao_ok.atualizar_hover(pos)
            self.botao_ok.desenhar(surf)


# ─────────────────────────────────────────────────────────────────────────────
# TELA GENERICA (menu, sobre, creditos, vitoria, derrota)
# ─────────────────────────────────────────────────────────────────────────────

def desenhar_header(surf: pygame.Surface, titulo: str, subtitulo: str = ""):
    """Desenha o cabecalho padrao do jogo."""
    from .config import COR_HEADER, LARGURA, OFFSET_Y, VERSAO
    pygame.draw.rect(surf, COR_HEADER, (0, 0, LARGURA, OFFSET_Y))
    pygame.draw.line(surf, (80, 160, 60), (0, OFFSET_Y - 2), (LARGURA, OFFSET_Y - 2), 2)

    fnt_titulo = fonte(22, True)
    t = fnt_titulo.render(titulo, True, DOURADO)
    surf.blit(t, (10, (OFFSET_Y - t.get_height()) // 2))

    if subtitulo:
        fnt_sub = fonte(13)
        st = fnt_sub.render(subtitulo, True, (180, 220, 160))
        surf.blit(st, (10 + t.get_width() + 16, (OFFSET_Y - st.get_height()) // 2 + 4))

    # Versao no canto direito
    fnt_v = fonte(11)
    vt = fnt_v.render(f"v{VERSAO}", True, (100, 140, 100))
    surf.blit(vt, (LARGURA - vt.get_width() - 8, OFFSET_Y - vt.get_height() - 4))
