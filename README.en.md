# Human Flow Monitor

[![Human Flow Monitor](capa/capa.png)](https://linnoff88-dev.github.io/arckhe-monitoramento-humano/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## What it is

Human Flow Monitor is a free kit for anyone who runs a store, event, school, or other space and wants to know **how many people pass through and which paths they take**. Using a fixed camera, it counts people entering and exiting, shows how many are in an area and how long they stay, and draws a heatmap of their paths. It runs on your computer **without an AI model** and **without identifying anyone**.

## 📖 User guide

Full guide: **https://linnoff88-dev.github.io/arckhe-monitoramento-humano/guia/en/**

What it does today (tested):

- **Directional counting line**: crossing inward counts as an entry and crossing outward counts as an exit. Each ID counts once per direction. Entries minus exits gives the number of people still inside.
- **Tracking with anonymous IDs**: each moving blob gets a number that lasts only while it is in view, and its trail is drawn on the video.
- **Polygonal zones**: current, peak, and average occupancy.
- **Dwell time**: how long each ID stayed in a zone, with average and maximum durations. Brief crossings along the edge do not count.
- **Heatmap**: shows where people walked, drawn over an empty view of the space.
- **Local report**: `relatorio.html` + `eventos.csv`, `zonas.csv`, `calor.csv`, `resumo.json`. No photos of people are stored.

The kit counts anything that moves. It cannot tell whether a blob is a person, merges people who are close together into one blob, and does not recognize faces. A person detector (YOLO) is the **next step** and is currently disabled. See `yolo/ROTEIRO.md`.

Use cases (stores, events, schools, queues, construction sites, bus stops, museums, and offices): [`OPCOES.md`](OPCOES.md).

## The process, from start to finish

🧠 = session with Nei · ⚙️ = script · 🤖 = `claude -p`

| # | Step | Command / what happens | Who |
|---|---|---|---|
| 1 | Install | `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt` | ⚙️ |
| 2 | Test | `.venv/bin/python -m pytest -q` (8 tests, with a scene that has known counts: 6 entries, 3 exits) | ⚙️ |
| 3 | View the demo | `.venv/bin/python -m fluxo.cli demo` → `saida/demo/` (annotated video, heatmap, report) | ⚙️ |
| 4 | Post a notice on site | Sign reading "This area is monitored to count foot traffic. Individuals are not identified." | person |
| 5 | Record footage with your camera | Record a short clip with a fixed overhead camera | person |
| 6 | Draw the line and zones | Copy `config/sintetico.json` and update the line and polygon coordinates to match the pixels in your image | person |
| 7 | Run | `.venv/bin/python -m fluxo.cli rodar video.mp4 --config minha.json --anotado` | ⚙️ |
| 8 | Fine-tune | Review `anotado.mp4` and adjust `area_min`, `raio`, and `min_quadros` until the count matches a manual count | person |
| 9 | Delete by the deadline | Keep only the CSV files and delete the videos by the agreed deadline | person |
| 10 | Next step (detector) | Approve the model and follow `yolo/ROTEIRO.md` | 🧠 |

## Demo

The demo uses a **synthetic scene labeled "SIMULAÇÃO"** (`fluxo/sintetico.py`). Rectangles move across an illustrated store floor with known results: 6 entries, 3 exits, and 1 visit lasting 3.6 s in the display window zone. The kit gets all of them right. With real footage, the counts depend on the camera, lighting, and settings.

![demo](guia/assets/demo-anotado.jpg)
![heatmap](guia/assets/demo-calor.jpg)

## Configuration (`config/*.json`)

| Field | What it means |
|---|---|
| `linhas[]` | `nome`, `a`, `b` (pixels). Crossing to the right-hand side of the line from a→b counts as an entry |
| `zonas[]` | `nome`, `poligono` (pixels), `min_quadros` (the minimum number of frames required to count as a visit) |
| `area_min` | Smallest blob area (px²) that counts |
| `raio` | Maximum distance a blob can move between frames and keep its ID |
| `aprendizado`, `taxa_aprendizado` | Background memory. At a low learning rate, someone who stops moving takes longer to become part of the background |
| `calor_colunas`, `calor_linhas` | Heatmap grid size |
| `rotulo` | Fixed text on the annotated video (e.g., "SIMULAÇÃO") |

## Limits and ethics (read before use)

- **Anonymous foot traffic counts.** The kit uses no facial recognition, names, or registration. An ID is a number that disappears when the person leaves the frame.
- **Keep only the counts.** The kit saves no photos of people and draws the heatmap over an empty view of the space. Delete raw and annotated videos by the deadline.
- **Post a notice on site.** Images of people are personal data under Brazil’s LGPD (Law 13.709/2018). Post a visible notice, state the purpose (counting foot traffic), collect only what is necessary, and set a deletion deadline. Suggested retention: delete video within 7 days. Aggregated CSV files can be kept.
- **Use it for operational decisions.** Counts can inform staffing, layout, and hours. Do not use the kit to track, punish, or evaluate individuals or treat the results as proof.
- **Expect counting errors.** People close together, shadows, changing light, and camera shake can affect the counts. Check them against a manual count before relying on them.

## Structure

```
fluxo/   regras.py (pure rules) · visao.py (OpenCV) · cli.py · relatorio.py · sintetico.py
yolo/    adaptador.py (interface contract, disabled) · ROTEIRO.md
config/  sintetico.json
tests/   test_fluxo.py
guia/    PT/EN/ES page
```

The kit reuses the counting line, background subtraction detector, and tracker from the companion kit [monitor-de-obra](https://github.com/linnoff88-dev/monitor-de-obra), with the same behavior.

Three views: **Roadmap** (`OPCOES.md` + step 10) · **Playbook** ([`PLAYBOOK.en.md`](PLAYBOOK.en.md)) · **Kit** (this repo).

An educational project by [ARCKHÉ AI](https://arckhe). MIT license.