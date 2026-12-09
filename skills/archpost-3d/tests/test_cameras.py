import json

import pytest

import blender_path
import cameras

PLANTA = {"lote": {"largura_m": 12.0, "comprimento_m": 30.0},
          "ambientes": [{"nome": "Sala", "x_m": 1, "y_m": 1, "largura_m": 5, "comprimento_m": 4, "area_m2": 20.0}]}


def cam(nome="fachada", lente=35.0):
    return {"nome": nome, "posicao": [6, -8, 1.6], "alvo": [6, 0, 1.6], "lente_mm": lente}


def test_camera_nome_repetido_recusado():
    with pytest.raises(ValueError, match="fachada"):
        cameras.validar_cameras([cam(), cam()])


@pytest.mark.parametrize("lente", [10.0, 120.0])
def test_lente_fora_da_faixa(lente):
    with pytest.raises(ValueError, match="lente"):
        cameras.validar_cameras([cam(lente=lente)])


def test_nome_precisa_ser_slug():
    with pytest.raises(ValueError, match="Fachada Principal"):
        cameras.validar_cameras([cam(nome="Fachada Principal")])


def test_cameras_padrao_validas():
    padrao = cameras.cameras_padrao(PLANTA)
    cameras.validar_cameras(padrao)
    assert [c["nome"] for c in padrao] == ["fachada", "varanda", "sala"]


def test_blend_prefere_componentes(tmp_path):
    (tmp_path / "03-modelo").mkdir()
    (tmp_path / "04-componentes").mkdir()
    (tmp_path / "03-modelo" / "modelo.blend").write_text("", encoding="utf-8")
    assert cameras.blend_para_render(tmp_path).name == "modelo.blend"
    (tmp_path / "04-componentes" / "modelo-componentes.blend").write_text("", encoding="utf-8")
    assert cameras.blend_para_render(tmp_path).name == "modelo-componentes.blend"


def test_run_cameras_sem_blender_grava_cameras_json_e_falha_claro(tmp_path):
    for pasta in ("01-planta", "03-modelo", "05-cameras"):
        (tmp_path / pasta).mkdir()
    (tmp_path / "01-planta" / "planta.json").write_text(json.dumps(PLANTA), encoding="utf-8")
    (tmp_path / "03-modelo" / "modelo.blend").write_text("", encoding="utf-8")
    finder = lambda: blender_path.find_blender(tmp_path, {}, lambda n: None)  # noqa: E731
    with pytest.raises(blender_path.BlenderNaoEncontrado, match="caminho-blender.txt"):
        cameras.run_cameras(tmp_path, finder=finder)
    assert (tmp_path / "05-cameras" / "cameras.json").is_file()
