"""Etapa 07: prompt de acabamento fotográfico e verificação de que a geometria foi preservada."""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageFilter

TAMANHO = (540, 675)
LIMITE_BORDA = 40
TOLERANCIA_PX = 13  # MaxFilter: aceita deslocamento de até 6 px na escala reduzida


def gerar_prompt(brief: dict, camera: str) -> str:
    estilo = brief.get("estilo", "arquitetura residencial brasileira")
    return (
        f"Use o primeiro anexo (render do Blender, câmera {camera}) como referência para o enquadramento e "
        "para a posição de cada elemento. Use o segundo anexo, se houver, como referência fotográfica de cor, "
        "luz e acabamento.\n\n"
        "Preserve o ponto de vista, a perspectiva, os vãos, as esquadrias, a marcenaria, o mobiliário e a "
        f"circulação. Refine apenas as superfícies e a luz para obter uma fotografia de arquitetura no estilo {estilo}, "
        "com luz natural suave. Mantenha as sombras coerentes com as aberturas.\n\n"
        "Entregue uma única imagem vertical 4:5, sem texto. Se algum detalhe da arquitetura estiver ambíguo, "
        "preserve o que estiver visível no primeiro anexo.\n"
    )


def _bordas(caminho: Path) -> Image.Image:
    img = Image.open(caminho).convert("L").resize(TAMANHO)
    return img.filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > LIMITE_BORDA else 0)


def comparar_geometria(render: Path, ia: Path, limite: float = 0.12) -> dict:
    base = _bordas(render)
    outra = _bordas(ia).filter(ImageFilter.MaxFilter(TOLERANCIA_PX))
    b, o = base.tobytes(), outra.tobytes()
    total = sum(1 for v in b if v)
    if total == 0:
        return {"diferenca": 0.0, "aprovado": True}
    faltando = sum(1 for x, y in zip(b, o) if x and not y)
    diferenca = round(faltando / total, 4)
    return {"diferenca": diferenca, "aprovado": diferenca <= limite}


def run(project: Path) -> None:
    project = Path(project)
    pasta = project / "07-acabamento"
    pasta.mkdir(exist_ok=True)
    brief = json.loads((project / "00-brief" / "brief.json").read_text(encoding="utf-8-sig"))
    cameras = json.loads((project / "05-cameras" / "cameras.json").read_text(encoding="utf-8-sig"))
    nomes = [c["nome"] for c in cameras]
    blocos = [f"## {n}\n\n{gerar_prompt(brief, n)}" for n in nomes]
    (pasta / "prompt.md").write_text("# Prompts de acabamento\n\n" + "\n".join(blocos), encoding="utf-8")

    resultados = {}
    for n in nomes:
        ia, render = pasta / "ia" / f"{n}.png", project / "06-render" / f"{n}.png"
        if ia.is_file() and render.is_file():
            resultados[n] = comparar_geometria(render, ia)
    if not resultados:
        (pasta / "verificacao.json").write_text(
            json.dumps({"status": "aguardando imagem de IA"}, ensure_ascii=False), encoding="utf-8")
        return
    (pasta / "verificacao.json").write_text(
        json.dumps({"status": "verificado", "cameras": resultados}, ensure_ascii=False, indent=2), encoding="utf-8")
    reprovadas = [n for n, r in resultados.items() if not r["aprovado"]]
    if reprovadas:
        raise RuntimeError("A imagem de IA mudou a geometria em: " + ", ".join(reprovadas)
                           + ". Gere outra versão preservando paredes e vãos.")
