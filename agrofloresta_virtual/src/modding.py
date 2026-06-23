# -*- coding: utf-8 -*-
"""
Laboratorio interno de regras do jogo.

Permite personalizar:
- formula de calculo dos Pontos de Acao (PA)
- lista de eventos ambientais

As personalizacoes sao validadas antes de serem aplicadas e podem ser
restauradas para o padrao original a qualquer momento.
"""

from __future__ import annotations

import ast
import copy
import json
import pprint
import sys
from pathlib import Path

from .data import EVENTOS as EVENTOS_PADRAO


def _codigo_padrao_pa() -> str:
    return (
        "def calcular_pa(dado):\n"
        "    pontos = max(3, dado // 2)\n"
        "    return int(pontos)\n"
    )


def gerar_codigo_eventos(eventos: list[dict]) -> str:
    eventos_norm = copy.deepcopy(eventos)
    for i, evento in enumerate(eventos_norm, 1):
        evento["id"] = i
    eventos_txt = pprint.pformat(eventos_norm, sort_dicts=False, width=88)
    return f"EVENTOS = {eventos_txt}\n"


def novo_evento_template(tipo: str = "positivo") -> dict:
    cor = (80, 160, 80) if tipo == "positivo" else (205, 60, 30)
    efeito = {"sustentabilidade": 1} if tipo == "positivo" else {"sustentabilidade": -1}
    return {
        "id": 0,
        "tipo": tipo,
        "titulo": "Novo Evento",
        "descricao": "Descreva aqui o efeito ambiental.",
        "efeito": efeito,
        "mensagem_pedagogica": "Explique aqui a ideia pedagogica do evento.",
        "cor": cor,
    }


def _codigo_padrao_eventos() -> str:
    return gerar_codigo_eventos(EVENTOS_PADRAO)


DEFAULT_PA_CODE = _codigo_padrao_pa()
DEFAULT_EVENTOS_CODE = _codigo_padrao_eventos()

EFFECT_KEYS_ORDER = [
    "sustentabilidade",
    "agua",
    "sementes",
    "mudas",
    "materia_organica",
    "biodiversidade",
    "moedas",
    "pontos_acao_bonus",
    "praga",
]
ALLOWED_EFFECT_KEYS = set(EFFECT_KEYS_ORDER)

COLOR_PRESETS = [
    (80, 160, 80),
    (205, 60, 30),
    (45, 148, 215),
    (140, 52, 155),
    (235, 175, 30),
    (135, 88, 38),
    (50, 188, 105),
]

PA_SNIPPETS: list[tuple[str, str]] = [
    (
        "Modelo base",
        DEFAULT_PA_CODE,
    ),
    (
        "Passo inicial",
        "pontos = max(3, dado // 2)\n",
    ),
    (
        "Condicao",
        "if dado >= 10:\n"
        "    pontos += 1\n",
    ),
    (
        "Faixa final",
        "return int(max(3, min(8, pontos)))\n",
    ),
]

EVENT_SNIPPETS: list[tuple[str, str]] = [
    (
        "Evento novo",
        "    {\n"
        "        'id': 99,\n"
        "        'tipo': 'positivo',\n"
        "        'titulo': 'Novo Evento!',\n"
        "        'descricao': 'Descreva aqui o novo efeito.',\n"
        "        'efeito': {'sustentabilidade': 1},\n"
        "        'mensagem_pedagogica': 'Explique aqui a ideia pedagogica.',\n"
        "        'cor': (80, 160, 80),\n"
        "    },\n",
    ),
    (
        "Efeito agua +",
        "{'agua': 2}",
    ),
    (
        "Efeito sust. -",
        "{'sustentabilidade': -2}",
    ),
    (
        "Lista padrao",
        DEFAULT_EVENTOS_CODE,
    ),
]


def _base_persistencia() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[1]


ARQUIVO_REGRAS = _base_persistencia() / "regras_personalizadas.json"


def _erro_sintaxe_amigavel(exc: SyntaxError) -> str:
    linha = exc.lineno or 0
    coluna = exc.offset or 0
    detalhe = exc.msg or "erro de sintaxe"
    return f"Sintaxe invalida na linha {linha}, coluna {coluna}: {detalhe}."


