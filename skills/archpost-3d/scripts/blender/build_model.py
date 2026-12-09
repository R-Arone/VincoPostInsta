"""Roda DENTRO do Blender: lê malhas.json e grava modelo.blend, modelo.glb e modelo.dae.

Uso: blender -b --python build_model.py -- <pasta 03-modelo>
"""
import json
import sys
from pathlib import Path

import bpy

pasta = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
dados = json.loads((pasta / "malhas.json").read_text(encoding="utf-8"))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0

MATERIAIS = {
    "Reboco marfim": ((0.86, 0.80, 0.68, 1), 0.85),
    "Piso madeira": ((0.35, 0.22, 0.13, 1), 0.55),
}


def material(nome):
    cor, rugosidade = MATERIAIS[nome]
    mat = bpy.data.materials.new(nome)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = cor
    shader.inputs["Roughness"].default_value = rugosidade
    return mat


mats = {nome: material(nome) for nome in MATERIAIS}

for item in dados["objetos"]:
    mesh = bpy.data.meshes.new(item["nome"])
    mesh.from_pydata([tuple(v) for v in item["vertices"]], [], [tuple(f) for f in item["faces"]])
    mesh.update()
    obj = bpy.data.objects.new(item["nome"], mesh)
    scene.collection.objects.link(obj)
    obj.data.materials.append(mats["Piso madeira" if item["nome"].startswith("Piso") else "Reboco marfim"])

bpy.ops.wm.save_as_mainfile(filepath=str(pasta / "modelo.blend"))
bpy.ops.export_scene.gltf(filepath=str(pasta / "modelo.glb"), export_format="GLB")
bpy.ops.wm.collada_export(filepath=str(pasta / "modelo.dae"))
print("Modelo gravado em", pasta, flush=True)
