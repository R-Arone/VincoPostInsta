import json

import pytest

import blender_path
import modelo

PLANTA = {
    "lote": {"largura_m": 12.0, "comprimento_m": 30.0},
    "ambientes": [{"nome": "Sala", "x_m": 1, "y_m": 1, "largura_m": 5, "comprimento_m": 4, "area_m2": 20.0}],
}


def _sem_blender(tmp_path):
    return lambda: blender_path.find_blender(tmp_path, {}, lambda n: None)


def test_run_sem_blender_levanta_erro_claro(tmp_path):
    (tmp_path / "01-planta").mkdir()
    (tmp_path / "03-modelo").mkdir()
    (tmp_path / "01-planta" / "planta.json").write_text(json.dumps(PLANTA), encoding="utf-8")
    with pytest.raises(blender_path.BlenderNaoEncontrado, match="caminho-blender.txt"):
        modelo.run(tmp_path, finder=_sem_blender(tmp_path))


def test_run_grava_malhas_antes_de_chamar_blender(tmp_path):
    (tmp_path / "01-planta").mkdir()
    (tmp_path / "03-modelo").mkdir()
    (tmp_path / "01-planta" / "planta.json").write_text(json.dumps(PLANTA), encoding="utf-8")
    with pytest.raises(blender_path.BlenderNaoEncontrado):
        modelo.run(tmp_path, finder=_sem_blender(tmp_path))
    dados = json.loads((tmp_path / "03-modelo" / "malhas.json").read_text(encoding="utf-8"))
    assert any(item["nome"].startswith("Parede") for item in dados["objetos"])
