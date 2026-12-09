"""Etapa 01: planta esquemática desenhada por código, com cotas exatas."""
from __future__ import annotations

import json
from pathlib import Path
from typing import List

from PIL import Image, ImageDraw, ImageFont

PAPER, INK, LINE, WARM = "#F4EEE3", "#31251E", "#D4B7A4", "#5B483A"
W, H, MARGIN = 1080, 1350, 80
FONTES = ("segoeui.ttf", "DejaVuSans.ttf", "arial.ttf")


def _fonte(size: int):
    for nome in FONTES:
        try:
            return ImageFont.truetype(nome, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _box(a: dict):
    return a["x_m"], a["y_m"], a["x_m"] + a["largura_m"], a["y_m"] + a["comprimento_m"]


def validar_ambientes(lote: dict, ambientes: List[dict]) -> None:
    for a in ambientes:
        x0, y0, x1, y1 = _box(a)
        if x0 < 0 or y0 < 0 or x1 > lote["largura_m"] or y1 > lote["comprimento_m"]:
            raise ValueError(f"O ambiente {a['nome']} está fora do lote "
                             f"({lote['largura_m']} × {lote['comprimento_m']} m).")
    for i, a in enumerate(ambientes):
        for b in ambientes[i + 1:]:
            ax0, ay0, ax1, ay1 = _box(a)
            bx0, by0, bx1, by1 = _box(b)
            if ax0 < bx1 and bx0 < ax1 and ay0 < by1 and by0 < ay1:
                raise ValueError(f"Os ambientes {a['nome']} e {b['nome']} se sobrepõem.")


def desenhar_planta(brief: dict, destino: Path) -> dict:
    if "lote" not in brief:
        raise ValueError("O briefing precisa de lote: {largura_m, comprimento_m}.")
    lote, ambientes = brief["lote"], brief.get("ambientes", [])
    if not ambientes:
        raise ValueError("O briefing precisa de ao menos um ambiente.")
    validar_ambientes(lote, ambientes)
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    dados = {
        "lote": lote,
        "ambientes": [dict(a, area_m2=round(a["largura_m"] * a["comprimento_m"], 2)) for a in ambientes],
    }
    (destino / "planta.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")

    escala = min((W - 2 * MARGIN) / lote["largura_m"], (H - 2 * MARGIN - 120) / lote["comprimento_m"])
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    ox, oy = MARGIN, MARGIN + 60
    d.rectangle([ox, oy, ox + lote["largura_m"] * escala, oy + lote["comprimento_m"] * escala],
                outline=LINE, width=3)
    for a in dados["ambientes"]:
        x0, y0, x1, y1 = (ox + a["x_m"] * escala, oy + a["y_m"] * escala,
                          ox + (a["x_m"] + a["largura_m"]) * escala, oy + (a["y_m"] + a["comprimento_m"]) * escala)
        d.rectangle([x0, y0, x1, y1], fill="#EADFCF", outline=INK, width=4)
        d.text(((x0 + x1) / 2, (y0 + y1) / 2 - 14), a["nome"], font=_fonte(30), fill=INK, anchor="mm")
        d.text(((x0 + x1) / 2, (y0 + y1) / 2 + 22), f"{a['area_m2']:.1f} m²", font=_fonte(24),
               fill=WARM, anchor="mm")
        d.text(((x0 + x1) / 2, y1 + 18), f"{a['largura_m']:.1f} m", font=_fonte(22), fill=WARM, anchor="mm")
        d.text((x1 + 8, (y0 + y1) / 2), f"{a['comprimento_m']:.1f} m", font=_fonte(22), fill=WARM, anchor="lm")
    d.text((MARGIN, MARGIN), "Planta esquemática", font=_fonte(44), fill=INK, anchor="lm")
    d.text((MARGIN, H - 60), "vinco.arquitetura", font=_fonte(24), fill=WARM, anchor="lm")
    d.text((W - MARGIN, H - 60), "estudo conceitual, sem escala", font=_fonte(24), fill=WARM, anchor="rm")
    img.save(destino / "planta.png")
    return dados


def run(project: Path) -> None:
    project = Path(project)
    brief = json.loads((project / "00-brief" / "brief.json").read_text(encoding="utf-8-sig"))
    desenhar_planta(brief, project / "01-planta")
