"""Roda DENTRO do Blender, com o modelo aberto: importa os componentes escolhidos.

Uso: blender -b modelo.blend --python import_component.py -- <pasta 04-componentes>
Grava modelo-componentes.blend e medidas.json (altura em metros de cada componente).
"""
import json
import sys
from pathlib import Path

import bpy

pasta = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
itens = json.loads((pasta / "escolhidos.json").read_text(encoding="utf-8"))
medidas = {}
for item in itens:
    antes = set(bpy.data.objects)
    arquivo = pasta / item["arquivo"]
    if arquivo.suffix.lower() == ".dae":
        bpy.ops.wm.collada_import(filepath=str(arquivo))
    else:
        bpy.ops.import_scene.gltf(filepath=str(arquivo))
    novos = [o for o in bpy.data.objects if o not in antes and o.type == "MESH"]
    zs = [(o.matrix_world @ v.co).z for o in novos for v in o.data.vertices]
    medidas[item["nome"]] = round(max(zs) - min(zs), 4) if zs else 0.0
    for o in novos:
        o.name = f"Componente {item['nome']} {o.name}"
(pasta / "medidas.json").write_text(json.dumps(medidas), encoding="utf-8")
bpy.ops.wm.save_as_mainfile(filepath=str(pasta / "modelo-componentes.blend"))
