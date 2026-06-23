# -*- coding: utf-8 -*-
"""
Laboratorio Python com dois modos:
- Visual: blocos arrastaveis e encaixaveis
- Codigo: edicao direta em Python

O modo visual cobre:
- formula de calculo de PA
- lista de eventos ambientais

Sempre que possivel, o sistema sincroniza o modo visual com o modo codigo.
Se o codigo estiver fora do formato suportado pelo visual, o estudante ainda
pode continuar no modo texto normalmente.
"""

from __future__ import annotations

import ast
import copy

import pygame

from .config import (
    BRANCO,
    BTN_HOVER,
    BTN_NORMAL,
    BTN_PERIGO,
    CINZA_CLARO,
    CINZA_MEDIO,
    COR_BORDA,
    COR_PAINEL,
    COR_PAINEL_CLARO,
    DOURADO,
)
from .modding import (
    COLOR_PRESETS,
    EFFECT_KEYS_ORDER,
    EVENT_SNIPPETS,
    PA_SNIPPETS,
    gerar_codigo_eventos,
    novo_evento_template,
)
from .ui import Botao, fonte, renderizar_texto_multilinha


_CACHE_FONTE_CODIGO: dict[int, pygame.font.Font] = {}

LAB_CONTEUDO_Y = 182
LAB_CONTEUDO_H = 446
LAB_STATUS_Y = 636
LAB_WORKSPACE_X = 18
LAB_WORKSPACE_W = 552
LAB_SIDE_X = 584
LAB_SIDE_W = 598
LAB_CODE_X = 18
LAB_CODE_W = 810
LAB_SNIPPET_X = 844
LAB_SNIPPET_W = 338


def fonte_codigo(tamanho: int = 18) -> pygame.font.Font:
    if tamanho in _CACHE_FONTE_CODIGO:
        return _CACHE_FONTE_CODIGO[tamanho]
    for nome in ("consolas", "couriernew", "lucidaconsole", ""):
        try:
            fnt = pygame.font.SysFont(nome, tamanho)
            _CACHE_FONTE_CODIGO[tamanho] = fnt
            return fnt
        except Exception:
            pass
    fnt = fonte(tamanho)
    _CACHE_FONTE_CODIGO[tamanho] = fnt
    return fnt


