"""Etapa 04: componentes do 3D Warehouse com origem, licença e escala conferidas."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Callable, List

from blender_path import default_blender

CAMPOS = ("nome", "url", "autor", "licenca", "arquivo", "altura_esperada_m")
FORMATOS = (".dae", ".glb")
BLENDER_SCRIPT = Path(__file__).resolve().parent / "blender" / "import_component.py"


def validar_escolhidos(dados: List[dict]) -> None:
    for item in dados:
        nome = item.get("nome", "?")
        for campo in CAMPOS:
            if item.get(campo) in (None, ""):
                raise ValueError(f"O componente {nome} não tem {campo}.")
        if not str(item["url"]).startswith(("http://", "https://")):
            raise ValueError(f"O componente {nome} precisa de uma url http(s) de origem.")
        if Path(item["arquivo"]).suffix.lower() not in FORMATOS:
            raise ValueError(f"O componente {nome} está em {Path(item['arquivo']).suffix or 'formato desconhecido'}; "
                             "baixe em COLLADA (.dae) ou glTF (.glb). O Blender não abre .skp.")


def checar_escala(altura_medida_m: float, altura_esperada_m: float, tolerancia: float = 0.25) -> bool:
    return abs(altura_medida_m - altura_esperada_m) <= tolerancia * altura_esperada_m


def run(project: Path, finder: Callable[[], Path] = default_blender) -> None:
    project = Path(project)
    pasta = project / "04-componentes"
    pasta.mkdir(exist_ok=True)
    origem = project / "03-modelo" / "modelo.blend"
    destino = pasta / "modelo-componentes.blend"
    arquivo = pasta / "escolhidos.json"
    dados = json.loads(arquivo.read_text(encoding="utf-8-sig")) if arquivo.is_file() else []
    validar_escolhidos(dados)
    if not dados:
        shutil.copyfile(origem, destino)
        arquivo.write_text("[]", encoding="utf-8")
        return
    blender = finder()
    proc = subprocess.run(
        [str(blender), "-b", str(origem), "--python-exit-code", "1", "--python", str(BLENDER_SCRIPT), "--", str(pasta)],
        capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"O Blender informou falha ao importar os componentes.\n{proc.stdout[-800:]}")
    medidas = json.loads((pasta / "medidas.json").read_text(encoding="utf-8-sig"))
    ruins = [i["nome"] for i in dados if not checar_escala(medidas[i["nome"]], i["altura_esperada_m"])]
    if ruins:
        destino.unlink(missing_ok=True)
        raise RuntimeError(f"Escala fora do esperado em: {', '.join(ruins)}. Confira a unidade do arquivo baixado.")
