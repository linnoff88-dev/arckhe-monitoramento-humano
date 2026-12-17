"""Testes com cenas de resposta conhecida. Rodar: .venv/bin/python -m pytest -q"""
import csv
import json
from pathlib import Path

from fluxo.cli import rodar
from fluxo.regras import ContagemLinha, MapaCalor, Zona, ponto_no_poligono
from fluxo.sintetico import gravar
from fluxo.visao import Rastreador

QUAD = [(0, 0), (10, 0), (10, 10), (0, 10)]
CFG = Path(__file__).parent.parent / "config" / "sintetico.json"


def test_ponto_no_poligono():
    assert ponto_no_poligono((5, 5), QUAD)
    assert not ponto_no_poligono((15, 5), QUAD)


def test_linha_6_entram_3_saem():
    c = ContagemLinha((0, 100), (0, 0))  # x > 0 = dentro
    for pid in range(1, 7):                # 6 entram
        c.quadro(0, {pid: (-5, 50)})
        c.quadro(1, {pid: (5, 50)})
    for pid in range(1, 4):                # 3 deles saem
        c.quadro(2, {pid: (-5, 50)})
    assert (len(c.entradas), len(c.saidas), c.saldo) == (6, 3, 3)


def test_linha_vai_e_volta_conta_uma_vez_por_sentido():
    c = ContagemLinha((0, 10), (0, 0))
    ev = []
    for i, x in enumerate([-5, 5, -5, 5, -5]):
        ev += c.quadro(i, {7: (x, 5)})
    assert [e.tipo for e in ev] == ["entrada", "saida"]


def test_zona_ocupacao_pico_e_permanencia():
    z = Zona("caixa", QUAD, min_quadros=3)
    for i in range(10):                              # id 1 fica 10 quadros
        pessoas = {1: (5, 5)}
        if 4 <= i < 6:                               # id 2 fica 2 quadros: de raspão, não é visita
            pessoas[2] = (6, 6)
        z.quadro(i, pessoas)
    r = z.resumo(fps=10)
    assert (z.pico, z.quadro_pico) == (2, 4)
    assert r["visitas"] == 1 and r["permanencia_max_s"] == 1.0
    assert r["ocupacao_media"] == 1.2


def test_zona_soma_idas_e_voltas():
    z = Zona("z", QUAD)
    for i, p in enumerate([(5, 5), (50, 50), (5, 5), (5, 5)]):
        z.quadro(i, {1: p})
    assert z.permanencia[1] == 3


def test_mapa_de_calor_acumula_onde_o_pe_pisa():
    m = MapaCalor(100, 100, colunas=10, linhas=10)
    for _ in range(5):
        m.quadro({1: (55, 25), 2: (5, 95)})
    m.quadro({3: (500, 500)})                        # fora da imagem: ignora
    assert m.grade[2][5] == 5 and m.grade[9][0] == 5
    assert sum(map(sum, m.grade)) == 10
    assert m.mais_quente()[2] == 5


def test_rastreador_mantem_id_anonimo():
    r = Rastreador(raio=30)
    ids = [list(r.atualiza([(10 + 5 * i, 10)]))[0] for i in range(10)]
    assert set(ids) == {1}


def test_cena_sintetica_ponta_a_ponta(tmp_path):
    v = gravar(str(tmp_path / "c.mp4"))
    res = rodar(v, json.loads(CFG.read_text()), tmp_path / "s")
    assert res["totais"] == {"entradas": 6, "saidas": 3, "saldo": 3}
    z = res["zonas"][0]
    assert (z["visitas"], z["pico"]) == (1, 1)
    assert abs(z["permanencia_max_s"] - 3.6) <= 0.3    # 54 quadros a 15 fps
    for f in ("relatorio.html", "calor.png", "eventos.csv", "zonas.csv", "calor.csv", "resumo.json"):
        assert (tmp_path / "s" / f).exists()
    linhas = list(csv.reader(open(tmp_path / "s" / "eventos.csv")))
    assert len(linhas) == 1 + 9
    assert not list((tmp_path / "s").glob("*.jpg"))      # nenhuma foto guardada
