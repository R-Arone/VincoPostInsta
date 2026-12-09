# Etapa 03: modelo 3D

`python scripts/pipeline.py run <projeto> --etapas 3`. Lê `01-planta/planta.json`, gera as malhas (paredes, pisos, platibanda, colunas, frontão e balaústres) em `03-modelo/malhas.json` e chama o Blender, que grava `modelo.blend`, `modelo.glb` e `modelo.dae`. O `.dae` abre no SketchUp (Arquivo > Importar) para edição. Unidade: metros, eixo Z para cima. Sem Blender, a etapa falha com instrução sobre `caminho-blender.txt`, mas `malhas.json` já fica gravado.
