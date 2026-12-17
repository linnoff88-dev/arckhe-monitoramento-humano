# Roteiro: ligar um detector de pessoa (próximo passo)

> **Estado: desligado.** Nada neste repositório instala, baixa, treina ou carrega modelo.
> O kit funciona sem isso, com subtração de fundo. Este é o caminho documentado para quando houver aprovação.

## Por que ligar

| Sem modelo (hoje) | Com detector de pessoa |
|---|---|
| Conta tudo que se mexe (carrinho, cachorro, sombra) | Conta só pessoa |
| Duas pessoas coladas viram uma mancha | Separa pessoas próximas |
| Quem para muito tempo vira fundo | Pessoa parada continua contada |
| Luz que muda dá falso movimento | Menos sensível a luz |

## Passos

1. **Aprovação.** Escolher o modelo (ex.: um YOLO "nano", alguns MB, já treinado na classe *person* do COCO),
   ver a licença dele (vários são AGPL-3.0: ler antes de usar fora de estudo) e pedir aprovação explícita
   do modelo e da finalidade. Sem isso, parar aqui.
2. **Ambiente separado.** Instalar a biblioteca do modelo num venv próprio, não no do kit.
3. **Implementar** `DetectorDePessoa.detectar(quadro)` em `yolo/adaptador.py`: rodar o modelo, ficar só com a
   classe pessoa, devolver `Pessoa(pe=(x + w/2, y + h), caixa=(x, y, w, h), confianca=c)`.
   **Não** extrair rosto, roupa, idade, gênero nem nenhum atributo da pessoa.
4. **Plugar** no lugar de `Detector.blobs()` em `fluxo/cli.py` (as regras não mudam).
5. **Medir** contra a mesma cena: os testes de `tests/test_fluxo.py` têm de continuar passando, e num vídeo real
   contar à mão um trecho de 2 minutos e comparar.
6. **Uso de GPU curto.** Rodar por trechos, liberar a GPU no fim.

## O que continua proibido, com ou sem modelo

Reconhecimento facial, identificar pessoas, cruzar com cadastro, guardar foto de rosto.
