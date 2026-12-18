# Panel del FIOS

Web estática con el panel «FIOS explicado» (Proyecto TradeUp SL), servida con GitHub Pages en `fios.proyectotradeup.com`.

- `index.html`: la página (mismo código que el panel de Claude).
- `assets/dash-shim.js`: sustituto mínimo de la API de paneles de Claude para que funcione fuera de Claude.
- `data/*.csv`: los datos; `data.json` es lo que lee la página.
- `tools/generar.py`: regenera los CSV y `data.json`. Lo ejecuta cada noche una tarea programada.

Todo son resultados en papel o simulados, salvo la línea de DeFi. No es asesoramiento financiero.
