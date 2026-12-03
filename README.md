# Lógica Difusa — Visualizador de Persistencia

Visualizador interactivo de **funciones de pertenencia difusas** (trapezoidales y gaussianas) aplicado a un problema de persistencia térmica. Incluye dos interfaces: un panel de escritorio con `matplotlib` y una app web con `Streamlit` + `Plotly`.

## Contenido

| Archivo | Descripción |
| --- | --- |
| `app.py` | App web en Streamlit: sliders en vivo, gráfico interactivo y tabla de valores evaluados. |
| `persistencia.py` | Panel interactivo de escritorio (`matplotlib`) con sliders, botones y comparación de defuzzificación. |
| `emociones.py` | Detección de emociones en una foto mediante la API de Luxand (requiere token propio). |
| `imagenes/foto.jpg` | Imagen de ejemplo para el detector de emociones. |

## Capturas

| Trapezoidal | Gaussiana | Comparación |
| --- | --- | --- |
| ![Trapezoidal](persistencia_trapezoidal.png) | ![Gaussiana](persistencia_gaussiana.png) | ![Comparación](persistencia_comparacion.png) |

![Panel interactivo](persistencia_interactivo_preview.png)

## Cómo ejecutar

```bash
python -m venv env
# Windows
env\Scripts\activate
# Linux / macOS
source env/bin/activate

pip install -r requirements.txt
```

App web:

```bash
streamlit run app.py
```

Panel de escritorio:

```bash
python persistencia.py
```

Detector de emociones (opcional, necesita una clave de [Luxand](https://luxand.cloud)):

```bash
cp .env.example .env    # coloca tu token en LUXAND_API_TOKEN
python emociones.py
```

## Conceptos aplicados

- Funciones de pertenencia **trapezoidales** (`trimf`) y **gaussianas** (`gaussmf`).
- Evaluación de pertenencia sobre un dominio continuo con manejo seguro de divisiones por cero.
- Comparación visual entre métodos de defuzzificación.
- Interfaz reactiva: cada slider recalcula el gráfico en tiempo real.

## Autor

**Jhon Mavisoy** — [@Jhonmavisoy](https://github.com/Jhonmavisoy)
