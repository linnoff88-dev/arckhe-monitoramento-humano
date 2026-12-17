"""Relatório local: HTML (abre no navegador, nada sai da máquina) + CSV para planilha.

Só números: contagens, ocupação, permanência, mapa de calor. Nenhuma foto de pessoa.
"""
from __future__ import annotations

import csv
import html
from pathlib import Path


def escrever_csv(resumo: dict, pasta: Path) -> None:
    with open(pasta / "eventos.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["segundo", "tipo", "pessoa_anonima", "local"])
        for e in resumo["eventos"]:
            w.writerow([e["segundo"], e["tipo"], e["pessoa"], e["local"]])
    with open(pasta / "zonas.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["zona", "visitas", "pico", "segundo_pico", "ocupacao_media", "permanencia_media_s", "permanencia_max_s"])
        for z in resumo["zonas"]:
            w.writerow([z["zona"], z["visitas"], z["pico"], z["segundo_pico"], z["ocupacao_media"],
                        z["permanencia_media_s"], z["permanencia_max_s"]])
    with open(pasta / "calor.csv", "w", newline="") as f:
        csv.writer(f).writerows(resumo["calor"]["grade"])


def escrever_relatorio(resumo: dict, caminho: Path) -> None:
    t = resumo["totais"]
    cards = "".join(f"<div class=c><b>{v}</b><span>{k}</span></div>" for k, v in
                    [("Entraram", t["entradas"]), ("Saíram", t["saidas"]), ("Saldo dentro", t["saldo"])])
    zonas = "".join(
        f"<tr><td>{html.escape(z['zona'])}</td><td>{z['visitas']}</td><td>{z['pico']}</td>"
        f"<td>{z['ocupacao_media']}</td><td>{z['permanencia_media_s']} s</td><td>{z['permanencia_max_s']} s</td></tr>"
        for z in resumo["zonas"])
    eventos = "".join(
        f"<tr><td>{e['segundo']} s</td><td>{e['tipo']}</td><td>#{e['pessoa']}</td><td>{html.escape(e['local'])}</td></tr>"
        for e in resumo["eventos"])
    caminho.write_text(f"""<!doctype html><meta charset=utf-8><title>Monitoramento humano</title>
<style>body{{font:16px system-ui;background:#0c0c10;color:#eee;max-width:920px;margin:auto;padding:24px}}
h1,h2{{font-family:Sora,system-ui;color:#FACC15}}.cs{{display:flex;gap:12px;flex-wrap:wrap}}
.c{{background:#1a1a22;padding:14px 18px;border-radius:10px}}.c b{{font-size:32px;color:#FACC15;display:block}}
table{{width:100%;border-collapse:collapse;margin-top:12px}}td,th{{border-bottom:1px solid #333;padding:6px;text-align:left}}
img{{max-width:100%;border-radius:10px}}</style>
<h1>Monitoramento humano</h1><p>{html.escape(resumo['video'])} · {resumo['quadros']} quadros · {resumo['duracao_s']} s · gerado {resumo['gerado']}</p>
<div class=cs>{cards}</div>
<h2>Zonas</h2><table><tr><th>Zona</th><th>Visitas</th><th>Pico</th><th>Ocupação média</th><th>Permanência média</th><th>Máxima</th></tr>{zonas}</table>
<h2>Por onde as pessoas passam</h2><img src="calor.png" alt="mapa de calor sobre o fundo vazio">
<h2>Passagens pela linha</h2><table>{eventos}</table>
<p style="color:#999">IDs anônimos que valem só enquanto a pessoa está na imagem. Sem rosto, sem nome, sem foto guardada.
Contagem por movimento: erra com grupos colados, sombra e luz. Apoio à decisão, não vigilância de ninguém.</p>""")
