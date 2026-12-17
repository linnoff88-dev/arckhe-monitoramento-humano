"""Linha de comando.

  python -m fluxo.cli demo                                   # cena sintética rotulada + relatório
  python -m fluxo.cli rodar VIDEO --config X.json [--saida pasta] [--anotado]

Saída: resumo.json, eventos.csv, zonas.csv, calor.csv, calor.png (sobre o fundo vazio),
relatorio.html e, com --anotado, anotado.mp4 (caixas, ids, rastros, linha, zonas).
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import cv2
import numpy as np

from .regras import ContagemLinha, MapaCalor, Zona
from .relatorio import escrever_csv, escrever_relatorio
from .visao import Detector, Rastreador, Rastros, fundo_vazio

AMARELO = (21, 204, 250)


def desenhar(img, cfg, linhas, zonas, objs, caixas, rastros):
    for l in linhas:
        cv2.line(img, tuple(map(int, l.a)), tuple(map(int, l.b)), AMARELO, 2)
        cv2.putText(img, f"entraram {len(l.entradas)}  sairam {len(l.saidas)}", (12, 28),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.75, AMARELO, 2)
    for k, z in enumerate(zonas):
        cv2.polylines(img, [np.array(z.poligono, np.int32)], True, (255, 160, 60), 2)
        cv2.putText(img, f"{z.nome}: {z.agora} agora", (12, 58 + 26 * k), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 160, 60), 2)
    for oid, pts in rastros.pontos.items():
        if len(pts) > 1:
            cv2.polylines(img, [np.array(pts, np.int32)], False, (200, 200, 200), 1)
    for (x, y, w, h) in caixas:
        cv2.rectangle(img, (x, y), (x + w, y + h), (255, 255, 255), 1)
    for oid, c in objs.items():
        cv2.putText(img, f"#{oid}", (int(c[0]) + 6, int(c[1]) - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    if cfg.get("rotulo"):
        cv2.putText(img, cfg["rotulo"], (12, img.shape[0] - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (230, 230, 230), 2)


def imagem_calor(calor: MapaCalor, fundo) -> np.ndarray:
    g = np.array(calor.grade, np.float32)
    if g.max() > 0:
        g = np.sqrt(g / g.max())  # raiz: caminho de passagem aparece, não só onde alguém parou
    m = cv2.resize((g * 255).astype(np.uint8), (calor.w, calor.h), interpolation=cv2.INTER_CUBIC)
    m = cv2.GaussianBlur(m, (0, 0), 10)
    m = cv2.normalize(m, None, 0, 255, cv2.NORM_MINMAX)
    cor = cv2.applyColorMap(m, cv2.COLORMAP_INFERNO)
    alfa = (m.astype(np.float32) / 255.0)[..., None] * 0.85
    base = fundo if fundo is not None else np.zeros_like(cor)
    return (base * (1 - alfa) + cor * alfa).astype(np.uint8)


def rodar(video: str, cfg: dict, saida: Path, anotado: bool = False) -> dict:
    saida.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(video)
    if not cap.isOpened():
        raise SystemExit(f"não abriu o vídeo: {video}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 15
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    det = Detector(cfg.get("area_min", 400), cfg.get("aprendizado", 120), cfg.get("taxa_aprendizado", -1))
    rast = Rastreador(cfg.get("raio", 60))
    rastros = Rastros()
    linhas = [ContagemLinha(tuple(l["a"]), tuple(l["b"]), l.get("nome", "porta")) for l in cfg.get("linhas", [])]
    zonas = [Zona(z["nome"], [tuple(p) for p in z["poligono"]], z.get("min_quadros", 1)) for z in cfg.get("zonas", [])]
    calor = MapaCalor(w, h, cfg.get("calor_colunas", 32), cfg.get("calor_linhas", 18))
    ignora = cfg.get("ignorar_primeiros", 20)  # o fundo ainda está aprendendo
    eventos, vw, i = [], None, 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        bl = det.blobs(img)
        objs = rast.atualiza([c for c, _ in bl]) if i >= ignora else {}
        for l in linhas:
            eventos += l.quadro(i, objs)
        for z in zonas:
            z.quadro(i, objs)
        calor.quadro(objs)
        rastros.atualiza(objs)
        if anotado:
            if vw is None:
                vw = cv2.VideoWriter(str(saida / "anotado.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
            desenhar(img, cfg, linhas, zonas, objs, [b for _, b in bl], rastros)
            vw.write(img)
        i += 1
    cap.release()
    if vw:
        vw.release()
    cv2.imwrite(str(saida / "calor.png"), imagem_calor(calor, fundo_vazio(det)))
    r, c, v = calor.mais_quente()
    resumo = {
        "video": video, "quadros": i, "fps": fps, "duracao_s": round(i / fps, 1),
        "gerado": time.strftime("%Y-%m-%d %H:%M"),
        "totais": {"entradas": sum(len(l.entradas) for l in linhas), "saidas": sum(len(l.saidas) for l in linhas),
                   "saldo": sum(l.saldo for l in linhas)},
        "eventos": [dict(e.to_dict(), segundo=round(e.quadro / fps, 1)) for e in eventos],
        "zonas": [z.resumo(fps) for z in zonas],
        "calor": {"colunas": calor.cols, "linhas": calor.rows, "celula_mais_quente": [r, c], "valor_max": v,
                  "grade": calor.grade},
    }
    (saida / "resumo.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=1))
    escrever_csv(resumo, saida)
    escrever_relatorio(resumo, saida / "relatorio.html")
    return resumo


def main(argv=None):
    ap = argparse.ArgumentParser(prog="fluxo")
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("demo")
    d.add_argument("--saida", default="saida/demo")
    r = sub.add_parser("rodar")
    r.add_argument("video")
    r.add_argument("--config", required=True)
    r.add_argument("--saida", default="saida/rodada")
    r.add_argument("--anotado", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "demo":
        from .sintetico import gravar
        s = Path(a.saida)
        s.mkdir(parents=True, exist_ok=True)
        v = gravar(str(s / "cena-sintetica.mp4"))
        cfg = json.loads((Path(__file__).parent.parent / "config" / "sintetico.json").read_text())
        res = rodar(v, cfg, s, anotado=True)
    else:
        res = rodar(a.video, json.loads(Path(a.config).read_text()), Path(a.saida), a.anotado)
    print(json.dumps({"totais": res["totais"], "zonas": [{k: z[k] for k in ("zona", "visitas", "pico",
                      "permanencia_max_s")} for z in res["zonas"]]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
