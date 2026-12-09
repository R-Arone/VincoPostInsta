# Etapa 01: planta

`python scripts/pipeline.py run <projeto> --etapas 1`. Lê `00-brief/brief.json` e grava `01-planta/planta.json` (com a área de cada ambiente) e `planta.png` (1080 x 1350, cotas em metros). Recusa ambientes que se sobrepõem ou saem do lote e cita os nomes. A planta é esquemática e identificada como estudo conceitual. Para um projeto real, use a prancha técnica do usuário.
