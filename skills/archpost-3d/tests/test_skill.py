import re
from pathlib import Path

import pipeline

RAIZ = Path(__file__).resolve().parents[1]
SKILL = (RAIZ / "SKILL.md").read_text(encoding="utf-8") if (RAIZ / "SKILL.md").is_file() else ""


def test_front_matter():
    assert SKILL.startswith("---\n")
    cabecalho = SKILL.split("---")[1]
    assert re.search(r"^name: archpost-3d$", cabecalho, re.M)
    assert re.search(r"^description: .{40,}", cabecalho, re.M)


def test_referencias_citadas_existem():
    citadas = re.findall(r"\(references/etapas/([\w.-]+\.md)\)", SKILL)
    assert citadas, "SKILL.md precisa citar as referências por etapa"
    for nome in citadas:
        assert (RAIZ / "references" / "etapas" / nome).is_file(), nome


def test_toda_etapa_tem_referencia_citada():
    for stage in pipeline.STAGES:
        assert f"references/etapas/{stage.id:02d}-{stage.slug}.md" in SKILL, stage.slug


def test_instrucoes_chave_presentes():
    for trecho in ("pipeline.py init", "estudo conceitual", "autoriz", "caminho-blender.txt"):
        assert trecho in SKILL, trecho
