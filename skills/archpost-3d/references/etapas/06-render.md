# Etapa 06: render

`python scripts/pipeline.py run <projeto> --etapas 6`. Renderiza cada câmera com Cycles e OptiX em 1080 x 1350 (100 amostras) em `06-render/<camera>.png` e registra GPU, amostras e tempo em `render.json`. Usa `modelo-componentes.blend` quando existir, senão `modelo.blend`. Se não houver GPU OptiX, o erro diz isso. Nada é escrito pela metade: cada PNG é gravado por arquivo temporário.
