import json

import pytest
from PIL import Image

import planta

LOTE = {"largura_m": 12.0, "comprimento_m": 30.0}


def amb(nome, x, y, w, c):
    return {"nome": nome, "x_m": x, "y_m": y, "largura_m": w, "comprimento_m": c}


def brief(ambientes):
    return {"lote": LOTE, "ambientes": ambientes}


def test_area_calculada(tmp_path):
    dados = planta.desenhar_planta(brief([amb("Sala", 0, 0, 4.0, 3.0)]), tmp_path)
    assert dados["ambientes"][0]["area_m2"] == 12.0
    assert json.loads((tmp_path / "planta.json").read_text(encoding="utf-8"))["ambientes"][0]["area_m2"] == 12.0


def test_sobreposicao_cita_nomes():
    with pytest.raises(ValueError, match="Sala.*Cozinha"):
        planta.validar_ambientes(LOTE, [amb("Sala", 0, 0, 4, 4), amb("Cozinha", 3, 3, 4, 4)])


def test_ambientes_encostados_nao_sao_sobreposicao():
    planta.validar_ambientes(LOTE, [amb("Sala", 0, 0, 4, 4), amb("Cozinha", 4, 0, 4, 4)])


def test_fora_do_lote_cita_nome():
    with pytest.raises(ValueError, match="Varanda"):
        planta.validar_ambientes(LOTE, [amb("Varanda", 10, 0, 4, 4)])


def test_png_1080x1350_com_conteudo(tmp_path):
    planta.desenhar_planta(brief([amb("Sala", 0, 0, 4, 3), amb("Quarto", 4, 0, 3, 3)]), tmp_path)
    img = Image.open(tmp_path / "planta.png")
    assert img.size == (1080, 1350)
    assert len(img.convert("RGB").getcolors(maxcolors=1_000_000)) > 5


def test_run_le_brief_e_grava_na_pasta_da_etapa(tmp_path):
    (tmp_path / "00-brief").mkdir()
    (tmp_path / "01-planta").mkdir()
    (tmp_path / "00-brief" / "brief.json").write_text(
        json.dumps(brief([amb("Sala", 0, 0, 4, 3)])), encoding="utf-8")
    planta.run(tmp_path)
    assert (tmp_path / "01-planta" / "planta.json").is_file()
    assert (tmp_path / "01-planta" / "planta.png").is_file()


def test_brief_sem_ambientes_da_erro_claro(tmp_path):
    with pytest.raises(ValueError, match="ao menos um ambiente"):
        planta.desenhar_planta({"lote": LOTE, "ambientes": []}, tmp_path)


def test_brief_sem_lote_da_erro_claro(tmp_path):
    with pytest.raises(ValueError, match="lote"):
        planta.desenhar_planta({"ambientes": [amb("Sala", 0, 0, 4, 3)]}, tmp_path)


def test_run_aceita_brief_salvo_com_bom_do_windows(tmp_path):
    (tmp_path / "00-brief").mkdir()
    (tmp_path / "01-planta").mkdir()
    texto = json.dumps(brief([amb("Sala", 0, 0, 4, 3)]))
    (tmp_path / "00-brief" / "brief.json").write_bytes(b"\xef\xbb\xbf" + texto.encode("utf-8"))
    planta.run(tmp_path)
    assert (tmp_path / "01-planta" / "planta.png").is_file()
