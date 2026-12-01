# Inteligencia artificial para ILEX Acción Jurídica

Curso de inmersión en IA para el equipo de ILEX. Páginas autocontenidas, sin dependencias.

- `introduccion-ia.html` y `juez-hercules.html`: las dos presentaciones (con su PDF).
- `prompts.html`: biblioteca de 100 prompts RCI por línea de trabajo, con laboratorio y ejercicio.
- `agentes.html`: ocho agentes en formato receta y una pestaña para mapear tareas propias.
- `index.html`: portada que enlaza todo, incluido el generador con IA (proyecto aparte, `generador-ilex`).

Fuentes en `src/`. Para reconstruir: `python3 src/build.py` (presentaciones y portada), `python3 src/build_prompts.py`, `python3 src/agentes/build.py` y `python3 src/pdf.py` (PDF, macOS con Chrome).
Los prompts de `src/prompts/libreria/` son los mismos del generador (`generador-ilex/src/libreria/`): si se editan allá, se copian acá.
