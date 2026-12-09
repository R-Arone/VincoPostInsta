"""Roda DENTRO do Blender: renderiza cada câmera de cameras.json com Cycles/OptiX, 1080 x 1350.

Uso: blender -b cena.blend --python render_optix.py -- <cameras.json> <pasta saida> <amostras> <prefixo>
Generaliza o render_optix.py do teste do Codex (mesma escrita via arquivo temporário).
"""
import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

import bpy
from mathutils import Vector


def preparar_gpu(samples):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.refresh_devices()
    devices = [d.name for d in prefs.devices if d.type == "OPTIX"]
    if not devices:
        raise RuntimeError("Nenhuma GPU OptiX disponível. Verifique a RTX e o driver.")
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1080, 1350
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.use_file_extension = True
    return devices


def camera_de(item):
    scene = bpy.context.scene
    data = bpy.data.cameras.new(item["nome"])
    data.lens = item["lente_mm"]
    obj = bpy.data.objects.new(f"Camera {item['nome']}", data)
    scene.collection.objects.link(obj)
    obj.location = Vector(item["posicao"])
    direcao = Vector(item["alvo"]) - obj.location
    obj.rotation_euler = direcao.to_track_quat("-Z", "Y").to_euler()
    return obj


def garantir_luz():
    if any(o.type == "LIGHT" for o in bpy.data.objects):
        return
    sol = bpy.data.objects.new("Sol", bpy.data.lights.new("Sol", "SUN"))
    sol.data.energy = 3.0
    sol.rotation_euler = (0.8, 0.2, 0.6)
    bpy.context.scene.collection.objects.link(sol)
    mundo = bpy.data.worlds.new("Ceu") if not bpy.context.scene.world else bpy.context.scene.world
    mundo.use_nodes = True
    mundo.node_tree.nodes["Background"].inputs["Color"].default_value = (0.65, 0.75, 0.9, 1)
    bpy.context.scene.world = mundo


def main():
    cameras_json, saida, amostras, prefixo = sys.argv[sys.argv.index("--") + 1:]
    saida, amostras = Path(saida).resolve(), int(amostras)
    itens = json.loads(Path(cameras_json).read_text(encoding="utf-8"))
    devices = preparar_gpu(amostras)
    garantir_luz()
    scene = bpy.context.scene
    registro = {"gpu": devices, "amostras": amostras, "cameras": {}}
    for item in itens:
        scene.camera = camera_de(item)
        inicio = perf_counter()
        destino = saida / f"{prefixo}{item['nome']}.png"
        with TemporaryDirectory(prefix="render-", dir=saida) as tmp:
            imagem = Path(tmp) / "imagem.png"
            scene.render.filepath = str(imagem)
            resultado = bpy.ops.render.render(write_still=True)
            if "FINISHED" not in resultado or not imagem.is_file() or imagem.stat().st_size == 0:
                raise RuntimeError(f"O Cycles não concluiu a imagem da câmera {item['nome']}.")
            os.replace(imagem, destino)
        registro["cameras"][item["nome"]] = {"arquivo": destino.name, "segundos": round(perf_counter() - inicio, 1)}
        print(f"Câmera {item['nome']} pronta em {destino}", flush=True)
    if not prefixo:
        (saida / "render.json").write_text(json.dumps(registro, ensure_ascii=False, indent=2), encoding="utf-8")


main()
