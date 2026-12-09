"""Etapa 03: gera as malhas da casa e chama o Blender para exportar .blend, .glb e .dae."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Callable

import elementos
from blender_path import default_blender

BLENDER_SCRIPT = Path(__file__).resolve().parent / "blender" / "build_model.py"


def run(project: Path, finder: Callable[[], Path] = default_blender) -> None:
    project = Path(project)
    planta = json.loads((project / "01-planta" / "planta.json").read_text(encoding="utf-8-sig"))
    pasta = project / "03-modelo"
    pasta.mkdir(exist_ok=True)
    objetos = [{"nome": nome, "vertices": verts, "faces": faces}
               for nome, (verts, faces) in elementos.montar_casa(planta)]
    (pasta / "malhas.json").write_text(json.dumps({"objetos": objetos}), encoding="utf-8")
    blender = finder()
    proc = subprocess.run(
        [str(blender), "-b", "--python-exit-code", "1", "--python", str(BLENDER_SCRIPT), "--", str(pasta)],
        capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"O Blender informou falha ao montar o modelo.\n{proc.stdout[-800:]}\n{proc.stderr[-400:]}")
    for nome in ("modelo.blend", "modelo.glb", "modelo.dae"):
        if not (pasta / nome).is_file():
            raise RuntimeError(f"O Blender terminou sem criar {nome}.")
