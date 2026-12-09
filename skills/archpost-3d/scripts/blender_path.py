"""Localiza o blender.exe, na mesma ordem do Renderizar.ps1."""
from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import Callable, Mapping, Optional


class BlenderNaoEncontrado(RuntimeError):
    pass


def _valid(candidate: Optional[str]) -> Optional[Path]:
    if not candidate:
        return None
    path = Path(candidate.strip().strip('"'))
    return path if path.is_file() else None


def find_blender(base: Path, env: Mapping[str, str],
                 which: Callable[[str], Optional[str]] = shutil.which) -> Path:
    base = Path(base)
    found = _valid(env.get("ARCHPOST_BLENDER"))
    if found:
        return found
    found = _valid(str(base / "blender-portatil" / "blender.exe"))
    if found:
        return found
    found = _valid(which("blender") or which("blender.exe"))
    if found:
        return found
    settings = base / "caminho-blender.txt"
    if settings.is_file():
        lines = settings.read_text(encoding="utf-8-sig").splitlines()
        found = _valid(lines[0] if lines else None)
        if found:
            return found
    raise BlenderNaoEncontrado(
        "Não encontrei o Blender. Escreva o caminho completo do blender.exe na primeira linha "
        f"de {settings} (ou defina ARCHPOST_BLENDER, ou coloque o Blender em blender-portatil)."
    )


def default_blender() -> Path:
    return find_blender(Path(__file__).resolve().parents[1], os.environ)