def _validar_ast_pa(tree: ast.AST) -> tuple[bool, str]:
    proibidos = (
        ast.Import,
        ast.ImportFrom,
        ast.With,
        ast.AsyncWith,
        ast.Try,
        ast.Raise,
        ast.ClassDef,
        ast.Lambda,
        ast.Global,
        ast.Nonlocal,
        ast.Delete,
        ast.ListComp,
        ast.SetComp,
        ast.DictComp,
        ast.GeneratorExp,
        ast.Yield,
        ast.YieldFrom,
        ast.Await,
    )
    permitidas = {"max", "min", "int", "round", "abs"}

    encontrou_funcao = False
    for node in ast.walk(tree):
        if isinstance(node, proibidos):
            return False, (
                "Este editor aceita apenas funcoes simples, sem importacoes, "
                "classes, try/except ou compreensoes."
            )
        if isinstance(node, ast.FunctionDef):
            if node.name != "calcular_pa":
                return False, "A funcao deve se chamar exatamente calcular_pa."
            encontrou_funcao = True
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.func.id not in permitidas:
                return False, (
                    "A formula de PA pode chamar apenas: max, min, int, round e abs."
                )
        if isinstance(node, ast.Name) and node.id.startswith("__"):
            return False, "Nomes internos (__dunder__) nao sao permitidos."

    if not encontrou_funcao:
        return False, "Crie uma funcao chamada calcular_pa(dado)."

    return True, ""


def _executar_codigo_pa(codigo: str):
    escopo: dict = {}
    builtins = {"max": max, "min": min, "int": int, "round": round, "abs": abs}
    exec(codigo, {"__builtins__": builtins}, escopo)
    func = escopo.get("calcular_pa")
    if not callable(func):
        raise ValueError("Nenhuma funcao calcular_pa foi encontrada.")

    for dado_teste in range(1, 13):
        valor = func(dado_teste)
        if not isinstance(valor, (int, float)):
            raise ValueError("A funcao calcular_pa deve retornar um numero.")
        valor = int(valor)
        if valor < 0 or valor > 20:
            raise ValueError(
                "A funcao calcular_pa deve retornar um valor entre 0 e 20."
            )
    return func


def _validar_evento(evento: dict, indice: int) -> tuple[bool, str]:
    obrigatorios = {
        "id",
        "tipo",
        "titulo",
        "descricao",
        "efeito",
        "mensagem_pedagogica",
        "cor",
    }
    faltando = obrigatorios.difference(evento.keys())
    if faltando:
        return False, (
            f"Evento #{indice + 1}: faltam campos obrigatorios: "
            f"{', '.join(sorted(faltando))}."
        )

    if not isinstance(evento["id"], int):
        return False, f"Evento #{indice + 1}: o campo 'id' deve ser inteiro."
    if evento["tipo"] not in {"positivo", "negativo"}:
        return False, (
            f"Evento #{indice + 1}: 'tipo' deve ser 'positivo' ou 'negativo'."
        )

    for chave in ("titulo", "descricao", "mensagem_pedagogica"):
        if not isinstance(evento[chave], str) or not evento[chave].strip():
            return False, (
                f"Evento #{indice + 1}: o campo '{chave}' precisa ser um texto."
            )

    efeito = evento["efeito"]
    if not isinstance(efeito, dict) or not efeito:
        return False, f"Evento #{indice + 1}: 'efeito' deve ser um dicionario."
    for chave, valor in efeito.items():
        if chave not in ALLOWED_EFFECT_KEYS:
            return False, (
                f"Evento #{indice + 1}: efeito '{chave}' nao e reconhecido."
            )
        if chave == "praga":
            if not isinstance(valor, bool):
                return False, (
                    f"Evento #{indice + 1}: 'praga' deve ser True ou False."
                )
        elif not isinstance(valor, int):
            return False, (
                f"Evento #{indice + 1}: o efeito '{chave}' deve ser inteiro."
            )

    cor = evento["cor"]
    if not isinstance(cor, (list, tuple)) or len(cor) != 3:
        return False, (
            f"Evento #{indice + 1}: 'cor' deve ter 3 numeros RGB."
        )
    for comp in cor:
        if not isinstance(comp, int) or comp < 0 or comp > 255:
            return False, (
                f"Evento #{indice + 1}: a cor precisa usar inteiros entre 0 e 255."
            )

    return True, ""