def _const_int(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return node.value
    return None


def _eh_nome(node, nome: str) -> bool:
    return isinstance(node, ast.Name) and node.id == nome


def _modelo_visual_pa_padrao() -> list[dict]:
    return [
        {"tipo": "base", "minimo": 3, "divisor": 2},
        {"tipo": "return_simple"},
    ]


def _gerar_codigo_pa_visual(blocos: list[dict]) -> str:
    linhas = ["def calcular_pa(dado):"]
    base = blocos[0]
    linhas.append(
        f"    pontos = max({base['minimo']}, dado // {base['divisor']})"
    )
    for bloco in blocos[1:]:
        if bloco["tipo"] == "bonus":
            bonus = bloco["bonus"]
            if bonus >= 0:
                ajuste = f"pontos += {bonus}"
            else:
                ajuste = f"pontos -= {abs(bonus)}"
            linhas.append(
                f"    if dado {bloco['operador']} {bloco['limiar']}:"
            )
            linhas.append(f"        {ajuste}")
        elif bloco["tipo"] == "return_clamp":
            linhas.append(
                f"    return int(max({bloco['minimo']}, min({bloco['maximo']}, pontos)))"
            )
        elif bloco["tipo"] == "return_simple":
            linhas.append("    return int(pontos)")
    if blocos[-1]["tipo"] not in {"return_simple", "return_clamp"}:
        linhas.append("    return int(pontos)")
    return "\n".join(linhas) + "\n"


def _parse_pa_visual(codigo: str) -> tuple[bool, str, list[dict] | None]:
    try:
        tree = ast.parse(codigo, mode="exec")
    except SyntaxError as exc:
        return False, f"Sintaxe invalida: {exc.msg}", None

    func = None
    for stmt in tree.body:
        if isinstance(stmt, ast.FunctionDef) and stmt.name == "calcular_pa":
            func = stmt
            break
    if func is None:
        return False, "O modo visual precisa de uma funcao calcular_pa(dado).", None

    if len(func.body) < 2:
        return False, "O modo visual espera pelo menos o calculo base e o retorno.", None

    blocos: list[dict] = []

    stmt0 = func.body[0]
    if not (
        isinstance(stmt0, ast.Assign)
        and len(stmt0.targets) == 1
        and _eh_nome(stmt0.targets[0], "pontos")
        and isinstance(stmt0.value, ast.Call)
        and _eh_nome(stmt0.value.func, "max")
        and len(stmt0.value.args) == 2
        and _const_int(stmt0.value.args[0]) is not None
        and isinstance(stmt0.value.args[1], ast.BinOp)
        and _eh_nome(stmt0.value.args[1].left, "dado")
        and isinstance(stmt0.value.args[1].op, ast.FloorDiv)
        and _const_int(stmt0.value.args[1].right) is not None
    ):
        return False, (
            "O modo visual de PA suporta um inicio no formato "
            "'pontos = max(numero, dado // numero)'."
        ), None
    blocos.append(
        {
            "tipo": "base",
            "minimo": _const_int(stmt0.value.args[0]),
            "divisor": _const_int(stmt0.value.args[1].right),
        }
    )

    for stmt in func.body[1:-1]:
        if not (
            isinstance(stmt, ast.If)
            and not stmt.orelse
            and isinstance(stmt.test, ast.Compare)
            and _eh_nome(stmt.test.left, "dado")
            and len(stmt.test.ops) == 1
            and len(stmt.test.comparators) == 1
            and _const_int(stmt.test.comparators[0]) is not None
            and len(stmt.body) == 1
            and isinstance(stmt.body[0], ast.AugAssign)
            and _eh_nome(stmt.body[0].target, "pontos")
            and _const_int(stmt.body[0].value) is not None
        ):
            return False, (
                "O modo visual aceita apenas condicoes simples do tipo "
                "'if dado >= N: pontos += X'."
            ), None

        op_node = stmt.test.ops[0]
        if isinstance(op_node, ast.GtE):
            operador = ">="
        elif isinstance(op_node, ast.Gt):
            operador = ">"
        elif isinstance(op_node, ast.LtE):
            operador = "<="
        elif isinstance(op_node, ast.Lt):
            operador = "<"
        else:
            return False, "Esse tipo de comparacao ainda nao esta disponivel no modo visual.", None

        valor = _const_int(stmt.body[0].value)
        if isinstance(stmt.body[0].op, ast.Add):
            bonus = valor
        elif isinstance(stmt.body[0].op, ast.Sub):
            bonus = -valor
        else:
            return False, "O modo visual aceita apenas ajustes com + ou -.", None

        blocos.append(
            {
                "tipo": "bonus",
                "operador": operador,
                "limiar": _const_int(stmt.test.comparators[0]),
                "bonus": bonus,
            }
        )

    retorno = func.body[-1]
    if not isinstance(retorno, ast.Return):
        return False, "O modo visual precisa que a funcao termine com return.", None

    valor = retorno.value
    if (
        isinstance(valor, ast.Call)
        and _eh_nome(valor.func, "int")
        and len(valor.args) == 1
        and _eh_nome(valor.args[0], "pontos")
    ):
        blocos.append({"tipo": "return_simple"})
        return True, "Codigo de PA importado para o modo visual.", blocos

    if not (
        isinstance(valor, ast.Call)
        and _eh_nome(valor.func, "int")
        and len(valor.args) == 1
        and isinstance(valor.args[0], ast.Call)
        and _eh_nome(valor.args[0].func, "max")
        and len(valor.args[0].args) == 2
        and _const_int(valor.args[0].args[0]) is not None
        and isinstance(valor.args[0].args[1], ast.Call)
        and _eh_nome(valor.args[0].args[1].func, "min")
        and len(valor.args[0].args[1].args) == 2
        and _const_int(valor.args[0].args[1].args[0]) is not None
        and _eh_nome(valor.args[0].args[1].args[1], "pontos")
    ):
        return False, (
            "O modo visual reconhece retornos como 'return int(pontos)' "
            "ou 'return int(max(A, min(B, pontos)))'."
        ), None

    blocos.append(
        {
            "tipo": "return_clamp",
            "minimo": _const_int(valor.args[0].args[0]),
            "maximo": _const_int(valor.args[0].args[1].args[0]),
        }
    )
    return True, "Codigo de PA importado para o modo visual.", blocos


def _resumo_efeitos(efeito: dict) -> str:
    partes = []
    for chave, valor in efeito.items():
        if isinstance(valor, bool):
            partes.append(f"{chave}={valor}")
        else:
            sinal = "+" if valor >= 0 else ""
            partes.append(f"{chave}:{sinal}{valor}")
    return " | ".join(partes)


class EditorCodigo:
    def __init__(self, rect: pygame.Rect, texto: str = ""):
        self.rect = pygame.Rect(rect)
        self.texto = texto
        self.ativo = False
        self.scroll_linha = 0
        self.cursor_linha = 0
        self.cursor_coluna = 0
        self._garantir_cursor_valido()

    def _linhas(self) -> list[str]:
        return self.texto.split("\n") if self.texto else [""]

    def _definir_linhas(self, linhas: list[str]):
        self.texto = "\n".join(linhas)
        self._garantir_cursor_valido()

    def _garantir_cursor_valido(self):
        linhas = self._linhas()
        self.cursor_linha = max(0, min(self.cursor_linha, len(linhas) - 1))
        self.cursor_coluna = max(
            0,
            min(self.cursor_coluna, len(linhas[self.cursor_linha])),
        )

    def set_texto(self, texto: str):
        self.texto = texto
        self.cursor_linha = 0
        self.cursor_coluna = 0
        self.scroll_linha = 0
        self._garantir_cursor_valido()

    def inserir_texto(self, trecho: str):
        linhas = self._linhas()
        linha = linhas[self.cursor_linha]
        antes = linha[:self.cursor_coluna]
        depois = linha[self.cursor_coluna:]
        novo = antes + trecho + depois
        novas_linhas = novo.split("\n")
        linhas[self.cursor_linha:self.cursor_linha + 1] = novas_linhas
        self.cursor_linha += len(novas_linhas) - 1
        self.cursor_coluna = len(novas_linhas[-1]) - len(depois)
        self._definir_linhas(linhas)

    def get_texto(self) -> str:
        return self.texto

    def processar_evento(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.ativo = self.rect.collidepoint(event.pos)
            if self.ativo:
                self._cursor_por_mouse(event.pos)
                return True

        if event.type == pygame.MOUSEWHEEL and self.ativo:
            self.scroll_linha = max(0, self.scroll_linha - event.y)
            return True

        if not self.ativo or event.type != pygame.KEYDOWN:
            return False

        linhas = self._linhas()
        linha_atual = linhas[self.cursor_linha]

        if event.key == pygame.K_BACKSPACE:
            if self.cursor_coluna > 0:
                linhas[self.cursor_linha] = (
                    linha_atual[:self.cursor_coluna - 1] +
                    linha_atual[self.cursor_coluna:]
                )
                self.cursor_coluna -= 1
            elif self.cursor_linha > 0:
                anterior = linhas[self.cursor_linha - 1]
                self.cursor_coluna = len(anterior)
                linhas[self.cursor_linha - 1] = anterior + linha_atual
                del linhas[self.cursor_linha]
                self.cursor_linha -= 1
            self._definir_linhas(linhas)
            return True

        if event.key == pygame.K_DELETE:
            if self.cursor_coluna < len(linha_atual):
                linhas[self.cursor_linha] = (
                    linha_atual[:self.cursor_coluna] +
                    linha_atual[self.cursor_coluna + 1:]
                )
            elif self.cursor_linha < len(linhas) - 1:
                linhas[self.cursor_linha] = linha_atual + linhas[self.cursor_linha + 1]
                del linhas[self.cursor_linha + 1]
            self._definir_linhas(linhas)
            return True

        if event.key == pygame.K_RETURN:
            indent = ""
            for ch in linha_atual:
                if ch in " \t":
                    indent += ch
                else:
                    break
            if linha_atual[:self.cursor_coluna].rstrip().endswith(":"):
                indent += "    "
            esquerda = linha_atual[:self.cursor_coluna]
            direita = linha_atual[self.cursor_coluna:]
            linhas[self.cursor_linha] = esquerda
            linhas.insert(self.cursor_linha + 1, indent + direita)
            self.cursor_linha += 1
            self.cursor_coluna = len(indent)
            self._definir_linhas(linhas)
            return True

        if event.key == pygame.K_TAB:
            self.inserir_texto("    ")
            return True

        if event.key == pygame.K_LEFT:
            if self.cursor_coluna > 0:
                self.cursor_coluna -= 1
            elif self.cursor_linha > 0:
                self.cursor_linha -= 1
                self.cursor_coluna = len(linhas[self.cursor_linha])
            return True

        if event.key == pygame.K_RIGHT:
            if self.cursor_coluna < len(linha_atual):
                self.cursor_coluna += 1
            elif self.cursor_linha < len(linhas) - 1:
                self.cursor_linha += 1
                self.cursor_coluna = 0
            return True

        if event.key == pygame.K_UP:
            self.cursor_linha = max(0, self.cursor_linha - 1)
            self.cursor_coluna = min(self.cursor_coluna, len(linhas[self.cursor_linha]))
            return True

        if event.key == pygame.K_DOWN:
            self.cursor_linha = min(len(linhas) - 1, self.cursor_linha + 1)
            self.cursor_coluna = min(self.cursor_coluna, len(linhas[self.cursor_linha]))
            return True

        if event.key == pygame.K_HOME:
            self.cursor_coluna = 0
            return True

        if event.key == pygame.K_END:
            self.cursor_coluna = len(linhas[self.cursor_linha])
            return True

        if event.unicode and event.unicode >= " ":
            self.inserir_texto(event.unicode)
            return True

        return False

    def _cursor_por_mouse(self, pos: tuple[int, int]):
        fnt = fonte_codigo(18)
        line_h = fnt.get_height() + 4
        margem_topo = 8
        margem_esq = 46
        linha_idx = (pos[1] - self.rect.y - margem_topo) // max(1, line_h)
        self.cursor_linha = max(0, self.scroll_linha + linha_idx)
        linhas = self._linhas()
        self.cursor_linha = min(self.cursor_linha, len(linhas) - 1)

        texto = linhas[self.cursor_linha]
        alvo_x = pos[0] - (self.rect.x + margem_esq)
        coluna = 0
        for i in range(len(texto) + 1):
            if fnt.size(texto[:i])[0] >= alvo_x:
                coluna = i
                break
            coluna = i
        self.cursor_coluna = coluna
        self._garantir_cursor_valido()

    def desenhar(self, surf: pygame.Surface):
        pygame.draw.rect(surf, (12, 22, 16), self.rect, border_radius=8)
        pygame.draw.rect(
            surf,
            DOURADO if self.ativo else COR_BORDA,
            self.rect,
            2,
            border_radius=8,
        )

        fnt = fonte_codigo(18)
        fnt_num = fonte(13)
        line_h = fnt.get_height() + 4
        visible = max(1, (self.rect.height - 16) // line_h)
        linhas = self._linhas()
        max_scroll = max(0, len(linhas) - visible)
        self.scroll_linha = min(self.scroll_linha, max_scroll)

        y = self.rect.y + 8
        for idx in range(self.scroll_linha, min(len(linhas), self.scroll_linha + visible)):
            texto = linhas[idx]
            n = fnt_num.render(str(idx + 1).rjust(2), True, CINZA_MEDIO)
            surf.blit(n, (self.rect.x + 8, y + 2))
            t = fnt.render(texto or " ", True, BRANCO)
            surf.blit(t, (self.rect.x + 42, y))
            y += line_h

        if self.ativo:
            t_ms = pygame.time.get_ticks()
            if (t_ms // 500) % 2 == 0:
                cursor_y = (
                    self.rect.y + 8 +
                    (self.cursor_linha - self.scroll_linha) * line_h
                )
                if self.rect.y + 4 <= cursor_y <= self.rect.bottom - line_h:
                    prefixo = linhas[self.cursor_linha][:self.cursor_coluna]
                    cursor_x = self.rect.x + 42 + fnt.size(prefixo)[0]
                    pygame.draw.line(
                        surf,
                        DOURADO,
                        (cursor_x, cursor_y),
                        (cursor_x, cursor_y + fnt.get_height()),
                        2,
                    )

        info = fonte(12).render(
            f"Linha {self.cursor_linha + 1}  Coluna {self.cursor_coluna + 1}",
            True,
            (170, 190, 170),
        )
        surf.blit(info, (self.rect.right - info.get_width() - 10, self.rect.bottom - 18))


class CampoTexto:
    def __init__(self, rect: pygame.Rect, texto: str = "", placeholder: str = ""):
        self.rect = pygame.Rect(rect)
        self.texto = texto
        self.placeholder = placeholder
        self.ativo = False
        self.cursor = len(texto)

    def set_texto(self, texto: str):
        self.texto = texto
        self.cursor = min(self.cursor, len(self.texto))

    def processar_tecla(self, event: pygame.event.Event) -> bool:
        if not self.ativo or event.type != pygame.KEYDOWN:
            return False

        if event.key == pygame.K_BACKSPACE:
            if self.cursor > 0:
                self.texto = self.texto[:self.cursor - 1] + self.texto[self.cursor:]
                self.cursor -= 1
            return True
        if event.key == pygame.K_DELETE:
            if self.cursor < len(self.texto):
                self.texto = self.texto[:self.cursor] + self.texto[self.cursor + 1:]
            return True
        if event.key == pygame.K_LEFT:
            self.cursor = max(0, self.cursor - 1)
            return True
        if event.key == pygame.K_RIGHT:
            self.cursor = min(len(self.texto), self.cursor + 1)
            return True
        if event.key == pygame.K_HOME:
            self.cursor = 0
            return True
        if event.key == pygame.K_END:
            self.cursor = len(self.texto)
            return True
        if event.key in (pygame.K_RETURN, pygame.K_TAB):
            return True
        if event.unicode and event.unicode >= " ":
            self.texto = self.texto[:self.cursor] + event.unicode + self.texto[self.cursor:]
            self.cursor += len(event.unicode)
            return True
        return False

    def desenhar(self, surf: pygame.Surface, titulo: str):
        label = fonte(13, True).render(titulo, True, (200, 220, 180))
        surf.blit(label, (self.rect.x, self.rect.y - 18))
        pygame.draw.rect(surf, (15, 30, 18), self.rect, border_radius=6)
        pygame.draw.rect(
            surf,
            DOURADO if self.ativo else COR_BORDA,
            self.rect,
            2,
            border_radius=6,
        )
        fnt = fonte(15)
        texto = self.texto if self.texto else self.placeholder
        cor = BRANCO if self.texto else (120, 140, 120)
        visual = texto
        while fnt.size(visual)[0] > self.rect.width - 14 and len(visual) > 4:
            visual = visual[1:]
        if visual != texto:
            visual = "..." + visual
        surf.blit(fnt.render(visual, True, cor), (self.rect.x + 7, self.rect.y + 6))


class EditorVisualPA:
    def __init__(self):
        self.rect_workspace = pygame.Rect(
            LAB_WORKSPACE_X,
            LAB_CONTEUDO_Y,
            LAB_WORKSPACE_W,
            LAB_CONTEUDO_H,
        )
        self.rect_side = pygame.Rect(
            LAB_SIDE_X,
            LAB_CONTEUDO_Y,
            LAB_SIDE_W,
            LAB_CONTEUDO_H,
        )
        self.blocos = _modelo_visual_pa_padrao()
        self.selected_idx = 0
        self.drag_bonus_idx: int | None = None
        self.drag_y = 0
        self._controles: list[tuple[str, Botao]] = []

        side_x = self.rect_side.x + 20
        side_top = self.rect_side.y + 18
        self.btn_add_bonus = Botao(side_x, side_top, 170, 36, "Novo Bonus", BTN_NORMAL, BTN_HOVER, tamanho_fonte=14)
        self.btn_return_simple = Botao(side_x + 180, side_top, 180, 36, "Retorno simples", BTN_NORMAL, BTN_HOVER, tamanho_fonte=14)
        self.btn_return_clamp = Botao(side_x + 370, side_top, 182, 36, "Retorno com faixa", BTN_NORMAL, BTN_HOVER, tamanho_fonte=14)
        self._recriar_controles()

    def carregar_de_codigo(self, codigo: str) -> tuple[bool, str]:
        ok, msg, blocos = _parse_pa_visual(codigo)
        if ok and blocos:
            self.blocos = blocos
            self.selected_idx = min(self.selected_idx, len(self.blocos) - 1)
            self._recriar_controles()
        return ok, msg

    def codigo_atual(self) -> str:
        return _gerar_codigo_pa_visual(self.blocos)

    def _recriar_controles(self):
        self._controles = []
        base_x = self.rect_side.x + 20
        y = self.rect_side.y + 174
        bloco = self.blocos[self.selected_idx]

        def add(acao: str, x: int, y_btn: int, larg: int, texto: str, cor=COR_PAINEL_CLARO):
            self._controles.append(
                (
                    acao,
                    Botao(x, y_btn, larg, 32, texto, cor, BTN_HOVER, tamanho_fonte=13),
                )
            )

        if bloco["tipo"] == "base":
            add("base:min:-1", base_x, y, 34, "-")
            add("base:min:+1", base_x + 180, y, 34, "+")
            add("base:div:-1", base_x, y + 54, 34, "-")
            add("base:div:+1", base_x + 180, y + 54, 34, "+")
        elif bloco["tipo"] == "bonus":
            add("bonus:op", base_x, y, 110, "Trocar operador")
            add("bonus:lim:-1", base_x, y + 54, 34, "-")
            add("bonus:lim:+1", base_x + 180, y + 54, 34, "+")
            add("bonus:val:-1", base_x, y + 108, 34, "-")
            add("bonus:val:+1", base_x + 180, y + 108, 34, "+")
            add("bonus:remove", base_x + 250, y, 160, "Remover bloco", BTN_PERIGO)
        elif bloco["tipo"] == "return_simple":
            add("retorno:para_clamp", base_x, y, 220, "Ativar faixa final")
        elif bloco["tipo"] == "return_clamp":
            add("ret:min:-1", base_x, y, 34, "-")
            add("ret:min:+1", base_x + 180, y, 34, "+")
            add("ret:max:-1", base_x, y + 54, 34, "-")
            add("ret:max:+1", base_x + 180, y + 54, 34, "+")
            add("retorno:para_simples", base_x + 250, y, 180, "Retorno simples")

    def _bonus_apenas(self) -> list[dict]:
        return [copy.deepcopy(b) for b in self.blocos if b["tipo"] == "bonus"]

    def _reconstruir(self, bonus: list[dict]):
        base = copy.deepcopy(self.blocos[0])
        retorno = copy.deepcopy(self.blocos[-1])
        self.blocos = [base] + bonus + [retorno]
        self.selected_idx = min(self.selected_idx, len(self.blocos) - 1)
        self._recriar_controles()

    def _retorno_simples(self):
        self.blocos[-1] = {"tipo": "return_simple"}
        self.selected_idx = len(self.blocos) - 1
        self._recriar_controles()

    def _retorno_clamp(self):
        self.blocos[-1] = {"tipo": "return_clamp", "minimo": 3, "maximo": 8}
        self.selected_idx = len(self.blocos) - 1
        self._recriar_controles()

    def _cards_top(self) -> int:
        return self.rect_workspace.y + 78

    def _slot_h(self) -> int:
        return 74

    def _card_rect(self, idx: int) -> pygame.Rect:
        top = self._cards_top()
        return pygame.Rect(
            self.rect_workspace.x + 18,
            top + idx * self._slot_h(),
            self.rect_workspace.width - 36,
            60,
        )

    def _bloco_em_pos(self, pos: tuple[int, int]) -> int | None:
        for idx in range(len(self.blocos)):
            if self._card_rect(idx).collidepoint(pos):
                return idx
        return None

    def _aplicar_acao(self, acao: str):
        bloco = self.blocos[self.selected_idx]
        if acao == "add_bonus":
            self.blocos.insert(len(self.blocos) - 1, {"tipo": "bonus", "operador": ">=", "limiar": 10, "bonus": 1})
            self.selected_idx = len(self.blocos) - 2
        elif acao == "set_return_simple":
            self._retorno_simples()
        elif acao == "set_return_clamp":
            self._retorno_clamp()
        elif acao == "base:min:-1":
            bloco["minimo"] = max(0, bloco["minimo"] - 1)
        elif acao == "base:min:+1":
            bloco["minimo"] = min(20, bloco["minimo"] + 1)
        elif acao == "base:div:-1":
            bloco["divisor"] = max(1, bloco["divisor"] - 1)
        elif acao == "base:div:+1":
            bloco["divisor"] = min(12, bloco["divisor"] + 1)
        elif acao == "bonus:op":
            ops = [">=", ">", "<=", "<"]
            atual = ops.index(bloco["operador"])
            bloco["operador"] = ops[(atual + 1) % len(ops)]
        elif acao == "bonus:lim:-1":
            bloco["limiar"] = max(1, bloco["limiar"] - 1)
        elif acao == "bonus:lim:+1":
            bloco["limiar"] = min(12, bloco["limiar"] + 1)
        elif acao == "bonus:val:-1":
            bloco["bonus"] = max(-8, bloco["bonus"] - 1)
        elif acao == "bonus:val:+1":
            bloco["bonus"] = min(8, bloco["bonus"] + 1)
        elif acao == "bonus:remove" and bloco["tipo"] == "bonus":
            del self.blocos[self.selected_idx]
            self.selected_idx = max(0, min(self.selected_idx - 1, len(self.blocos) - 1))
        elif acao == "retorno:para_clamp":
            self._retorno_clamp()
        elif acao == "retorno:para_simples":
            self._retorno_simples()
        elif acao == "ret:min:-1":
            bloco["minimo"] = max(0, bloco["minimo"] - 1)
            bloco["maximo"] = max(bloco["minimo"], bloco["maximo"])
        elif acao == "ret:min:+1":
            bloco["minimo"] = min(bloco["maximo"], bloco["minimo"] + 1)
        elif acao == "ret:max:-1":
            bloco["maximo"] = max(bloco["minimo"], bloco["maximo"] - 1)
        elif acao == "ret:max:+1":
            bloco["maximo"] = min(20, bloco["maximo"] + 1)
        self._recriar_controles()

    def processar_evento(self, event: pygame.event.Event) -> bool:
        if self.btn_add_bonus.processar_evento(event):
            self._aplicar_acao("add_bonus")
            return True
        if self.btn_return_simple.processar_evento(event):
            self._aplicar_acao("set_return_simple")
            return True
        if self.btn_return_clamp.processar_evento(event):
            self._aplicar_acao("set_return_clamp")
            return True

        for acao, btn in self._controles:
            if btn.processar_evento(event):
                self._aplicar_acao(acao)
                return True

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            idx = self._bloco_em_pos(event.pos)
            if idx is not None:
                self.selected_idx = idx
                self._recriar_controles()
                if self.blocos[idx]["tipo"] == "bonus":
                    self.drag_bonus_idx = idx - 1
                    self.drag_y = event.pos[1]
                return True

        if event.type == pygame.MOUSEMOTION and self.drag_bonus_idx is not None:
            self.drag_y = event.pos[1]
            return True

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.drag_bonus_idx is not None:
            bonus = self._bonus_apenas()
            if bonus:
                top_bonus = self._cards_top() + self._slot_h()
                novo = int((event.pos[1] - top_bonus + self._slot_h() // 2) // self._slot_h())
                novo = max(0, min(len(bonus) - 1, novo))
                bloco = bonus.pop(self.drag_bonus_idx)
                bonus.insert(novo, bloco)
                self._reconstruir(bonus)
                self.selected_idx = novo + 1
            self.drag_bonus_idx = None
            return True

        return False

    def atualizar(self, pos_mouse: tuple[int, int]):
        self.btn_add_bonus.atualizar_hover(pos_mouse)
        self.btn_return_simple.atualizar_hover(pos_mouse)
        self.btn_return_clamp.atualizar_hover(pos_mouse)
        for _, btn in self._controles:
            btn.atualizar_hover(pos_mouse)

    def desenhar(self, surf: pygame.Surface):
        pygame.draw.rect(surf, (18, 40, 22), self.rect_workspace, border_radius=8)
        pygame.draw.rect(surf, COR_BORDA, self.rect_workspace, 2, border_radius=8)
        pygame.draw.rect(surf, (22, 46, 26), self.rect_side, border_radius=8)
        pygame.draw.rect(surf, COR_BORDA, self.rect_side, 2, border_radius=8)

        titulo = fonte(18, True).render("Blocos de PA", True, DOURADO)
        surf.blit(titulo, (self.rect_workspace.x + 14, self.rect_workspace.y + 8))
        dica = fonte(13).render(
            "Arraste blocos BONUS para mudar a ordem. Base e retorno ficam encaixados nas extremidades.",
            True,
            (175, 210, 175),
        )
        surf.blit(dica, (self.rect_workspace.x + 14, self.rect_workspace.y + 34))

        dragged_rect = None
        for idx, bloco in enumerate(self.blocos):
            rect = self._card_rect(idx)
            if idx == self.selected_idx:
                cor = (58, 115, 70)
            else:
                cor = (44, 82, 52)
            if bloco["tipo"] == "base":
                cor = (55, 95, 120) if idx != self.selected_idx else (65, 120, 150)
            elif bloco["tipo"].startswith("return"):
                cor = (95, 85, 40) if idx != self.selected_idx else (130, 110, 45)

            desenhar_por_ultimo = self.drag_bonus_idx is not None and idx == self.drag_bonus_idx + 1
            if desenhar_por_ultimo:
                dragged_rect = rect
                continue

            pygame.draw.rect(surf, cor, rect, border_radius=10)
            pygame.draw.rect(surf, DOURADO if idx == self.selected_idx else (80, 110, 80), rect, 2, border_radius=10)
            self._desenhar_bloco_pa(surf, rect, bloco, bloqueado=bloco["tipo"] != "bonus")

        if self.drag_bonus_idx is not None and dragged_rect is not None:
            bloco = self.blocos[self.drag_bonus_idx + 1]
            rect_drag = dragged_rect.copy()
            rect_drag.y = self.drag_y - rect_drag.height // 2
            pygame.draw.rect(surf, (88, 155, 88), rect_drag, border_radius=10)
            pygame.draw.rect(surf, DOURADO, rect_drag, 3, border_radius=10)
            self._desenhar_bloco_pa(surf, rect_drag, bloco, bloqueado=False)

        side_x = self.rect_side.x + 20
        painel_t = fonte(18, True).render("Ferramentas visuais", True, DOURADO)
        surf.blit(painel_t, (side_x, self.rect_side.y + 64))
        self.btn_add_bonus.desenhar(surf)
        self.btn_return_simple.desenhar(surf)
        self.btn_return_clamp.desenhar(surf)

        bloco = self.blocos[self.selected_idx]
        subt = fonte(16, True).render("Bloco selecionado", True, DOURADO)
        surf.blit(subt, (side_x, self.rect_side.y + 132))

        for _, btn in self._controles:
            btn.desenhar(surf)

        info_y = self.rect_side.y + 174
        if bloco["tipo"] == "base":
            renderizar_texto_multilinha(
                surf,
                (
                    "Base do calculo:\n"
                    f"- minimo garantido: {bloco['minimo']}\n"
                    f"- divisor do dado: {bloco['divisor']}"
                ),
                side_x + 44,
                info_y,
                240,
                15,
                CINZA_CLARO,
                espacamento=5,
            )
        elif bloco["tipo"] == "bonus":
            renderizar_texto_multilinha(
                surf,
                (
                    "Condicao bonus:\n"
                    f"- se dado {bloco['operador']} {bloco['limiar']}\n"
                    f"- ajuste em pontos: {bloco['bonus']}"
                ),
                side_x + 44,
                info_y,
                240,
                15,
                CINZA_CLARO,
                espacamento=5,
            )
        elif bloco["tipo"] == "return_simple":
            renderizar_texto_multilinha(
                surf,
                "Retorno simples:\n- devolve o valor atual de pontos sem faixa final.",
                side_x + 44,
                info_y,
                260,
                15,
                CINZA_CLARO,
                espacamento=5,
            )
        else:
            renderizar_texto_multilinha(
                surf,
                (
                    "Retorno com faixa:\n"
                    f"- minimo final: {bloco['minimo']}\n"
                    f"- maximo final: {bloco['maximo']}"
                ),
                side_x + 44,
                info_y,
                260,
                15,
                CINZA_CLARO,
                espacamento=5,
            )

        preview = fonte_codigo(15).render(self.codigo_atual().splitlines()[0], True, BRANCO)
        surf.blit(preview, (side_x, 590))
        renderizar_texto_multilinha(
            surf,
            "O Python correspondente sera gerado automaticamente quando voce validar ou aplicar.",
            side_x,
            612,
            540,
            13,
            (175, 205, 175),
        )

    def _desenhar_bloco_pa(self, surf: pygame.Surface, rect: pygame.Rect, bloco: dict, bloqueado: bool):
        fnt_t = fonte(16, True)
        fnt_s = fonte(13)
        if bloco["tipo"] == "base":
            titulo = "INICIO"
            texto = f"pontos = max({bloco['minimo']}, dado // {bloco['divisor']})"
        elif bloco["tipo"] == "bonus":
            titulo = "BONUS"
            op = "+=" if bloco["bonus"] >= 0 else "-="
            valor = abs(bloco["bonus"])
            texto = f"if dado {bloco['operador']} {bloco['limiar']}: pontos {op} {valor}"
        elif bloco["tipo"] == "return_clamp":
            titulo = "RETORNO"
            texto = f"return int(max({bloco['minimo']}, min({bloco['maximo']}, pontos)))"
        else:
            titulo = "RETORNO"
            texto = "return int(pontos)"

        surf.blit(fnt_t.render(titulo, True, BRANCO), (rect.x + 14, rect.y + 9))
        surf.blit(fnt_s.render(texto, True, CINZA_CLARO), (rect.x + 14, rect.y + 38))
        faixa = "Fixo" if bloqueado else "Arrastavel"
        surf.blit(fonte(11).render(faixa, True, (220, 220, 120)), (rect.right - 74, rect.y + 10))


class EditorVisualEventos:
    def __init__(self):
        self.rect_workspace = pygame.Rect(
            LAB_WORKSPACE_X,
            LAB_CONTEUDO_Y,
            LAB_WORKSPACE_W,
            LAB_CONTEUDO_H,
        )
        self.rect_side = pygame.Rect(
            LAB_SIDE_X,
            LAB_CONTEUDO_Y,
            LAB_SIDE_W,
            LAB_CONTEUDO_H,
        )
        self.eventos: list[dict] = [novo_evento_template("positivo")]
        self.selected_idx = 0
        self.scroll_px = 0
        self.drag_idx: int | None = None
        self.drag_y = 0
        self._botoes_efeito: list[tuple[str, Botao]] = []
        self._color_rects: list[tuple[tuple[int, int, int], pygame.Rect]] = []

        side_x = self.rect_side.x + 20
        side_top = self.rect_side.y + 18
        self.btn_novo_pos = Botao(side_x, side_top, 150, 36, "Novo positivo", BTN_NORMAL, BTN_HOVER, tamanho_fonte=14)
        self.btn_novo_neg = Botao(side_x + 160, side_top, 150, 36, "Novo negativo", BTN_NORMAL, BTN_HOVER, tamanho_fonte=14)
        self.btn_duplicar = Botao(side_x + 320, side_top, 120, 36, "Duplicar", BTN_NORMAL, BTN_HOVER, tamanho_fonte=14)
        self.btn_remover = Botao(side_x + 450, side_top, 102, 36, "Excluir", BTN_PERIGO, (220, 60, 60), tamanho_fonte=14)
        self.btn_tipo_pos = Botao(side_x, self.rect_side.y + 178, 110, 32, "Positivo", BTN_NORMAL, BTN_HOVER, tamanho_fonte=13)
        self.btn_tipo_neg = Botao(side_x + 120, self.rect_side.y + 178, 110, 32, "Negativo", BTN_PERIGO, (220, 60, 60), tamanho_fonte=13)
        self.btn_add_efeito = Botao(side_x, self.rect_side.y + 296, 130, 32, "+ Efeito", BTN_NORMAL, BTN_HOVER, tamanho_fonte=13)

        self.campo_titulo = CampoTexto(pygame.Rect(side_x, self.rect_side.y + 94, 548, 30), placeholder="Titulo do evento")
        self.campo_descricao = CampoTexto(pygame.Rect(side_x, self.rect_side.y + 132, 548, 30), placeholder="Descricao do evento")
        self.campo_msg = CampoTexto(pygame.Rect(side_x, self.rect_side.y + 222, 548, 30), placeholder="Mensagem pedagogica")
        self._campos = [self.campo_titulo, self.campo_descricao, self.campo_msg]
        self._sincronizar_campos_da_selecao()
        self._recriar_botoes_efeito()

    def carregar_de_codigo(self, codigo: str, validador_eventos) -> tuple[bool, str]:
        ok, msg, eventos = validador_eventos(codigo)
        if ok and eventos is not None:
            self.eventos = copy.deepcopy(eventos)
            self.selected_idx = max(0, min(self.selected_idx, len(self.eventos) - 1))
            self.scroll_px = 0
            self._sincronizar_campos_da_selecao()
            self._recriar_botoes_efeito()
        return ok, msg

    def codigo_atual(self) -> str:
        return gerar_codigo_eventos(self.eventos)

    def _evento_sel(self) -> dict:
        return self.eventos[self.selected_idx]

    def _sincronizar_campos_da_selecao(self):
        if not self.eventos:
            return
        evento = self._evento_sel()
        self.campo_titulo.set_texto(evento["titulo"])
        self.campo_descricao.set_texto(evento["descricao"])
        self.campo_msg.set_texto(evento["mensagem_pedagogica"])

    def _aplicar_campos_na_selecao(self):
        evento = self._evento_sel()
        evento["titulo"] = self.campo_titulo.texto or "Novo Evento"
        evento["descricao"] = self.campo_descricao.texto or "Descreva aqui o efeito ambiental."
        evento["mensagem_pedagogica"] = self.campo_msg.texto or "Explique aqui a ideia pedagogica do evento."

    def _slot_h(self) -> int:
        return 64

    def _cards_top(self) -> int:
        return self.rect_workspace.y + 74

    def _card_rect(self, idx: int) -> pygame.Rect:
        top = self._cards_top() - self.scroll_px
        return pygame.Rect(self.rect_workspace.x + 16, top + idx * self._slot_h(), self.rect_workspace.width - 32, 54)

    def _evento_em_pos(self, pos: tuple[int, int]) -> int | None:
        for idx in range(len(self.eventos)):
            rect = self._card_rect(idx)
            if rect.collidepoint(pos) and rect.bottom >= self.rect_workspace.y and rect.top <= self.rect_workspace.bottom:
                return idx
        return None

    def _next_effect_key(self, usados: set[str], atual: str | None = None) -> str:
        for chave in EFFECT_KEYS_ORDER:
            if chave == atual or chave not in usados:
                return chave
        return atual or EFFECT_KEYS_ORDER[0]

    def _recriar_botoes_efeito(self):
        self._botoes_efeito = []
        self._color_rects = []
        if not self.eventos:
            return
        evento = self._evento_sel()
        efeitos = list(evento["efeito"].items())
        y = self.rect_side.y + 338
        for idx, (chave, valor) in enumerate(efeitos):
            x = self.rect_side.x + 20
            self._botoes_efeito.append((f"key:{idx}", Botao(x, y, 188, 30, chave, COR_PAINEL_CLARO, BTN_HOVER, tamanho_fonte=12)))
            self._botoes_efeito.append((f"dec:{idx}", Botao(x + 198, y, 30, 30, "-", COR_PAINEL_CLARO, BTN_HOVER, tamanho_fonte=14)))
            rotulo_valor = str(valor)
            self._botoes_efeito.append((f"toggle:{idx}", Botao(x + 234, y, 94, 30, rotulo_valor, BTN_NORMAL, BTN_HOVER, tamanho_fonte=12)))
            self._botoes_efeito.append((f"inc:{idx}", Botao(x + 334, y, 30, 30, "+", COR_PAINEL_CLARO, BTN_HOVER, tamanho_fonte=14)))
            self._botoes_efeito.append((f"del:{idx}", Botao(x + 370, y, 36, 30, "X", BTN_PERIGO, (220, 60, 60), tamanho_fonte=12)))
            y += 38

        for i, cor in enumerate(COLOR_PRESETS):
            rect = pygame.Rect(self.rect_side.x + 280 + i * 40, self.rect_side.y + 180, 28, 28)
            self._color_rects.append((cor, rect))

    def _mudar_tipo(self, tipo: str):
        evento = self._evento_sel()
        evento["tipo"] = tipo
        if tipo == "negativo" and evento["cor"] == (80, 160, 80):
            evento["cor"] = (205, 60, 30)
        elif tipo == "positivo" and evento["cor"] == (205, 60, 30):
            evento["cor"] = (80, 160, 80)
        self._recriar_botoes_efeito()

    def _adicionar_evento(self, tipo: str):
        self.eventos.append(novo_evento_template(tipo))
        self.selected_idx = len(self.eventos) - 1
        self._sincronizar_campos_da_selecao()
        self._recriar_botoes_efeito()

    def _duplicar_evento(self):
        evento = copy.deepcopy(self._evento_sel())
        self.eventos.insert(self.selected_idx + 1, evento)
        self.selected_idx += 1
        self._sincronizar_campos_da_selecao()
        self._recriar_botoes_efeito()

    def _remover_evento(self):
        if len(self.eventos) <= 1:
            return
        del self.eventos[self.selected_idx]
        self.selected_idx = max(0, min(self.selected_idx, len(self.eventos) - 1))
        self._sincronizar_campos_da_selecao()
        self._recriar_botoes_efeito()

    def _adicionar_efeito(self):
        efeito = self._evento_sel()["efeito"]
        if len(efeito) >= 4:
            return
        chave = self._next_effect_key(set(efeito.keys()))
        if chave == "praga":
            efeito[chave] = True
        else:
            efeito[chave] = 1 if self._evento_sel()["tipo"] == "positivo" else -1
        self._recriar_botoes_efeito()

    def _aplicar_acao_efeito(self, acao: str):
        evento = self._evento_sel()
        itens = list(evento["efeito"].items())
        tipo_acao, idx_txt = acao.split(":")
        idx = int(idx_txt)
        if idx >= len(itens):
            return
        chave, valor = itens[idx]

        if tipo_acao == "key":
            usados = set(evento["efeito"].keys())
            usados.discard(chave)
            ordem = EFFECT_KEYS_ORDER
            atual_idx = ordem.index(chave)
            nova = chave
            for passo in range(1, len(ordem) + 1):
                candidata = ordem[(atual_idx + passo) % len(ordem)]
                if candidata not in usados:
                    nova = candidata
                    break
            del evento["efeito"][chave]
            if nova == "praga":
                evento["efeito"][nova] = True
            else:
                evento["efeito"][nova] = valor if isinstance(valor, int) else 1
        elif tipo_acao == "dec" and chave != "praga":
            evento["efeito"][chave] = max(-10, int(valor) - 1)
        elif tipo_acao == "inc" and chave != "praga":
            evento["efeito"][chave] = min(10, int(valor) + 1)
        elif tipo_acao == "toggle":
            if chave == "praga":
                evento["efeito"][chave] = not bool(valor)
            else:
                evento["efeito"][chave] = int(valor)
        elif tipo_acao == "del" and len(evento["efeito"]) > 1:
            del evento["efeito"][chave]
        self._recriar_botoes_efeito()

    def processar_evento(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            clicou_campo = False
            for campo in self._campos:
                campo.ativo = campo.rect.collidepoint(event.pos)
                clicou_campo = clicou_campo or campo.ativo
            if clicou_campo:
                return True
            for campo in self._campos:
                campo.ativo = False

        if event.type == pygame.KEYDOWN:
            for campo in self._campos:
                if campo.processar_tecla(event):
                    self._aplicar_campos_na_selecao()
                    return True

        if self.btn_novo_pos.processar_evento(event):
            self._adicionar_evento("positivo")
            return True
        if self.btn_novo_neg.processar_evento(event):
            self._adicionar_evento("negativo")
            return True
        if self.btn_duplicar.processar_evento(event):
            self._duplicar_evento()
            return True
        if self.btn_remover.processar_evento(event):
            self._remover_evento()
            return True
        if self.btn_tipo_pos.processar_evento(event):
            self._mudar_tipo("positivo")
            return True
        if self.btn_tipo_neg.processar_evento(event):
            self._mudar_tipo("negativo")
            return True
        if self.btn_add_efeito.processar_evento(event):
            self._adicionar_efeito()
            return True

        for acao, btn in self._botoes_efeito:
            if btn.processar_evento(event):
                self._aplicar_acao_efeito(acao)
                return True

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for cor, rect in self._color_rects:
                if rect.collidepoint(event.pos):
                    self._evento_sel()["cor"] = cor
                    return True

            idx = self._evento_em_pos(event.pos)
            if idx is not None:
                self.selected_idx = idx
                self._sincronizar_campos_da_selecao()
                self._recriar_botoes_efeito()
                self.drag_idx = idx
                self.drag_y = event.pos[1]
                return True

        if event.type == pygame.MOUSEMOTION and self.drag_idx is not None:
            self.drag_y = event.pos[1]
            return True

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.drag_idx is not None:
            top = self._cards_top()
            novo = int((event.pos[1] - top + self.scroll_px + self._slot_h() // 2) // self._slot_h())
            novo = max(0, min(len(self.eventos) - 1, novo))
            evento = self.eventos.pop(self.drag_idx)
            self.eventos.insert(novo, evento)
            self.selected_idx = novo
            self.drag_idx = None
            self._sincronizar_campos_da_selecao()
            self._recriar_botoes_efeito()
            return True

        if event.type == pygame.MOUSEWHEEL:
            pos = pygame.mouse.get_pos()
            if self.rect_workspace.collidepoint(pos):
                total_h = len(self.eventos) * self._slot_h()
                visivel = self.rect_workspace.height - 86
                max_scroll = max(0, total_h - visivel)
                self.scroll_px = max(0, min(max_scroll, self.scroll_px - event.y * 28))
                return True

        return False

    def atualizar(self, pos_mouse: tuple[int, int]):
        for btn in (
            self.btn_novo_pos,
            self.btn_novo_neg,
            self.btn_duplicar,
            self.btn_remover,
            self.btn_tipo_pos,
            self.btn_tipo_neg,
            self.btn_add_efeito,
        ):
            btn.atualizar_hover(pos_mouse)
        for _, btn in self._botoes_efeito:
            btn.atualizar_hover(pos_mouse)

    def desenhar(self, surf: pygame.Surface):
        pygame.draw.rect(surf, (18, 40, 22), self.rect_workspace, border_radius=8)
        pygame.draw.rect(surf, COR_BORDA, self.rect_workspace, 2, border_radius=8)
        pygame.draw.rect(surf, (22, 46, 26), self.rect_side, border_radius=8)
        pygame.draw.rect(surf, COR_BORDA, self.rect_side, 2, border_radius=8)

        surf.blit(fonte(18, True).render("Eventos em blocos", True, DOURADO), (self.rect_workspace.x + 14, self.rect_workspace.y + 8))
        surf.blit(
            fonte(13).render("Arraste os cards para reordenar a fila. Clique em um card para editar os campos.", True, (175, 210, 175)),
            (self.rect_workspace.x + 14, self.rect_workspace.y + 34),
        )

        for idx, evento in enumerate(self.eventos):
            rect = self._card_rect(idx)
            if rect.bottom < self.rect_workspace.y + 10 or rect.top > self.rect_workspace.bottom - 10:
                continue
            selecionado = idx == self.selected_idx
            cor = evento["cor"]
            corpo = tuple(min(255, max(0, c)) for c in cor)
            if selecionado:
                corpo = tuple(min(255, c + 20) for c in corpo)
            pygame.draw.rect(surf, corpo, rect, border_radius=10)
            pygame.draw.rect(surf, DOURADO if selecionado else (80, 110, 80), rect, 2, border_radius=10)
            self._desenhar_card_evento(surf, rect, evento)

        if self.drag_idx is not None:
            evento = self.eventos[self.drag_idx]
            rect = self._card_rect(self.drag_idx).copy()
            rect.y = self.drag_y - rect.height // 2
            pygame.draw.rect(surf, tuple(min(255, c + 30) for c in evento["cor"]), rect, border_radius=10)
            pygame.draw.rect(surf, DOURADO, rect, 3, border_radius=10)
            self._desenhar_card_evento(surf, rect, evento)

        self.btn_novo_pos.desenhar(surf)
        self.btn_novo_neg.desenhar(surf)
        self.btn_duplicar.desenhar(surf)
        self.btn_remover.desenhar(surf)

        side_x = self.rect_side.x + 20
        subt = fonte(18, True).render("Editor do evento selecionado", True, DOURADO)
        surf.blit(subt, (side_x, self.rect_side.y + 62))

        self.campo_titulo.desenhar(surf, "Titulo")
        self.campo_descricao.desenhar(surf, "Descricao")
        self.btn_tipo_pos.desenhar(surf)
        self.btn_tipo_neg.desenhar(surf)
        self.campo_msg.desenhar(surf, "Mensagem pedagogica")

        cor_label = fonte(13, True).render("Cor do card", True, (200, 220, 180))
        surf.blit(cor_label, (self.rect_side.x + 280, self.rect_side.y + 160))
        evento = self._evento_sel()
        for cor, rect in self._color_rects:
            pygame.draw.rect(surf, cor, rect, border_radius=6)
            borda = DOURADO if tuple(cor) == tuple(evento["cor"]) else BRANCO
            pygame.draw.rect(surf, borda, rect, 2, border_radius=6)

        surf.blit(fonte(16, True).render("Efeitos", True, DOURADO), (side_x, self.rect_side.y + 266))
        self.btn_add_efeito.desenhar(surf)
        for _, btn in self._botoes_efeito:
            btn.desenhar(surf)

        renderizar_texto_multilinha(
            surf,
            f"Resumo: {_resumo_efeitos(evento['efeito'])}",
            side_x,
            self.rect_side.y + 422,
            548,
            13,
            (180, 210, 180),
        )

    def _desenhar_card_evento(self, surf: pygame.Surface, rect: pygame.Rect, evento: dict):
        fnt_t = fonte(15, True)
        fnt_s = fonte(12)
        titulo = evento["titulo"][:34]
        tipo = evento["tipo"].upper()
        surf.blit(fnt_t.render(titulo, True, BRANCO), (rect.x + 12, rect.y + 7))
        surf.blit(fnt_s.render(tipo, True, (255, 245, 200)), (rect.right - 92, rect.y + 9))
        resumo = _resumo_efeitos(evento["efeito"])
        surf.blit(fnt_s.render(resumo[:54], True, CINZA_CLARO), (rect.x + 12, rect.y + 29))
        desc = evento["descricao"][:56]
        surf.blit(fonte(11).render(desc, True, (240, 240, 220)), (rect.x + 12, rect.y + 43))


class LaboratorioPythonUI:
    def __init__(self, largura: int, altura: int):
        self.largura = largura
        self.altura = altura
        self.aba_ativa = "pa"
        self.modo_ativo = "visual"
        self.status_texto = "Escolha entre blocos visuais ou codigo Python."
        self.status_cor = (200, 220, 180)

        self.editor_pa = EditorCodigo(
            pygame.Rect(LAB_CODE_X, LAB_CONTEUDO_Y, LAB_CODE_W, LAB_CONTEUDO_H)
        )
        self.editor_eventos = EditorCodigo(
            pygame.Rect(LAB_CODE_X, LAB_CONTEUDO_Y, LAB_CODE_W, LAB_CONTEUDO_H)
        )

        self.visual_pa = EditorVisualPA()
        self.visual_eventos = EditorVisualEventos()

        self.btn_aba_pa = Botao(18, 104, 170, 40, "Calculo de PA", BTN_NORMAL, BTN_HOVER)
        self.btn_aba_eventos = Botao(198, 104, 130, 40, "Eventos", BTN_NORMAL, BTN_HOVER)
        self.btn_modo_visual = Botao(348, 104, 130, 40, "Modo Visual", BTN_NORMAL, BTN_HOVER)
        self.btn_modo_codigo = Botao(488, 104, 130, 40, "Modo Codigo", BTN_NORMAL, BTN_HOVER)
        self.btn_validar = Botao(638, 104, 110, 40, "Validar", BTN_NORMAL, BTN_HOVER)
        self.btn_aplicar = Botao(758, 104, 110, 40, "Aplicar", (45, 120, 65), (70, 165, 90))
        self.btn_resetar = Botao(878, 104, 190, 40, "Resetar padrao", BTN_PERIGO, (220, 60, 60), tamanho_fonte=15)

        self._botoes_bloco: list[Botao] = []
        self._recriar_botoes_bloco_codigo()

    @property
    def editor_ativo(self) -> EditorCodigo:
        return self.editor_pa if self.aba_ativa == "pa" else self.editor_eventos

    def _recriar_botoes_bloco_codigo(self):
        self._botoes_bloco = []
        snippets = PA_SNIPPETS if self.aba_ativa == "pa" else EVENT_SNIPPETS
        x = LAB_SNIPPET_X
        y = LAB_CONTEUDO_Y + 146
        for titulo, _ in snippets:
            self._botoes_bloco.append(
                Botao(x, y, 320, 42, titulo, COR_PAINEL_CLARO, BTN_HOVER, tamanho_fonte=15)
            )
            y += 52

    def definir_codigos(self, codigo_pa: str, codigo_eventos: str):
        self.editor_pa.set_texto(codigo_pa)
        self.editor_eventos.set_texto(codigo_eventos)
        ok_pa, msg_pa = self.visual_pa.carregar_de_codigo(codigo_pa)
        ok_evt, msg_evt = self.visual_eventos.carregar_de_codigo(
            codigo_eventos,
            self._validar_eventos_codigo,
        )
        if self.modo_ativo == "visual" and not (ok_pa and ok_evt):
            self.modo_ativo = "codigo"
            msgs = []
            if not ok_pa:
                msgs.append(f"PA: {msg_pa}")
            if not ok_evt:
                msgs.append(f"Eventos: {msg_evt}")
            self.set_status(
                "Algum conteudo atual nao coube no modo visual. Mantive o laboratorio em codigo. " + " ".join(msgs),
                (230, 170, 110),
            )

    def set_status(self, texto: str, cor: tuple[int, int, int]):
        self.status_texto = texto
        self.status_cor = cor

    def _validar_eventos_codigo(self, codigo: str):
        try:
            from .modding import REGRAS_PERSONALIZADAS
            return REGRAS_PERSONALIZADAS.validar_eventos(codigo)
        except Exception as exc:
            return False, f"Erro ao ler eventos: {exc}", None

    def _importar_visual_da_aba(self) -> tuple[bool, str]:
        if self.aba_ativa == "pa":
            ok, msg = self.visual_pa.carregar_de_codigo(self.editor_pa.get_texto())
            return ok, msg
        ok, msg = self.visual_eventos.carregar_de_codigo(
            self.editor_eventos.get_texto(),
            self._validar_eventos_codigo,
        )
        return ok, msg

    def _sincronizar_codigo_da_aba(self):
        if self.aba_ativa == "pa":
            self.editor_pa.set_texto(self.visual_pa.codigo_atual())
        else:
            self.editor_eventos.set_texto(self.visual_eventos.codigo_atual())

    def codigo_pa_atual(self) -> str:
        if self.modo_ativo == "visual":
            self.editor_pa.set_texto(self.visual_pa.codigo_atual())
        return self.editor_pa.get_texto()

    def codigo_eventos_atual(self) -> str:
        if self.modo_ativo == "visual":
            self.editor_eventos.set_texto(self.visual_eventos.codigo_atual())
        return self.editor_eventos.get_texto()

    def processar_evento(self, event: pygame.event.Event) -> str:
        if self.btn_aba_pa.processar_evento(event):
            self.aba_ativa = "pa"
            self._recriar_botoes_bloco_codigo()
            self.set_status("Aba de PA aberta.", (180, 220, 170))
            if self.modo_ativo == "visual":
                ok, msg = self._importar_visual_da_aba()
                if not ok:
                    self.modo_ativo = "codigo"
                    self.set_status(msg, (230, 170, 110))
            return "consumido"

        if self.btn_aba_eventos.processar_evento(event):
            self.aba_ativa = "eventos"
            self._recriar_botoes_bloco_codigo()
            self.set_status("Aba de eventos aberta.", (180, 220, 170))
            if self.modo_ativo == "visual":
                ok, msg = self._importar_visual_da_aba()
                if not ok:
                    self.modo_ativo = "codigo"
                    self.set_status(msg, (230, 170, 110))
            return "consumido"

        if self.btn_modo_visual.processar_evento(event):
            ok, msg = self._importar_visual_da_aba()
            if ok:
                self.modo_ativo = "visual"
                self.set_status(
                    "Modo visual ativado. Agora voce pode arrastar e encaixar blocos.",
                    (170, 220, 170),
                )
            else:
                self.set_status(msg, (230, 170, 110))
            return "consumido"

        if self.btn_modo_codigo.processar_evento(event):
            self.modo_ativo = "codigo"
            self.set_status(
                "Modo codigo ativado. Voce pode editar Python diretamente.",
                (180, 220, 170),
            )
            return "consumido"

        if self.btn_validar.processar_evento(event):
            return "validar"
        if self.btn_aplicar.processar_evento(event):
            return "aplicar"
        if self.btn_resetar.processar_evento(event):
            return "resetar"

        if self.modo_ativo == "codigo":
            if self.editor_ativo.processar_evento(event):
                return "consumido"

            snippets = PA_SNIPPETS if self.aba_ativa == "pa" else EVENT_SNIPPETS
            for i, btn in enumerate(self._botoes_bloco):
                if btn.processar_evento(event):
                    self.editor_ativo.inserir_texto(snippets[i][1])
                    self.set_status(
                        f"Bloco '{snippets[i][0]}' inserido no codigo.",
                        (210, 220, 140),
                    )
                    return "consumido"
            return ""

        if self.aba_ativa == "pa":
            if self.visual_pa.processar_evento(event):
                self.editor_pa.set_texto(self.visual_pa.codigo_atual())
                return "consumido"
        else:
            if self.visual_eventos.processar_evento(event):
                self.editor_eventos.set_texto(self.visual_eventos.codigo_atual())
                return "consumido"

        return ""

    def atualizar(self, pos_mouse: tuple[int, int]):
        for btn in (
            self.btn_aba_pa,
            self.btn_aba_eventos,
            self.btn_modo_visual,
            self.btn_modo_codigo,
            self.btn_validar,
            self.btn_aplicar,
            self.btn_resetar,
        ):
            btn.atualizar_hover(pos_mouse)

        if self.modo_ativo == "codigo":
            for btn in self._botoes_bloco:
                btn.atualizar_hover(pos_mouse)
        elif self.aba_ativa == "pa":
            self.visual_pa.atualizar(pos_mouse)
        else:
            self.visual_eventos.atualizar(pos_mouse)

    def desenhar(
        self,
        surf: pygame.Surface,
        amostra_pa: list[tuple[int, int]],
        total_eventos: int,
        personalizado_ativo: bool,
    ):
        area = pygame.Rect(10, 88, self.largura - 20, self.altura - 98)
        pygame.draw.rect(surf, COR_PAINEL, area, border_radius=8)
        pygame.draw.rect(surf, COR_BORDA, area, 2, border_radius=8)

        subt = fonte(15).render(
            "Escolha entre montar com blocos visuais ou escrever Python diretamente.",
            True,
            (185, 220, 170),
        )
        surf.blit(subt, (18, 152))

        for btn in (
            self.btn_aba_pa,
            self.btn_aba_eventos,
            self.btn_modo_visual,
            self.btn_modo_codigo,
            self.btn_validar,
            self.btn_aplicar,
            self.btn_resetar,
        ):
            btn.desenhar(surf)

        modo_txt = fonte(14, True).render(
            f"Modo: {'Visual' if self.modo_ativo == 'visual' else 'Codigo'}",
            True,
            DOURADO,
        )
        surf.blit(modo_txt, (1090, 116))

        if self.modo_ativo == "codigo":
            self.editor_ativo.desenhar(surf)
            painel_dir = pygame.Rect(
                LAB_SNIPPET_X,
                LAB_CONTEUDO_Y,
                LAB_SNIPPET_W,
                LAB_CONTEUDO_H,
            )
            pygame.draw.rect(surf, (26, 56, 26), painel_dir, border_radius=8)
            pygame.draw.rect(surf, (70, 130, 70), painel_dir, 1, border_radius=8)
            t_blocos = fonte(18, True).render("Blocos guiados", True, DOURADO)
            surf.blit(t_blocos, (858, LAB_CONTEUDO_Y + 12))
            dica = (
                "Use os blocos ao lado para inserir trechos prontos no codigo.\n\n"
                "Depois voce pode ajustar livremente o Python do jeito que quiser."
            )
            renderizar_texto_multilinha(
                surf,
                dica,
                858,
                LAB_CONTEUDO_Y + 46,
                304,
                14,
                (210, 225, 205),
                espacamento=5,
            )
            for btn in self._botoes_bloco:
                btn.desenhar(surf)
        elif self.aba_ativa == "pa":
            self.visual_pa.desenhar(surf)
        else:
            self.visual_eventos.desenhar(surf)

        painel_inf = pygame.Rect(18, LAB_STATUS_Y, self.largura - 36, 96)
        pygame.draw.rect(surf, (20, 44, 22), painel_inf, border_radius=8)
        pygame.draw.rect(surf, (65, 120, 65), painel_inf, 1, border_radius=8)

        surf.blit(fonte(15, True).render("Status do laboratorio", True, DOURADO), (30, 646))
        renderizar_texto_multilinha(
            surf,
            self.status_texto,
            30,
            674,
            700,
            15,
            self.status_cor,
            espacamento=4,
        )

        surf.blit(fonte(15, True).render("Resumo ativo", True, DOURADO), (780, 646))
        badge = "Personalizado" if personalizado_ativo else "Padrao"
        badge_cor = (120, 220, 120) if personalizado_ativo else (180, 180, 140)
        surf.blit(fonte(14, True).render(f"Modo das regras: {badge}", True, badge_cor), (780, 672))
        amostra_txt = " | ".join(f"{d}:{pa}" for d, pa in amostra_pa[:6])
        amostra_txt2 = " | ".join(f"{d}:{pa}" for d, pa in amostra_pa[6:])
        surf.blit(fonte(14).render(f"PA 1-6  -> {amostra_txt}", True, CINZA_CLARO), (780, 694))
        surf.blit(fonte(14).render(f"PA 7-12 -> {amostra_txt2}", True, CINZA_CLARO), (780, 714))
        surf.blit(fonte(14).render(f"Eventos ativos: {total_eventos}", True, CINZA_CLARO), (1020, 672))
