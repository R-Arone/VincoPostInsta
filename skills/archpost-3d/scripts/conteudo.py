"""Etapas 08 e 09: composição do carrossel, PNGs, legenda e PPTX para o Canva."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import List

ARCHPOST = Path(__file__).resolve().parents[2] / "archpost"
PRESET_PADRAO = ARCHPOST / "assets" / "editorial-architecture.json"
W, H, MARGEM = 1080, 1350, 80
CONTA = "vinco.arquitetura"


def _nome_asset(imagem: str) -> str:
    """Pasta + nome, para que 06-render/fachada.png e 07-acabamento/ia/fachada.png não colidam."""
    return "-".join(Path(imagem).parts[-2:])


def _cores(preset: dict) -> dict:
    p = preset.get("visual", {}).get("palette", {})
    return {"paper": p.get("paper", "#F4EEE3"), "ink": p.get("ink", "#31251E"), "gray": p.get("warm_gray", "#5B483A")}


def _rodape(cor: str, origem: str, claro: bool) -> List[dict]:
    texto = "#F4EEE3" if claro else cor
    camadas = [{"type": "text", "box": [MARGEM, 1289, 440, 40], "text": CONTA, "size": 24, "font": "sans", "color": texto}]
    if origem == "render":
        camadas.append({"type": "text", "box": [W - MARGEM - 440, 1289, 440, 40], "text": "estudo conceitual",
                        "size": 24, "font": "sans", "color": texto, "align": "right"})
    return camadas


def montar_composicao(storyboard: dict, preset: dict) -> dict:
    c = _cores(preset)
    origem = storyboard.get("origem", "render")
    slides = []
    for i, s in enumerate(storyboard["slides"]):
        imagem = f"assets/{_nome_asset(s['imagem'])}"
        if i == 0:
            camadas = [
                {"type": "image", "path": imagem, "box": [0, 0, W, H]},
                {"type": "rect", "box": [0, 0, W, 520], "fill": "#31251E88"},
                {"type": "text", "box": [MARGEM, 110, W - 2 * MARGEM, 330], "text": s["titulo"], "size": 96,
                 "min_size": 60, "font": "serif", "color": "#F4EEE3"},
            ]
            camadas += _rodape(c["ink"], origem, claro=True)
            fundo = c["paper"]
        else:
            camadas = [
                {"type": "image", "path": imagem, "box": [0, 0, W, 810]},
                {"type": "text", "box": [MARGEM, 850, W - 2 * MARGEM, 140], "text": s["titulo"], "size": 72,
                 "min_size": 48, "font": "serif", "color": c["ink"]},
                {"type": "text", "box": [MARGEM, 1010, W - 2 * MARGEM, 230], "text": s.get("texto", ""), "size": 40,
                 "min_size": 30, "font": "sans", "color": c["gray"]},
            ]
            camadas += _rodape(c["gray"], origem, claro=False)
            fundo = c["paper"]
        slides.append({"alt": s["alt"], "background": fundo, "layers": camadas})
    return {"format": "carousel", "size": [W, H], "slides": slides}


def _carregar_preset(project: Path) -> dict:
    for candidato in (project / "00-brief" / "preset.json", PRESET_PADRAO):
        if candidato.is_file():
            return json.loads(candidato.read_text(encoding="utf-8-sig"))
    return {}


def _executar(comando: List[str], erro: str) -> None:
    proc = subprocess.run(comando, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"{erro}\n{proc.stdout[-600:]}\n{proc.stderr[-600:]}")


def run(project: Path, pptx: bool = True) -> None:
    project = Path(project)
    pasta = project / "08-conteudo"
    pasta.mkdir(exist_ok=True)
    storyboard = json.loads((project / "02-composicao" / "storyboard.json").read_text(encoding="utf-8-sig"))
    assets = pasta / "assets"
    assets.mkdir(exist_ok=True)
    for s in storyboard["slides"]:
        origem = project / s["imagem"]
        if not origem.is_file():
            raise FileNotFoundError(f"Imagem não encontrada: {origem.name} (esperada em {s['imagem']}).")
        shutil.copyfile(origem, assets / _nome_asset(s["imagem"]))
    composicao = montar_composicao(storyboard, _carregar_preset(project))
    (pasta / "composicao.json").write_text(json.dumps(composicao, ensure_ascii=False, indent=2), encoding="utf-8")
    saida = pasta / "slides-saida"
    if saida.exists():
        shutil.rmtree(saida)
    _executar([sys.executable, str(ARCHPOST / "scripts" / "render.py"), str(pasta / "composicao.json"),
               "--out", str(saida)], "O renderizador local falhou.")
    destino = pasta / "slides"
    if destino.exists():
        shutil.rmtree(destino)
    shutil.copytree(saida / "slides", destino)
    shutil.copyfile(saida / "preview.png", pasta / "previa.png")
    shutil.rmtree(saida)
    legenda = [storyboard.get("legenda", "").strip(), " ".join(storyboard.get("hashtags", []))]
    (pasta / "legenda.md").write_text("\n\n".join(p for p in legenda if p) + "\n", encoding="utf-8")
    if pptx:
        _executar(["node", str(ARCHPOST / "scripts" / "export_canva.mjs"), str(pasta / "composicao.json"),
                   str(pasta / "post.pptx")],
                  "A exportação para PPTX falhou. Rode `npm install --prefix skills/archpost` e tente de novo.")
