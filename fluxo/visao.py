"""Parte de visão: câmera fixa -> manchas em movimento com id anônimo (sem modelo de IA).

`Rastreador` e `Detector` são os mesmos do kit irmão monitor-de-obra (monitor/visao.py):
subtração de fundo (MOG2 do OpenCV) e rastreador de centróides simples.
Não sabe O QUE é a mancha (pessoa, carrinho, cachorro): só que algo se mexe ali.
Para saber "é uma pessoa" é preciso modelo; veja yolo/adaptador.py (desligado).
O id é um número que vale só enquanto a mancha está na imagem: não identifica ninguém.
"""
from __future__ import annotations

import math

import cv2
import numpy as np


class Rastreador:
    """Associa cada blob ao id mais próximo do quadro anterior (distância máxima `raio`)."""

    def __init__(self, raio: float = 60.0, some_apos: int = 15):
        self.raio, self.some_apos = raio, some_apos
        self.prox_id = 1
        self.objs: dict[int, tuple[float, float]] = {}
        self.sumido: dict[int, int] = {}

    def atualiza(self, centros: list[tuple[float, float]]) -> dict[int, tuple[float, float]]:
        livres = dict(self.objs)
        visto: dict[int, tuple[float, float]] = {}
        for c in centros:
            melhor, dmin = None, self.raio
            for oid, p in livres.items():
                d = math.dist(c, p)
                if d < dmin:
                    melhor, dmin = oid, d
            if melhor is None:
                melhor = self.prox_id
                self.prox_id += 1
            else:
                livres.pop(melhor)
            visto[melhor] = c
        for oid in livres:
            self.sumido[oid] = self.sumido.get(oid, 0) + 1
        for oid in [o for o, k in self.sumido.items() if k > self.some_apos]:
            self.objs.pop(oid, None)
            self.sumido.pop(oid, None)
        for oid, c in visto.items():
            self.objs[oid] = c
            self.sumido.pop(oid, None)
        return visto


class Detector:
    def __init__(self, area_min: int = 400, aprendizado: int = 120, taxa: float = -1):
        self.fundo = cv2.createBackgroundSubtractorMOG2(history=aprendizado, varThreshold=32, detectShadows=False)
        self.area_min = area_min
        self.taxa = taxa  # -1 = automático; baixo (ex. 0.0005) = objeto parado demora a virar fundo
        self.n = 0
        self.k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))

    def blobs(self, quadro: np.ndarray) -> list[tuple[tuple[float, float], tuple[int, int, int, int]]]:
        self.n += 1
        m = self.fundo.apply(quadro, learningRate=-1 if self.n < 30 else self.taxa)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, self.k)
        m = cv2.dilate(m, self.k, iterations=2)
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        out = []
        for c in cs:
            if cv2.contourArea(c) < self.area_min:
                continue
            x, y, w, h = cv2.boundingRect(c)
            out.append(((x + w / 2, y + h), (x, y, w, h)))  # centro = pé do objeto
        return out


def fundo_vazio(detector: Detector):
    """Imagem do fundo aprendido (a cena sem quem passa). Base do mapa de calor."""
    return detector.fundo.getBackgroundImage()


class Rastros:
    """Últimos `n` pontos de cada id, para desenhar o rastro. Só para o vídeo anotado."""

    def __init__(self, n: int = 40):
        self.n = n
        self.pontos: dict[int, list[tuple[int, int]]] = {}

    def atualiza(self, objs: dict[int, tuple[float, float]]) -> None:
        for oid, c in objs.items():
            p = self.pontos.setdefault(oid, [])
            p.append((int(c[0]), int(c[1])))
            del p[:-self.n]
        for oid in [o for o in self.pontos if o not in objs]:
            self.pontos.pop(oid)
