"""Regras puras do monitoramento de fluxo de pessoas (sem OpenCV, sem modelo, sem relógio).

Recebem dados simples (id anônimo -> ponto do pé, por quadro) e devolvem contagens.
Por isso dá para testar com cenas de resposta conhecida.

`ponto_no_poligono`, `lado_da_linha` e `ContagemLinha` são os MESMOS do kit irmão
monitor-de-obra (monitor/regras.py), copiados sem mudança de comportamento:
atravessar para o lado direito de a->b é "entrada", cada id conta uma vez por sentido.

O que é novo aqui: ocupação por zona, tempo de permanência e mapa de calor.
Nenhuma regra sabe QUEM é a pessoa: só um número que vale enquanto ela está na imagem.
"""
from __future__ import annotations

from dataclasses import dataclass, field

Ponto = tuple[float, float]


def ponto_no_poligono(p: Ponto, poligono: list[Ponto]) -> bool:
    """Ray casting. Borda conta como dentro só por acaso numérico; use áreas com folga."""
    x, y = p
    dentro = False
    n = len(poligono)
    for i in range(n):
        x1, y1 = poligono[i]
        x2, y2 = poligono[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xi:
                dentro = not dentro
    return dentro


def lado_da_linha(p: Ponto, a: Ponto, b: Ponto) -> int:
    """+1 de um lado, -1 do outro, 0 em cima da linha."""
    v = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    return (v > 0) - (v < 0)


@dataclass
class Evento:
    tipo: str        # entrada | saida
    pessoa: int      # id anônimo do rastreio
    quadro: int
    local: str = ""

    def to_dict(self) -> dict:
        return {"tipo": self.tipo, "pessoa": self.pessoa, "quadro": self.quadro, "local": self.local}


class ContagemLinha:
    """Conta travessias de uma linha (entrada/saída). Cada id conta uma vez por sentido."""

    def __init__(self, a: Ponto, b: Ponto, nome: str = "porta"):
        self.a, self.b, self.nome = a, b, nome
        self.ultimo_lado: dict[int, int] = {}
        self.entradas: set[int] = set()
        self.saidas: set[int] = set()

    def quadro(self, i: int, pessoas: dict[int, Ponto]) -> list[Evento]:
        out = []
        for pid, c in pessoas.items():
            lado = lado_da_linha(c, self.a, self.b)
            if lado == 0:
                continue
            antes = self.ultimo_lado.get(pid)
            self.ultimo_lado[pid] = lado
            if antes is None or antes == lado:
                continue
            if lado > 0 and pid not in self.entradas:
                self.entradas.add(pid)
                out.append(Evento("entrada", pid, i, self.nome))
            elif lado < 0 and pid not in self.saidas:
                self.saidas.add(pid)
                out.append(Evento("saida", pid, i, self.nome))
        return out

    @property
    def saldo(self) -> int:
        """Entradas menos saídas: quantos ficaram do lado de dentro (estimativa)."""
        return len(self.entradas) - len(self.saidas)


@dataclass
class Zona:
    """Ocupação de um polígono quadro a quadro e tempo de permanência por id.

    - `agora`: quantos estão dentro neste quadro.
    - `pico` e `quadro_pico`: o máximo e quando foi.
    - `permanencia[id]`: quadros que aquele id passou dentro (somando idas e voltas).
    - Uma visita só conta se durar pelo menos `min_quadros` (passou de raspão não é visita).
    """
    nome: str
    poligono: list[Ponto]
    min_quadros: int = 1
    agora: int = 0
    pico: int = 0
    quadro_pico: int = -1
    soma_ocupacao: int = 0
    quadros: int = 0
    permanencia: dict[int, int] = field(default_factory=dict)

    def quadro(self, i: int, pessoas: dict[int, Ponto]) -> int:
        dentro = [pid for pid, c in pessoas.items() if ponto_no_poligono(c, self.poligono)]
        for pid in dentro:
            self.permanencia[pid] = self.permanencia.get(pid, 0) + 1
        self.agora = len(dentro)
        self.quadros += 1
        self.soma_ocupacao += self.agora
        if self.agora > self.pico:
            self.pico, self.quadro_pico = self.agora, i
        return self.agora

    def visitas(self) -> dict[int, int]:
        return {pid: q for pid, q in self.permanencia.items() if q >= self.min_quadros}

    def resumo(self, fps: float) -> dict:
        v = self.visitas()
        segs = sorted(round(q / fps, 1) for q in v.values())
        return {
            "zona": self.nome,
            "visitas": len(v),
            "pico": self.pico,
            "segundo_pico": round(self.quadro_pico / fps, 1) if self.quadro_pico >= 0 else None,
            "ocupacao_media": round(self.soma_ocupacao / self.quadros, 2) if self.quadros else 0.0,
            "permanencia_media_s": round(sum(segs) / len(segs), 1) if segs else 0.0,
            "permanencia_max_s": segs[-1] if segs else 0.0,
            "permanencias_s": segs,
        }


class MapaCalor:
    """Grade `colunas x linhas` sobre a imagem; cada quadro soma 1 onde há um pé de pessoa.

    Guarda só números por célula. Nenhuma imagem de pessoa entra no mapa.
    """

    def __init__(self, largura: int, altura: int, colunas: int = 32, linhas: int = 18):
        self.w, self.h, self.cols, self.rows = largura, altura, colunas, linhas
        self.grade = [[0] * colunas for _ in range(linhas)]

    def celula(self, p: Ponto) -> tuple[int, int] | None:
        x, y = p
        if not (0 <= x < self.w and 0 <= y < self.h):
            return None
        return int(y * self.rows / self.h), int(x * self.cols / self.w)

    def quadro(self, pessoas: dict[int, Ponto]) -> None:
        for c in pessoas.values():
            rc = self.celula(c)
            if rc:
                self.grade[rc[0]][rc[1]] += 1

    def mais_quente(self) -> tuple[int, int, int]:
        """(linha, coluna, valor) da célula mais visitada."""
        return max(((r, c, v) for r, row in enumerate(self.grade) for c, v in enumerate(row)), key=lambda t: t[2])
