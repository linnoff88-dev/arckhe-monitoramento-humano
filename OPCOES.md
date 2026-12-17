# Onde o monitoramento de fluxo de pessoas serve

Tudo aqui mede **fluxo**, não **identidade**: quantos, por onde, quanto tempo. Ninguém é reconhecido.

Legenda do que o kit faz hoje: ✅ já faz (testado, sem modelo) · 🟡 faz com limite · 🔜 precisa do detector de pessoa (próximo passo, `yolo/ROTEIRO.md`)

| Onde | O que resolve | O que precisa | Dificuldade | O que este kit já faz |
|---|---|---|---|---|
| **Loja** | Quantos entram por hora; quantos param na vitrine; horário de pico para escalar equipe | 1 câmera fixa de cima na porta; linha + zona "vitrine" | Fácil | ✅ entra/sai, ✅ ocupação e permanência na zona, ✅ mapa de calor |
| **Evento / feira** | Lotação em tempo real; qual estande atrai mais; por onde o público circula | Câmera alta por acesso; zonas por estande | Média (multidão) | 🟡 conta e mapeia, mas multidão colada vira mancha só → 🔜 detector |
| **Escola** | Movimento no portão na entrada e na saída; pátio cheio ou vazio | Câmera no portão; linha | Fácil | ✅ entra/sai por horário (sem identificar alunos) |
| **Fila** (banco, posto, restaurante) | Tamanho da fila e tempo de espera médio | Câmera de cima da fila; zona "fila" | Fácil | ✅ ocupação da zona e permanência média = espera estimada |
| **Obra** | Quantos entraram no canteiro; área de risco ocupada | Câmera no portão | Fácil | ✅ (o kit irmão [monitor-de-obra](https://linnoff88-dev.github.io/arckhe-monitoramento-humano/guia/) traz área proibida) |
| **Ponto de ônibus** | Quantas pessoas esperam e por quanto tempo, por horário | Câmera fixa; zona do ponto | Média (sol, chuva) | 🟡 ocupação e espera; luz forte atrapalha |
| **Museu / exposição** | Quais obras param o público e por quanto tempo | Câmera de cima; uma zona por obra | Fácil | ✅ permanência por zona, ✅ mapa de calor |
| **Escritório** | Uso real de salas e copa para planejar espaço | Câmera ou sensor por sala; zonas | Fácil | ✅ ocupação média e pico por zona |

## O que nenhum caso deste kit faz (e não deve fazer)

- Reconhecer rosto ou saber quem é a pessoa.
- Seguir uma pessoa entre câmeras ou entre dias (o id some quando ela sai da imagem).
- Separar por idade, gênero ou roupa.

## Próximos passos possíveis

1. 🔜 **Detector de pessoa** (YOLO nano ou similar): conta só gente, separa pessoas coladas. Aguarda aprovação do modelo.
2. Contagem por intervalo (a cada 15 min) gravada em CSV para gráfico do dia.
3. Câmera ao vivo (RTSP/webcam) em vez de arquivo de vídeo.
4. Alerta de lotação: ocupação da zona acima de N por mais de X segundos.