class GerenciadorRegras:
    def __init__(self):
        self.codigo_pa_padrao = DEFAULT_PA_CODE
        self.codigo_eventos_padrao = DEFAULT_EVENTOS_CODE
        self.codigo_pa = DEFAULT_PA_CODE
        self.codigo_eventos = DEFAULT_EVENTOS_CODE
        self._calcular_pa = _executar_codigo_pa(DEFAULT_PA_CODE)
        self._eventos = copy.deepcopy(EVENTOS_PADRAO)
        self.status_inicial = "Regras padrao carregadas."
        self._carregar_personalizacao()

    def _carregar_personalizacao(self):
        if not ARQUIVO_REGRAS.exists():
            return
        try:
            dados = json.loads(ARQUIVO_REGRAS.read_text(encoding="utf-8"))
            codigo_pa = dados.get("pa_code", DEFAULT_PA_CODE)
            codigo_eventos = dados.get("eventos_code", DEFAULT_EVENTOS_CODE)
            ok, msg = self.aplicar(codigo_pa, codigo_eventos, persistir=False)
            if ok:
                self.status_inicial = "Regras personalizadas carregadas com sucesso."
            else:
                self.status_inicial = (
                    "Nao foi possivel carregar as regras salvas. O jogo voltou ao padrao."
                )
        except Exception:
            self.status_inicial = (
                "Arquivo de personalizacao encontrado, mas estava invalido. O jogo voltou ao padrao."
            )

    def salvar(self):
        dados = {
            "pa_code": self.codigo_pa,
            "eventos_code": self.codigo_eventos,
        }
        ARQUIVO_REGRAS.write_text(
            json.dumps(dados, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def validar_pa(self, codigo: str) -> tuple[bool, str, object | None]:
        try:
            tree = ast.parse(codigo, mode="exec")
        except SyntaxError as exc:
            return False, _erro_sintaxe_amigavel(exc), None

        ok_ast, msg_ast = _validar_ast_pa(tree)
        if not ok_ast:
            return False, msg_ast, None

        try:
            func = _executar_codigo_pa(codigo)
        except Exception as exc:
            return False, f"Erro ao executar a funcao calcular_pa: {exc}", None

        return True, "Formula de PA validada com sucesso.", func

    def validar_eventos(self, codigo: str) -> tuple[bool, str, list[dict] | None]:
        try:
            tree = ast.parse(codigo, mode="exec")
        except SyntaxError as exc:
            return False, _erro_sintaxe_amigavel(exc), None

        if not tree.body:
            return False, "Informe um codigo Python que defina a lista EVENTOS.", None
        if len(tree.body) != 1:
            return False, (
                "Na aba de eventos use apenas uma atribuicao: EVENTOS = [ ... ]."
            ), None

        stmt = tree.body[0]
        if not isinstance(stmt, ast.Assign):
            return False, (
                "Use o formato EVENTOS = [ ... ] para editar os eventos ambientais."
            ), None

        nomes = [
            target.id
            for target in stmt.targets
            if isinstance(target, ast.Name)
        ]
        if nomes != ["EVENTOS"]:
            return False, (
                "A primeira atribuicao precisa ser exatamente EVENTOS = [ ... ]."
            ), None

        try:
            eventos = ast.literal_eval(stmt.value)
        except Exception:
            return False, (
                "A lista de eventos deve usar apenas estruturas literais "
                "(listas, dicionarios, strings, numeros e tuplas)."
            ), None

        if not isinstance(eventos, list) or not eventos:
            return False, "EVENTOS precisa ser uma lista com pelo menos 1 evento.", None

        ids = set()
        for i, evento in enumerate(eventos):
            if not isinstance(evento, dict):
                return False, f"Evento #{i + 1}: cada item da lista deve ser um dicionario.", None
            ok_evt, msg_evt = _validar_evento(evento, i)
            if not ok_evt:
                return False, msg_evt, None
            if evento["id"] in ids:
                return False, f"Evento #{i + 1}: o id {evento['id']} esta repetido.", None
            ids.add(evento["id"])

        return True, f"{len(eventos)} eventos validados com sucesso.", eventos

    def aplicar(
        self,
        codigo_pa: str,
        codigo_eventos: str,
        persistir: bool = True,
    ) -> tuple[bool, str]:
        ok_pa, msg_pa, func = self.validar_pa(codigo_pa)
        if not ok_pa:
            return False, msg_pa

        ok_evt, msg_evt, eventos = self.validar_eventos(codigo_eventos)
        if not ok_evt:
            return False, msg_evt

        self.codigo_pa = codigo_pa
        self.codigo_eventos = codigo_eventos
        self._calcular_pa = func
        self._eventos = copy.deepcopy(eventos)

        if persistir:
            self.salvar()

        return True, f"{msg_pa} {msg_evt}"

    def resetar(self):
        self.codigo_pa = self.codigo_pa_padrao
        self.codigo_eventos = self.codigo_eventos_padrao
        self._calcular_pa = _executar_codigo_pa(self.codigo_pa_padrao)
        self._eventos = copy.deepcopy(EVENTOS_PADRAO)
        if ARQUIVO_REGRAS.exists():
            ARQUIVO_REGRAS.unlink()

    def calcular_pa(self, dado: int) -> int:
        valor = self._calcular_pa(dado)
        return int(valor)

    def eventos_ativos(self) -> list[dict]:
        return copy.deepcopy(self._eventos)

    def amostra_pa(self) -> list[tuple[int, int]]:
        return [(dado, self.calcular_pa(dado)) for dado in range(1, 13)]


REGRAS_PERSONALIZADAS = GerenciadorRegras()
