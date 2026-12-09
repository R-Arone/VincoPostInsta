# Etapa 05: câmeras

`python scripts/pipeline.py run <projeto> --etapas 5`. Cria `05-cameras/cameras.json` com fachada, varanda e sala se o arquivo não existir, e renderiza prévias de 16 amostras em `05-cameras/previa-<nome>.png`. Edite o JSON para mudar `posicao`, `alvo` (em metros) e `lente_mm` (18 a 85). Nomes de câmera usam minúsculas e hífen e não podem repetir.
