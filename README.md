# Monitoramento humano

[![Monitoramento humano](capa/capa.png)](https://linnoff88-dev.github.io/arckhe-monitoramento-humano/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## O que é

Monitoramento humano é um kit grátis para quem tem loja, evento, escola ou qualquer espaço e quer saber **quantas pessoas passam e por onde**. Com uma câmera fixa, ele conta quem entra e quem sai, mostra quantos estão numa área, quanto tempo ficam e desenha um mapa de calor dos caminhos. Roda no seu computador, **sem modelo de IA** e **sem identificar ninguém**: mede fluxo, não identidade.

## 📖 Guia de uso

Guia completo: **https://linnoff88-dev.github.io/arckhe-monitoramento-humano/guia/**

O que ele faz hoje (testado):

- **Linha de contagem com sentido**: quem cruza para dentro é entrada, para fora é saída; cada id conta uma vez por sentido; saldo = quantos ficaram.
- **Rastreio com id anônimo**: cada mancha em movimento ganha um número que vale só enquanto ela está na imagem, com rastro desenhado no vídeo.
- **Zonas por polígono**: quantos estão dentro agora, pico e ocupação média.
- **Tempo de permanência**: quanto cada id ficou na zona (média e máxima); passagem de raspão não conta.
- **Mapa de calor**: por onde as pessoas pisam, desenhado sobre o fundo vazio (sem ninguém na imagem).
- **Relatório local**: `relatorio.html` + `eventos.csv`, `zonas.csv`, `calor.csv`, `resumo.json`. Nenhuma foto de pessoa é guardada.

O que ele **não** faz: não sabe se a mancha é pessoa (conta tudo que se mexe), junta pessoas coladas numa mancha só, não reconhece rosto. Detector de pessoa (YOLO) é o **próximo passo**, desligado: `yolo/ROTEIRO.md`.

Onde isso serve (loja, evento, escola, fila, obra, ponto de ônibus, museu, escritório): [`OPCOES.md`](OPCOES.md).

## O processo, do início ao fim

🧠 = sessão com o Nei · ⚙️ = script · 🤖 = `claude -p`

| # | Passo | Comando / o que acontece | Quem |
|---|---|---|---|
| 1 | Instalar | `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt` | ⚙️ |
| 2 | Testar | `.venv/bin/python -m pytest -q` (8 testes; cena com resposta conhecida: 6 entram, 3 saem) | ⚙️ |
| 3 | Ver a demo | `.venv/bin/python -m fluxo.cli demo` → `saida/demo/` (vídeo anotado, mapa de calor, relatório) | ⚙️ |
| 4 | Pôr o aviso no local | placa "ambiente monitorado: contagem de fluxo, sem identificação" | pessoa |
| 5 | Gravar a sua câmera | câmera fixa, de cima, um trecho de vídeo | pessoa |
| 6 | Desenhar linha e zonas | copiar `config/sintetico.json`, trocar a linha e os polígonos para os pixels da sua imagem | pessoa |
| 7 | Rodar | `.venv/bin/python -m fluxo.cli rodar video.mp4 --config minha.json --anotado` | ⚙️ |
| 8 | Ajustar | ver `anotado.mp4`; mexer em `area_min`, `raio` e `min_quadros` até a contagem bater com uma contagem à mão | pessoa |
| 9 | Apagar no prazo | guardar só os CSV; apagar vídeos no prazo combinado | pessoa |
| 10 | Próximo passo (detector) | aprovar o modelo e seguir `yolo/ROTEIRO.md` | 🧠 |

## Demonstração

A demo usa uma **cena sintética rotulada "SIMULAÇÃO"** (`fluxo/sintetico.py`): retângulos andando sobre o piso desenhado de uma loja, com resposta conhecida (6 entram, 3 saem, 1 visita de 3,6 s na vitrine). O kit acerta todos. Não é vídeo real: em vídeo real os números dependem da câmera, da luz e do ajuste.

![demo](guia/assets/demo-anotado.jpg)
![mapa de calor](guia/assets/demo-calor.jpg)

## Configuração (`config/*.json`)

| Campo | O que é |
|---|---|
| `linhas[]` | `nome`, `a`, `b` (pixels). Cruzar para o lado direito de a→b = entrada |
| `zonas[]` | `nome`, `poligono` (pixels), `min_quadros` (menos que isso não conta como visita) |
| `area_min` | menor mancha (px²) que conta |
| `raio` | quanto uma mancha pode andar entre quadros e manter o id |
| `aprendizado`, `taxa_aprendizado` | memória do fundo; taxa baixa = quem para demora a virar fundo |
| `calor_colunas`, `calor_linhas` | tamanho da grade do mapa de calor |
| `rotulo` | texto fixo no vídeo anotado (ex.: "SIMULAÇÃO") |

## Limites e ética (leia antes de ligar)

- **Fluxo, não identidade.** Sem reconhecimento facial, sem nome, sem cadastro. O id é um número que some quando a pessoa sai da imagem.
- **Guardar só contagens.** O kit não salva foto de pessoa; o mapa de calor é desenhado sobre o fundo vazio. Vídeo bruto e anotado: apague no prazo.
- **Aviso no local.** Imagem de pessoa é dado pessoal (LGPD, Lei 13.709/2018): placa visível, finalidade dita (contagem de fluxo), só o necessário, prazo de apagamento (sugestão: vídeo em até 7 dias, CSV agregado pode ficar).
- **Não é vigilância individual.** Não use para seguir, punir ou avaliar uma pessoa. É apoio à decisão (equipe, layout, horário), não prova de nada.
- **Erra.** Grupos colados, sombra, luz que muda e câmera tremendo atrapalham. Confira com uma contagem à mão antes de confiar.

## Estrutura

```
fluxo/   regras.py (regras puras) · visao.py (OpenCV) · cli.py · relatorio.py · sintetico.py
yolo/    adaptador.py (contrato, desligado) · ROTEIRO.md
config/  sintetico.json
tests/   test_fluxo.py
guia/    página PT/EN/ES
```

Reaproveita do kit irmão [monitor-de-obra](https://github.com/linnoff88-dev/monitor-de-obra) a linha de contagem, o detector por subtração de fundo e o rastreador (mesmo comportamento).

Três visões: **Roadmap** (`OPCOES.md` + passo 10) · **Playbook** ([`PLAYBOOK.md`](PLAYBOOK.md)) · **Kit** (este repo).

Projeto educacional do [ARCKHÉ AI](https://arckhe). Licença MIT.
