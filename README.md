# exam-socratic-tutor

CLI offline en Python (0 dependencias externas) que convierte apuntes universitarios y de ingeniería (`.md` o `.txt`) en:
1. **Planes de estudio socráticos escalonados** (`socratic plan`) con preguntas de Nivel 1 (Comprensión), Nivel 2 (Aplicación) y Nivel 3 (Caso borde / Examen).
2. **System Prompts socráticos anti-trampa** (`socratic prompt`) listos para pegar en cualquier LLM: el modelo nunca entrega la respuesta directa al primer intento, guía con pistas progresivas y verifica tu comprensión real.

Keyword: `ESTUDIA`

## Instalación

Requiere Python 3.9+ (solo biblioteca estándar).

```bash
pip install -e .
```

O sin instalar, ejecutando directamente desde `src`:

```bash
PYTHONPATH=src python -m socratic plan examples/calculo-ejemplo.md
```

## Uso

### 1. Generar plan de estudio activo (`plan`)

```bash
socratic plan examples/calculo-ejemplo.md
```

Para integrarlo con otras herramientas o scripts en formato JSON:

```bash
socratic plan examples/calculo-ejemplo.md --json
```

Qué detecta offline:
- **Temas y encabezados** (`#`, `##`, `###` en Markdown o secciones numeradas/en mayúsculas en `.txt`).
- **Definiciones clave** (`Término: descripción`, `**Término**: ...`, `Definición: ...`).
- **Fórmulas y conceptos** (expresiones matemáticas `$...$`, ecuaciones con `=`, operadores como `lim`, `∫`, `∂`, `->`, `=>` y conceptos resaltados).

Con base en ello genera preguntas escalonadas por tema:
- **Nivel 1 — Comprensión**: intuición, explicación con tus propias palabras y significado de cada término.
- **Nivel 2 — Aplicación**: selección de método, pasos de resolución y uso en escenarios concretos.
- **Nivel 3 — Caso borde / Examen**: condiciones de frontera, hipótesis que pueden fallar, contraejemplos y trampas típicas de parcial.

### 2. Generar System Prompt socrático (`prompt`)

```bash
socratic prompt examples/calculo-ejemplo.md
```

Copia la salida y pégala como *System Prompt* (o instrucciones iniciales) en tu LLM favorito. Incluye reglas estrictas anti-trampa:
- Prohibido dar la solución completa o respuesta directa en el primer intento.
- Una pista a la vez según el error o bloqueo del estudiante.
- Verificación obligatoria de comprensión antes de avanzar de nivel.

## Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Licencia

Apache License 2.0 — Copyright 2026 Andrés Valero. Ver [LICENSE](LICENSE).
