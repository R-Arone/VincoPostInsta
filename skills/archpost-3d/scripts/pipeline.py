"""Núcleo do pipeline 3D da Archpost: projetos, etapas, status e execução parcial."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
STATUS_VALIDOS = ("pendente", "feito", "falhou", "bloqueado")


@dataclass(frozen=True)
class Stage:
    id: int
    slug: str
    inputs: Tuple[str, ...]
    outputs: Tuple[str, ...]
    needs_blender: bool
    manual: bool

    @property
    def folder(self) -> str:
        return f"{self.id:02d}-{self.slug}"


STAGES: Tuple[Stage, ...] = (
    Stage(0, "brief", (), ("00-brief/brief.json",), False, True),
    Stage(1, "planta", ("00-brief/brief.json",),
          ("01-planta/planta.json", "01-planta/planta.png"), False, False),
    Stage(2, "composicao", ("00-brief/brief.json",),
          ("02-composicao/storyboard.json",), False, True),
    Stage(3, "modelo", ("01-planta/planta.json",),
          ("03-modelo/modelo.blend", "03-modelo/modelo.glb", "03-modelo/modelo.dae"), True, False),
    Stage(4, "componentes", ("03-modelo/modelo.blend",),
          ("04-componentes/escolhidos.json", "04-componentes/modelo-componentes.blend"), True, False),
    Stage(5, "cameras", ("03-modelo/modelo.blend",),
          ("05-cameras/cameras.json",), True, False),
    Stage(6, "render", ("05-cameras/cameras.json",),
          ("06-render/render.json",), True, False),
    Stage(7, "acabamento", ("06-render/render.json",),
          ("07-acabamento/prompt.md", "07-acabamento/verificacao.json"), False, False),
    Stage(8, "conteudo", ("02-composicao/storyboard.json",),
          ("08-conteudo/composicao.json", "08-conteudo/legenda.md"), False, False),
    Stage(9, "canva", ("08-conteudo/composicao.json",),
          ("09-canva/LEIA-ME.md",), False, True),
)
_BY_ID = {s.id: s for s in STAGES}


def stage_by_id(stage_id: int) -> Stage:
    if stage_id not in _BY_ID:
        raise ValueError(f"Etapa inexistente: {stage_id}. Use números de 0 a 9.")
    return _BY_ID[stage_id]


def _write_manifest(project: Path, data: dict) -> None:
    fd, tmp = tempfile.mkstemp(dir=project, prefix=".pipeline-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
        os.replace(tmp, project / "pipeline.json")
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def init_project(root: Path, slug: str, etapas: Optional[List[int]] = None) -> Path:
    if not SLUG_RE.match(slug or ""):
        raise ValueError(
            f"Nome de projeto inválido: {slug!r}. Use letras minúsculas sem acento, números e hífen."
        )
    ids = list(etapas) if etapas is not None else [s.id for s in STAGES]
    for stage_id in ids:
        stage_by_id(stage_id)
    project = Path(root) / slug
    if project.exists():
        raise FileExistsError(f"O projeto {slug} já existe em {project}. Nada foi alterado.")
    project.mkdir(parents=True)
    for stage in STAGES:
        (project / stage.folder).mkdir()
    _write_manifest(project, {
        "slug": slug,
        "etapas": ids,
        "status": {str(s.id): "pendente" for s in STAGES},
    })
    return project


def load_manifest(project: Path) -> dict:
    path = Path(project) / "pipeline.json"
    if not path.is_file():
        raise FileNotFoundError(f"Não encontrei pipeline.json em {project}.")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def missing_inputs(project: Path, stage_id: int) -> List[str]:
    stage = stage_by_id(stage_id)
    return [rel for rel in stage.inputs if not (Path(project) / rel).is_file()]


def mark_stage(project: Path, stage_id: int, status: str) -> None:
    stage_by_id(stage_id)
    if status not in STATUS_VALIDOS:
        raise ValueError(f"Status inválido: {status}. Use um de {', '.join(STATUS_VALIDOS)}.")
    data = load_manifest(project)
    data["status"][str(stage_id)] = status
    _write_manifest(Path(project), data)


def run_stages(project: Path, ids: List[int],
               runners: Dict[int, Callable[[Path], None]]) -> Dict[int, str]:
    project = Path(project)
    result: Dict[int, str] = {}
    for stage_id in ids:
        stage_by_id(stage_id)
        faltando = missing_inputs(project, stage_id)
        if faltando:
            print(f"Etapa {stage_id}: bloqueada. Faltam: {', '.join(faltando)}", file=sys.stderr)
            result[stage_id] = "bloqueado"
        elif stage_id not in runners:
            print(f"Etapa {stage_id}: sem executor automático; o agente faz esta etapa.", file=sys.stderr)
            result[stage_id] = "pendente"
        else:
            try:
                runners[stage_id](project)
                result[stage_id] = "feito"
            except Exception as error:  # noqa: BLE001 - registrar e seguir para a próxima etapa
                print(f"Etapa {stage_id}: falhou. {error}", file=sys.stderr)
                result[stage_id] = "falhou"
        mark_stage(project, stage_id, result[stage_id])
    return result


def _lazy(module: str, func: str) -> Callable[[Path], None]:
    """Importa o módulo só ao executar, para que um erro de import vire falha da etapa."""
    def runner(project: Path) -> None:
        getattr(__import__(module), func)(project)
    return runner


def default_runners() -> Dict[int, Callable[[Path], None]]:
    """Executores automáticos de cada etapa que tem script."""
    return {
        1: _lazy("planta", "run"), 3: _lazy("modelo", "run"), 4: _lazy("componentes", "run"),
        5: _lazy("cameras", "run_cameras"), 6: _lazy("cameras", "run_render"),
        7: _lazy("acabamento", "run"), 8: _lazy("conteudo", "run"),
    }


def _parse_ids(text: Optional[str]) -> Optional[List[int]]:
    return None if not text else [int(part) for part in text.split(",")]


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="pipeline.py")
    parser.add_argument("--raiz", default="projetos")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_init = sub.add_parser("init")
    p_init.add_argument("slug")
    p_init.add_argument("--etapas")
    p_status = sub.add_parser("status")
    p_status.add_argument("slug")
    p_mark = sub.add_parser("mark")
    p_mark.add_argument("slug")
    p_mark.add_argument("etapa", type=int)
    p_mark.add_argument("status")
    p_run = sub.add_parser("run")
    p_run.add_argument("slug")
    p_run.add_argument("--etapas")
    args = parser.parse_args(argv)
    try:
        if args.cmd == "init":
            print(init_project(Path(args.raiz), args.slug, _parse_ids(args.etapas)))
            return 0
        project = Path(args.raiz) / args.slug
        manifest = load_manifest(project)
        if args.cmd == "mark":
            mark_stage(project, args.etapa, args.status)
            return 0
        if args.cmd == "status":
            for stage in STAGES:
                marca = "*" if stage.id in manifest["etapas"] else " "
                print(f"{marca} {stage.id:02d} {stage.slug:<12} {manifest['status'][str(stage.id)]}")
            return 0
        ids = _parse_ids(args.etapas) or manifest["etapas"]
        result = run_stages(project, ids, default_runners())
        for stage_id, status in result.items():
            print(f"Etapa {stage_id}: {status}")
        return 0 if all(v in ("feito", "pendente") for v in result.values()) else 1
    except (ValueError, FileExistsError, FileNotFoundError) as error:
        print(f"Erro: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
