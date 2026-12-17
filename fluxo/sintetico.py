"""Cena SINTÉTICA ROTULADA (câmera fixa vista de cima, entrada de uma loja), com resposta conhecida.

Não é vídeo real: retângulos se movendo sobre um piso desenhado. Serve para testar o
kit inteiro e para a demonstração. Ninguém real aparece.

Resposta esperada (config/sintetico.json):
- 6 entradas e 3 saídas pela linha da porta (x = 480; para a direita = entrar)
- zona "vitrine": 1 visita, de 3,6 s (54 quadros a 15 fps), pico de 1 pessoa
"""
from __future__ import annotations

import cv2
import numpy as np

W, H, FPS = 960, 540, 15
ROTULO = "SIMULACAO - cena sintetica"

# cada pessoa: lista de (quadro, x, y); entre dois pontos anda em linha reta; some depois do último
PESSOAS = [
    [(10, 380, 420), (60, 600, 420)],                         # entra
    [(40, 380, 250), (90, 580, 250)],                         # entra
    [(100, 380, 380), (140, 740, 380), (185, 740, 380)],      # entra e para na vitrine
    [(150, 620, 190), (200, 360, 190)],                       # sai
    [(205, 380, 300), (255, 600, 300)],                       # entra
    [(260, 380, 450), (310, 600, 450)],                       # entra
    [(320, 380, 250), (370, 620, 250)],                       # entra
    [(380, 620, 420), (430, 360, 420)],                       # sai
    [(440, 620, 300), (490, 360, 300)],                       # sai
]
N_QUADROS = 505


def fundo() -> np.ndarray:
    img = np.full((H, W, 3), (62, 66, 72), np.uint8)
    rng = np.random.default_rng(7)
    img += rng.integers(0, 10, img.shape, dtype=np.uint8)
    cv2.rectangle(img, (0, 0), (470, H), (52, 56, 60), -1)              # calçada
    cv2.rectangle(img, (660, 320), (860, 470), (78, 84, 96), -1)        # piso da vitrine
    cv2.rectangle(img, (880, 40), (950, 500), (90, 96, 110), -1)        # prateleira
    cv2.line(img, (480, 0), (480, H), (60, 200, 230), 2)                # soleira da porta
    return img


def posicao(pontos, t: int):
    if t < pontos[0][0] or t > pontos[-1][0]:
        return None
    for (t0, x0, y0), (t1, x1, y1) in zip(pontos, pontos[1:]):
        if t0 <= t <= t1:
            f = (t - t0) / max(1, t1 - t0)
            return int(x0 + (x1 - x0) * f), int(y0 + (y1 - y0) * f)
    return pontos[-1][1], pontos[-1][2]


def quadros(n: int = N_QUADROS):
    base = fundo()
    for t in range(n):
        img = base.copy()
        for p in PESSOAS:
            c = posicao(p, t)
            if c:
                cv2.rectangle(img, (c[0] - 14, c[1] - 40), (c[0] + 14, c[1]), (40, 200, 255), -1)
        yield img


def gravar(caminho: str, n: int = N_QUADROS) -> str:
    vw = cv2.VideoWriter(caminho, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
    for q in quadros(n):
        vw.write(q)
    vw.release()
    return caminho
