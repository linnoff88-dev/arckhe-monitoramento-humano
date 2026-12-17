# Monitoreo humano

[![Monitoreo humano](capa/capa.png)](https://linnoff88-dev.github.io/arckhe-monitoramento-humano/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

Monitoreo humano es un kit gratuito para quienes tienen una tienda, un evento, una escuela o cualquier otro espacio y quieren saber **cuántas personas pasan y por dónde**. Con una cámara fija, cuenta quién entra y quién sale, muestra cuántas personas hay en cada zona y cuánto tiempo permanecen allí, y dibuja un mapa de calor de sus recorridos. Funciona en tu computadora **sin un modelo de IA** y **sin identificar a nadie**. Mide el flujo de personas.

## 📖 Guía de uso

Guía completa en **https://linnoff88-dev.github.io/arckhe-monitoramento-humano/guia/es/**

Funciones disponibles y probadas

- **Línea de conteo con dirección.** Si alguien cruza hacia adentro, se registra una entrada. Si cruza hacia afuera, se registra una salida. Cada ID se cuenta una vez por dirección. La diferencia indica cuántas personas se quedaron.
- **Seguimiento con ID anónimo.** Cada mancha en movimiento recibe un número que solo dura mientras está en la imagen. Su recorrido se dibuja en el video.
- **Zonas definidas por polígonos.** Muestra cuántas personas hay dentro en ese momento, el máximo y la ocupación promedio.
- **Tiempo de permanencia.** Mide cuánto tiempo estuvo cada ID en la zona y muestra el promedio y el máximo. Los pasos breves por el borde quedan fuera del conteo.
- **Mapa de calor.** Muestra por dónde pisan las personas sobre una imagen del lugar vacío.
- **Informe local.** `relatorio.html` + `eventos.csv`, `zonas.csv`, `calor.csv`, `resumo.json`. No se guarda ninguna foto de personas.

El conteo incluye todo lo que se mueve. Si varias personas pasan muy juntas, el kit las agrupa en una sola mancha. No reconoce rostros. El **siguiente paso** es el detector de personas (YOLO), que está desactivado (`yolo/ROTEIRO.md`).

Casos de uso (tienda, evento, escuela, fila, obra, parada de autobús, museo, oficina) en [`OPCOES.md`](OPCOES.md).

## El proceso, de principio a fin

🧠 = sesión con Nei · ⚙️ = script · 🤖 = `claude -p`

| # | Paso | Comando / qué sucede | Quién |
|---|---|---|---|
| 1 | Instalar | `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt` | ⚙️ |
| 2 | Ejecutar las pruebas | `.venv/bin/python -m pytest -q` (8 pruebas con una escena de resultado conocido: 6 entran, 3 salen) | ⚙️ |
| 3 | Ver la demo | `.venv/bin/python -m fluxo.cli demo` → `saida/demo/` (video anotado, mapa de calor, informe) | ⚙️ |
| 4 | Colocar el aviso en el lugar | cartel con el texto «Espacio monitoreado para contar el flujo de personas sin identificarlas» | persona |
| 5 | Grabar con tu cámara | grabar un fragmento de video con una cámara fija que apunte desde arriba | persona |
| 6 | Dibujar la línea y las zonas | copiar `config/sintetico.json` y ajustar la línea y los polígonos a las coordenadas en píxeles de tu imagen | persona |
| 7 | Ejecutar | `.venv/bin/python -m fluxo.cli rodar video.mp4 --config minha.json --anotado` | ⚙️ |
| 8 | Ajustar | ver `anotado.mp4` y ajustar `area_min`, `raio` y `min_quadros` hasta que el resultado coincida con un conteo manual | persona |
| 9 | Borrar dentro del plazo | conservar solo los CSV y borrar los videos dentro del plazo acordado | persona |
| 10 | Siguiente paso (detector) | aprobar el modelo y seguir `yolo/ROTEIRO.md` | 🧠 |

## Demostración

La demo usa una **escena sintética con el rótulo «SIMULAÇÃO»** (`fluxo/sintetico.py`). Unos rectángulos se desplazan por el piso dibujado de una tienda con un resultado conocido (6 entran, 3 salen, 1 visita de 3,6 s al escaparate). El kit acierta en todos los conteos. En un video real, los resultados dependen de la cámara, la iluminación y la configuración.

![demo](guia/assets/demo-anotado.jpg)
![mapa de calor](guia/assets/demo-calor.jpg)

## Configuración (`config/*.json`)

| Campo | Qué es |
|---|---|
| `linhas[]` | `nome`, `a`, `b` (píxeles). Cruzar hacia el lado derecho de a→b = entrada |
| `zonas[]` | `nome`, `poligono` (píxeles), `min_quadros` (por debajo de ese mínimo no se cuenta la visita) |
| `area_min` | tamaño mínimo de una mancha para que se cuente (px²) |
| `raio` | cuánto puede desplazarse una mancha entre cuadros y conservar el ID |
| `aprendizado`, `taxa_aprendizado` | memoria del fondo. Con una tasa baja, una persona que se queda quieta tarda más en incorporarse al fondo |
| `calor_colunas`, `calor_linhas` | tamaño de la cuadrícula del mapa de calor |
| `rotulo` | texto fijo en el video anotado (p. ej., «SIMULAÇÃO») |

## Límites y ética (lee esta sección antes de usar el kit)

- **Conteo anónimo.** Sin reconocimiento facial, nombres ni registros personales. El ID es un número que desaparece cuando la persona sale de la imagen.
- **Conserva solo los conteos.** El kit no guarda fotos de personas. El mapa de calor se dibuja sobre una imagen del lugar vacío. Borra el video original y el anotado dentro del plazo.
- **Coloca un aviso en el lugar.** La imagen de una persona es un dato personal (LGPD, Ley 13.709/2018). Coloca un cartel visible que indique la finalidad (contar el flujo de personas), recopila solo lo necesario y fija un plazo de borrado. Como referencia, borra los videos en un máximo de 7 días y conserva los CSV con datos agregados.
- **Evita la vigilancia individual.** No uses el kit para seguir, sancionar o evaluar a una persona. Los conteos sirven para orientar decisiones sobre el personal, la distribución del espacio y los horarios. No los uses como prueba.
- **El conteo puede fallar.** Los grupos que pasan muy juntos, las sombras, los cambios de iluminación y las vibraciones de la cámara afectan el resultado. Compruébalo con un conteo manual antes de basarte en él.

## Estructura

```
fluxo/   regras.py (reglas puras) · visao.py (OpenCV) · cli.py · relatorio.py · sintetico.py
yolo/    adaptador.py (contrato, desactivado) · ROTEIRO.md
config/  sintetico.json
tests/   test_fluxo.py
guia/    página PT/EN/ES
```

Reutiliza la línea de conteo, el detector por sustracción de fondo y el rastreador del kit hermano [monitor-de-obra](https://github.com/linnoff88-dev/monitor-de-obra), con el mismo comportamiento.

Tres formas de explorar el proyecto — **Roadmap** (`OPCOES.md` + paso 10) · **Playbook** ([`PLAYBOOK.es.md`](PLAYBOOK.es.md)) · **Kit** (este repositorio).

Proyecto educativo de [ARCKHÉ AI](https://arckhe). Licencia MIT.