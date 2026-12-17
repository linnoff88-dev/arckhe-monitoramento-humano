"""Adaptador de detector de PESSOA (YOLO ou outro) — PRÓXIMO PASSO, DESLIGADO.

Hoje o kit vê MANCHAS EM MOVIMENTO (subtração de fundo). Ele não sabe se a mancha é
uma pessoa, um carrinho ou um cachorro, e junta duas pessoas coladas numa mancha só.
Um detector de pessoa resolve isso. Este arquivo define só o contrato para plugar
um modelo depois, sem mexer nas regras (fluxo/regras.py):

    det = MeuDetectorDePessoa(...)        # você implementa, com o modelo aprovado
    for i, quadro in enumerate(video):
        pes = [p.pe for p in det.detectar(quadro)]
        objs = rastreador.atualiza(pes)   # fluxo.visao.Rastreador (ou o do modelo)
        linha.quadro(i, objs); zona.quadro(i, objs); calor.quadro(objs)

Nada aqui instala, baixa, treina ou carrega modelo. Roteiro: yolo/ROTEIRO.md.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

LIGADO = False  # só vira True depois de aprovação explícita do modelo (ver ROTEIRO.md)


@dataclass
class Pessoa:
    pe: tuple[float, float]               # ponto do pé, em pixels (o que as regras usam)
    caixa: tuple[int, int, int, int]      # x, y, largura, altura
    confianca: float = 0.0                # sem rosto, sem nome, sem atributo


class DetectorDePessoa(Protocol):
    def detectar(self, quadro) -> list[Pessoa]: ...


class SemModelo:
    """Implementação nula: deixa explícito que não há detector de pessoa ligado."""

    def detectar(self, quadro) -> list[Pessoa]:
        raise RuntimeError("Detector de pessoa desligado. Precisa de modelo aprovado: veja yolo/ROTEIRO.md.")
