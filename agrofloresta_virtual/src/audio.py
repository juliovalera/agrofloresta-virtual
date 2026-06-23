# -*- coding: utf-8 -*-
"""
Sistema simples de audio procedural para o jogo.

Os efeitos sonoros sao gerados por codigo em tempo de execucao para evitar
dependencia de arquivos externos na distribuicao do projeto.
"""

from __future__ import annotations

import io
import math
import random
import wave
from array import array

import pygame

SAMPLE_RATE = 22050
_AUDIO_PADRAO = None


def definir_audio_padrao(audio) -> None:
    """Registra o gerenciador global usado por componentes de UI."""
    global _AUDIO_PADRAO
    _AUDIO_PADRAO = audio


def tocar_click_ui() -> None:
    """Toca o clique padrao da interface, se houver audio ativo."""
    if _AUDIO_PADRAO:
        _AUDIO_PADRAO.tocar("click")


def _clamp(valor: float) -> float:
    return max(-1.0, min(1.0, valor))


def _silencio(duracao: float) -> list[float]:
    return [0.0] * max(1, int(SAMPLE_RATE * duracao))


def _tom(
    freq: float | tuple[float, float],
    duracao: float,
    volume: float = 0.35,
    forma: str = "sine",
    decay: float = 2.2,
    vibrato: float = 0.0,
) -> list[float]:
    """Gera um tom curto com envelope simples."""
    total = max(1, int(SAMPLE_RATE * duracao))
    ataque = max(1, int(total * 0.10))
    release = max(1, int(total * 0.22))
    amostras: list[float] = []

    for i in range(total):
        t = i / SAMPLE_RATE
        if isinstance(freq, tuple):
            f_atual = freq[0] + (freq[1] - freq[0]) * (i / max(1, total - 1))
        else:
            f_atual = freq

        if vibrato:
            f_atual *= 1.0 + vibrato * math.sin(2.0 * math.pi * 5.0 * t)

        phase = 2.0 * math.pi * f_atual * t
        if forma == "square":
            base = 1.0 if math.sin(phase) >= 0 else -1.0
        elif forma == "triangle":
            ciclo = (f_atual * t) % 1.0
            base = 4.0 * abs(ciclo - 0.5) - 1.0
        else:
            base = math.sin(phase)

        env = 1.0
        if i < ataque:
            env *= i / ataque
        if i > total - release:
            env *= max(0.0, (total - i) / release)
        env *= math.exp(-decay * t / max(duracao, 0.001))
        amostras.append(base * volume * env)

    return amostras


def _ruido(
    duracao: float,
    volume: float = 0.18,
    decay: float = 3.2,
    seed: int = 0,
) -> list[float]:
    """Gera um ruido curto para sons percussivos."""
    total = max(1, int(SAMPLE_RATE * duracao))
    ataque = max(1, int(total * 0.06))
    release = max(1, int(total * 0.28))
    rng = random.Random(seed)
    amostras: list[float] = []

    for i in range(total):
        t = i / SAMPLE_RATE
        env = 1.0
        if i < ataque:
            env *= i / ataque
        if i > total - release:
            env *= max(0.0, (total - i) / release)
        env *= math.exp(-decay * t / max(duracao, 0.001))
        amostras.append(rng.uniform(-1.0, 1.0) * volume * env)

    return amostras


def _misturar(*camadas: list[float]) -> list[float]:
    """Soma varias camadas e limita o volume final."""
    total = max((len(c) for c in camadas), default=0)
    saida = [0.0] * total
    for camada in camadas:
        for i, amostra in enumerate(camada):
            saida[i] += amostra
    return [_clamp(v) for v in saida]


def _sequencia(partes: list[list[float]], pausa: float = 0.012) -> list[float]:
    """Concatena segmentos de audio com pequenas pausas."""
    gap = _silencio(pausa)
    saida: list[float] = []
    for idx, parte in enumerate(partes):
        saida.extend(parte)
        if idx < len(partes) - 1 and pausa > 0:
            saida.extend(gap)
    return saida


def _para_sound(amostras: list[float]) -> pygame.mixer.Sound:
    """Converte a lista de amostras em um Sound do pygame."""
    pcm = array("h", (int(_clamp(v) * 32767) for v in amostras))
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(pcm.tobytes())
    buffer.seek(0)
    return pygame.mixer.Sound(file=buffer)


def _som_click() -> pygame.mixer.Sound:
    return _para_sound(_misturar(
        _tom((1200, 820), 0.045, 0.16, "square", decay=3.6),
        _tom(1800, 0.025, 0.05, "sine", decay=5.0),
    ))


def _som_toggle_on() -> pygame.mixer.Sound:
    return _para_sound(_sequencia([
        _misturar(_tom(700, 0.035, 0.14, "triangle"), _ruido(0.02, 0.02, seed=11)),
        _tom(980, 0.06, 0.16, "sine", decay=1.8),
    ], pausa=0.01))


def _som_dado() -> pygame.mixer.Sound:
    notas = [
        _misturar(_tom(320, 0.028, 0.16, "triangle"), _ruido(0.018, 0.04, seed=21)),
        _misturar(_tom(430, 0.028, 0.16, "triangle"), _ruido(0.018, 0.04, seed=22)),
        _misturar(_tom(380, 0.028, 0.16, "triangle"), _ruido(0.018, 0.04, seed=23)),
        _misturar(_tom(510, 0.028, 0.16, "triangle"), _ruido(0.018, 0.04, seed=24)),
        _misturar(_tom(460, 0.028, 0.16, "triangle"), _ruido(0.018, 0.04, seed=25)),
        _misturar(_tom(620, 0.04, 0.18, "triangle"), _ruido(0.022, 0.05, seed=26)),
    ]
    return _para_sound(_sequencia(notas, pausa=0.008))


