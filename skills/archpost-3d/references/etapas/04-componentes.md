# Etapa 04: componentes do 3D Warehouse

O 3D Warehouse não tem API pública e pede login. A escolha é assistida e **nada é baixado sem o usuário autorizar**.

1. Pergunte que peça falta (sofá, mesa, luminária) e o estilo.
2. Abra o 3D Warehouse no navegador disponível e busque. Apresente de 3 a 5 candidatos com link, autor e licença.
3. O usuário escolhe e baixa o arquivo em **COLLADA (.dae)** ou **glTF (.glb)**, salvando em `04-componentes/`. O Blender não abre `.skp`.
4. Registre cada escolhido em `04-componentes/escolhidos.json`:

```json
[{"nome": "Sofa", "url": "https://3dwarehouse.sketchup.com/model/...", "autor": "...",
  "licenca": "...", "arquivo": "sofa.dae", "altura_esperada_m": 0.9}]
```

5. Rode `python scripts/pipeline.py run <projeto> --etapas 4`. O pipeline recusa item sem url, autor ou licença, e item com escala fora de 25% da altura esperada (arquivo em polegadas, por exemplo).

Sem escolhas, a etapa copia o modelo adiante e segue sem componentes.
