# Playbook: monitoramento humano, da pasta vazia ao kit funcionando

## Árvore final

```
monitoramento-humano/
├── fluxo/{__init__,regras,visao,cli,relatorio,sintetico}.py
├── yolo/{adaptador.py,ROTEIRO.md}
├── config/sintetico.json
├── tests/test_fluxo.py
├── requirements.txt
└── README.md · OPCOES.md · PLAYBOOK.md
```

```mermaid
flowchart LR
  V[vídeo da câmera fixa] --> D[Detector: subtração de fundo]
  D --> R[Rastreador: id anônimo]
  R --> L[Linha: entra/sai]
  R --> Z[Zonas: ocupação e permanência]
  R --> C[Mapa de calor]
  L & Z & C --> S[relatorio.html + CSV]
```

## Passo 1 — ambiente
```bash
mkdir monitoramento-humano && cd monitoramento-humano && git init
python3 -m venv .venv && .venv/bin/pip install opencv-python-headless numpy pytest
```

## Passo 2 — regras puras primeiro (`fluxo/regras.py`)
Sem OpenCV. Recebem `{id: (x, y)}` por quadro (o ponto é o **pé** da pessoa):
- `ponto_no_poligono` e `lado_da_linha`: os mesmos do kit monitor-de-obra.
- `ContagemLinha`: troca de lado = travessia; para a direita de a→b = entrada; cada id conta uma vez por sentido; `saldo`.
- `Zona`: quantos dentro agora, pico, ocupação média, quadros dentro por id (permanência); visita só conta com `min_quadros`.
- `MapaCalor`: grade de células; soma 1 onde há um pé. Só números.

**Prompt para Claude Code/Codex:** "Escreva regras puras em Python para câmera fixa contando pessoas: linha de contagem com sentido (cada id uma vez por sentido), ocupação de zona por polígono com pico e permanência por id, e mapa de calor em grade; sem dependências; com testes pytest de resposta conhecida (6 entram, 3 saem)."

## Passo 3 — testes antes da visão (`tests/test_fluxo.py`)
6 entram e 3 saem → saldo 3; vai-e-volta = 1 entrada + 1 saída; zona com pico 2 e passagem de raspão descartada; mapa de calor ignora ponto fora da imagem; rastreador mantém o mesmo id.

## Passo 4 — visão (`fluxo/visao.py`)
- `Detector` (do monitor-de-obra): MOG2 → abertura + dilatação → contornos acima de `area_min`; ponto = base da caixa.
- `taxa_aprendizado` baixa depois do aquecimento: sem isso, quem para na vitrine vira fundo em 2 s e a permanência sai curta.
- `Rastreador`: id do centro mais próximo dentro de `raio`. `Rastros`: últimos 40 pontos, só para desenhar.
- `fundo_vazio`: a imagem de fundo aprendida, sem as pessoas. O mapa de calor é desenhado sobre ela.

## Passo 5 — cena sintética com gabarito (`fluxo/sintetico.py`)
Piso desenhado + 9 trajetos. Gabarito: 6 entradas, 3 saídas, 1 visita de 54 quadros (3,6 s) na vitrine. O teste ponta a ponta confere tudo e confere que **nenhuma foto** foi gravada.

## Passo 6 — CLI e relatório
```bash
.venv/bin/python -m pytest -q        # 8 passed
.venv/bin/python -m fluxo.cli demo   # {"totais": {"entradas": 6, "saidas": 3, "saldo": 3}, ...}
```
Saída: `relatorio.html`, `eventos.csv`, `zonas.csv`, `calor.csv`, `calor.png`, `resumo.json`, `anotado.mp4`.

## Passo 7 — detector de pessoa (só contrato)
`yolo/adaptador.py` define `Pessoa` e `DetectorDePessoa`; `LIGADO = False`; `SemModelo` falha de propósito. O caminho está em `yolo/ROTEIRO.md` e só roda com modelo aprovado.

## Passo 8 — levar para o local
Placa de aviso · câmera fixa, alta, olhando para baixo · gravar 10 min · desenhar linha e zonas nos pixels reais · rodar com `--anotado` · contar à mão 2 minutos e comparar · ajustar `area_min`, `raio`, `min_quadros`.

## Agendamento (opcional)
```
0 22 * * * cd ~/monitoramento-humano && .venv/bin/python -m fluxo.cli rodar /gravacoes/hoje.mp4 --config loja.json --saida saida/$(date +\%F) && find /gravacoes -name '*.mp4' -mtime +7 -delete
```
A segunda parte apaga vídeo com mais de 7 dias (prazo de apagamento).