def _som_avanco() -> pygame.mixer.Sound:
    return _para_sound(_misturar(
        _tom((430, 520), 0.08, 0.18, "triangle", decay=2.8),
        _tom(680, 0.05, 0.05, "sine", decay=4.0),
    ))


def _som_positivo() -> pygame.mixer.Sound:
    return _para_sound(_sequencia([
        _misturar(_tom(520, 0.05, 0.16, "sine"), _tom(780, 0.05, 0.05, "sine")),
        _misturar(_tom(660, 0.08, 0.18, "sine"), _tom(990, 0.07, 0.06, "sine")),
    ], pausa=0.01))


def _som_negativo() -> pygame.mixer.Sound:
    return _para_sound(_sequencia([
        _misturar(_tom(340, 0.05, 0.18, "square", decay=3.5), _ruido(0.03, 0.03, seed=31)),
        _misturar(_tom((280, 210), 0.1, 0.20, "triangle", decay=2.6), _ruido(0.04, 0.03, seed=32)),
    ], pausa=0.008))


def _som_evento() -> pygame.mixer.Sound:
    return _para_sound(_misturar(
        _tom(540, 0.18, 0.12, "sine", decay=1.2, vibrato=0.01),
        _tom(810, 0.16, 0.08, "sine", decay=1.4),
        _tom(1080, 0.12, 0.05, "sine", decay=1.8),
    ))


def _som_desafio() -> pygame.mixer.Sound:
    return _para_sound(_sequencia([
        _tom(420, 0.04, 0.16, "square", decay=4.0),
        _tom(640, 0.04, 0.16, "square", decay=4.0),
        _tom(860, 0.07, 0.18, "square", decay=3.2),
    ], pausa=0.012))


def _som_correto() -> pygame.mixer.Sound:
    return _para_sound(_sequencia([
        _tom(660, 0.05, 0.16, "sine", decay=2.0),
        _tom(880, 0.06, 0.18, "sine", decay=1.8),
        _misturar(_tom(1100, 0.09, 0.18, "sine", decay=1.5), _tom(550, 0.09, 0.04, "sine")),
    ], pausa=0.01))


def _som_errado() -> pygame.mixer.Sound:
    return _para_sound(_sequencia([
        _tom(520, 0.05, 0.16, "triangle", decay=2.2),
        _tom(390, 0.07, 0.18, "triangle", decay=2.0),
        _misturar(_tom(260, 0.11, 0.22, "square", decay=2.4), _ruido(0.04, 0.02, seed=41)),
    ], pausa=0.01))


def _som_fim_turno() -> pygame.mixer.Sound:
    return _para_sound(_misturar(
        _tom(460, 0.05, 0.12, "triangle", decay=3.0),
        _tom((360, 300), 0.08, 0.09, "sine", decay=2.8),
    ))


def _som_vitoria() -> pygame.mixer.Sound:
    return _para_sound(_sequencia([
        _misturar(_tom(523, 0.07, 0.18, "sine"), _tom(784, 0.07, 0.04, "sine")),
        _misturar(_tom(659, 0.07, 0.18, "sine"), _tom(988, 0.07, 0.04, "sine")),
        _misturar(_tom(784, 0.09, 0.18, "sine"), _tom(1176, 0.08, 0.05, "sine")),
        _misturar(_tom(1047, 0.18, 0.22, "sine", decay=1.2), _tom(1318, 0.16, 0.06, "sine")),
    ], pausa=0.012))


def _som_derrota() -> pygame.mixer.Sound:
    return _para_sound(_sequencia([
        _misturar(_tom((392, 360), 0.08, 0.16, "triangle", decay=2.0), _ruido(0.03, 0.02, seed=51)),
        _tom((330, 290), 0.1, 0.18, "triangle", decay=2.0),
        _misturar(_tom((262, 210), 0.18, 0.22, "triangle", decay=1.6), _ruido(0.05, 0.02, seed=52)),
    ], pausa=0.015))


class GerenciadorAudio:
    """Gerencia geracao, ativacao e reproducao de efeitos sonoros."""

    def __init__(self):
        self.disponivel = pygame.mixer.get_init() is not None
        self.habilitado = self.disponivel
        self._sons: dict[str, pygame.mixer.Sound] = {}

        if self.disponivel:
            try:
                self._sons = {
                    "click": _som_click(),
                    "toggle_on": _som_toggle_on(),
                    "roll": _som_dado(),
                    "advance": _som_avanco(),
                    "positive": _som_positivo(),
                    "negative": _som_negativo(),
                    "event": _som_evento(),
                    "challenge": _som_desafio(),
                    "correct": _som_correto(),
                    "wrong": _som_errado(),
                    "turn_end": _som_fim_turno(),
                    "victory": _som_vitoria(),
                    "defeat": _som_derrota(),
                }
            except pygame.error:
                self.disponivel = False
                self.habilitado = False
                self._sons = {}

    @property
    def rotulo_botao(self) -> str:
        if not self.disponivel:
            return "Sem audio"
        return "Som: ON" if self.habilitado else "Som: OFF"

    @property
    def tooltip_botao(self) -> str:
        if not self.disponivel:
            return "Audio indisponivel neste computador"
        return "Liga ou desliga os efeitos sonoros"

    def alternar(self) -> bool:
        """Alterna entre audio ligado e desligado."""
        if not self.disponivel:
            return False

        if self.habilitado:
            self.habilitado = False
        else:
            self.habilitado = True
            self.tocar("toggle_on")
        return self.habilitado

    def tocar(self, nome: str) -> None:
        """Toca um efeito, se o audio estiver disponivel e habilitado."""
        if not (self.disponivel and self.habilitado):
            return
        som = self._sons.get(nome)
        if som:
            som.play()
