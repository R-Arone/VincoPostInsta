"""Etapas 05 e 06: câmeras, prévias e render final com Cycles/OptiX."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Callable, List

from blender_path import default_blender

SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{0,40}$")
BLENDER_SCRIPT = Path(__file__).resolve().parent / "blender" / "render_optix.py"


def validar_cameras(dados: List[dict]) -> None:
    vistos = set()
    for c in dados:
        nome = c.get("nome", "")
        if not SLUG.match(nome):
            raise ValueError(f"Nome de câmera inválido: {nome!r}. Use minúsculas, números e hífen.")
        if nome in vistos:
            raise ValueError(f"A câmera {nome} está repetida.")
        vistos.add(nome)
        if not 18 <= float(c.get("lente_mm", 0)) <= 85:
            raise ValueError(f"A lente da câmera {nome} precisa ficar entre 18 e 85 mm.")
        for campo in ("posicao", "alvo"):
            if len(c.get(campo, [])) != 3:
                raise ValueError(f"A câmera {nome} precisa de {campo} com [x, y, z] em metros.")


def cameras_padrao(planta: dict) -> List[dict]:
    amb = planta["ambientes"]
    x0 = min(a["x_m"] for a in amb)
    y0 = min(a["y_m"] for a in amb)
    x1 = max(a["x_m"] + a["largura_m"] for a in amb)
    y1 = max(a["y_m"] + a["comprimento_m"] for a in amb)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return [
        {"nome": "fachada", "posicao": [cx, y0 - 9.0, 1.6], "alvo": [cx, y0, 1.8], "lente_mm": 28.0},
        {"nome": "varanda", "posicao": [x0 + 1.0, y0 - 2.5, 1.5], "alvo": [x1 - 1.0, y0, 1.5], "lente_mm": 24.0},
        {"nome": "sala", "posicao": [x0 + 0.5, y0 + 0.5, 1.5], "alvo": [cx, cy, 1.2], "lente_mm": 24.0},
    ]


def blend_para_render(project: Path) -> Path:
    project = Path(project)
    com_componentes = project / "04-componentes" / "modelo-componentes.blend"
    return com_componentes if com_componentes.is_file() else project / "03-modelo" / "modelo.blend"


def _chamar_blender(blender: Path, blend: Path, cameras_json: Path, saida: Path, amostras: int, prefixo: str) -> None:
    proc = subprocess.run(
        [str(blender), "-b", str(blend), "--python-exit-code", "1", "--python", str(BLENDER_SCRIPT), "--",
         str(cameras_json), str(saida), str(amostras), prefixo],
        capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"O Blender informou falha no render.\n{proc.stdout[-800:]}\n{proc.stderr[-400:]}")


def run_cameras(project: Path, finder: Callable[[], Path] = default_blender) -> None:
    project = Path(project)
    pasta = project / "05-cameras"
    pasta.mkdir(exist_ok=True)
    arquivo = pasta / "cameras.json"
    if not arquivo.is_file():
        planta = json.loads((project / "01-planta" / "planta.json").read_text(encoding="utf-8-sig"))
        arquivo.write_text(json.dumps(cameras_padrao(planta), ensure_ascii=False, indent=2), encoding="utf-8")
    validar_cameras(json.loads(arquivo.read_text(encoding="utf-8-sig")))
    _chamar_blender(finder(), blend_para_render(project), arquivo, pasta, 16, "previa-")


def run_render(project: Path, amostras: int = 100, finder: Callable[[], Path] = default_blender) -> None:
    project = Path(project)
    arquivo = project / "05-cameras" / "cameras.json"
    validar_cameras(json.loads(arquivo.read_text(encoding="utf-8-sig")))
    pasta = project / "06-render"
    pasta.mkdir(exist_ok=True)
    _chamar_blender(finder(), blend_para_render(project), arquivo, pasta, amostras, "")
    if not (pasta / "render.json").is_file():
        raise RuntimeError("O render terminou sem registrar render.json.")
