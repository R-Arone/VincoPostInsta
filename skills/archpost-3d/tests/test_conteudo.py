import json
import shutil
from pathlib import Path

import pytest
from PIL import Image

import conteudo

PRESET = {"visual": {"palette": {"paper": "#F4EEE3", "ink": "#31251E", "warm_gray": "#5B483A", "line": "#D4B7A4"}}}


def storyboard(origem="render"):
    return {
        "origem": origem,
        "legenda": "Uma casa greco-goiana pra morar bem.",
        "hashtags": ["#arquitetura"],
        "slides": [
            {"titulo": "Casa greco-goiana", "texto": "Platibanda e colunas.", "imagem": "06-render/fachada.png",
             "alt": "Fachada da casa"},
            {"titulo": "A varanda", "texto": "Sombra e conversa.", "imagem": "06-render/varanda.png",
             "alt": "Varanda da casa"},
        ],
    }


def textos(slide):
    return [layer["text"] for layer in slide["layers"] if layer["type"] == "text"]


def test_capa_tem_foto_em_sangria():
    comp = conteudo.montar_composicao(storyboard(), PRESET)
    primeira = comp["slides"][0]["layers"][0]
    assert primeira["type"] == "image" and primeira["box"] == [0, 0, 1080, 1350]
    assert primeira["path"] == "assets/06-render-fachada.png"


def test_rodape_estudo_conceitual_so_para_render():
    render = conteudo.montar_composicao(storyboard("render"), PRESET)
    foto = conteudo.montar_composicao(storyboard("foto"), PRESET)
    assert all("estudo conceitual" in textos(s) for s in render["slides"])
    assert all("estudo conceitual" not in textos(s) for s in foto["slides"])
    assert all("vinco.arquitetura" in textos(s) for s in render["slides"])


def test_slides_tem_alt():
    comp = conteudo.montar_composicao(storyboard(), PRESET)
    assert [s["alt"] for s in comp["slides"]] == ["Fachada da casa", "Varanda da casa"]


def preparar(tmp_path):
    for pasta in ("00-brief", "02-composicao", "06-render", "08-conteudo"):
        (tmp_path / pasta).mkdir()
    for nome in ("fachada", "varanda"):
        Image.new("RGB", (1080, 1350), "#887766").save(tmp_path / "06-render" / f"{nome}.png")
    (tmp_path / "02-composicao" / "storyboard.json").write_text(json.dumps(storyboard()), encoding="utf-8")


def test_run_gera_pngs_e_legenda(tmp_path):
    preparar(tmp_path)
    conteudo.run(tmp_path, pptx=False)
    assert Image.open(tmp_path / "08-conteudo" / "slides" / "01.png").size == (1080, 1350)
    legenda = (tmp_path / "08-conteudo" / "legenda.md").read_text(encoding="utf-8")
    assert "greco-goiana" in legenda and "#arquitetura" in legenda
    assert (tmp_path / "08-conteudo" / "composicao.json").is_file()


def test_run_imagem_inexistente_cita_arquivo(tmp_path):
    preparar(tmp_path)
    (tmp_path / "06-render" / "varanda.png").unlink()
    with pytest.raises(FileNotFoundError, match="varanda.png"):
        conteudo.run(tmp_path, pptx=False)


NODE_OK = shutil.which("node") and (Path(conteudo.ARCHPOST) / "node_modules").is_dir()


@pytest.mark.skipif(not NODE_OK, reason="node ou dependências da skill archpost ausentes")
def test_run_gera_pptx(tmp_path):
    preparar(tmp_path)
    conteudo.run(tmp_path, pptx=True)
    assert (tmp_path / "08-conteudo" / "post.pptx").stat().st_size > 1000


def test_imagens_com_mesmo_nome_em_pastas_diferentes_nao_colidem(tmp_path):
    preparar(tmp_path)
    (tmp_path / "07-acabamento" / "ia").mkdir(parents=True)
    Image.new("RGB", (1080, 1350), "#112233").save(tmp_path / "07-acabamento" / "ia" / "fachada.png")
    sb = storyboard()
    sb["slides"][1]["imagem"] = "07-acabamento/ia/fachada.png"
    (tmp_path / "02-composicao" / "storyboard.json").write_text(json.dumps(sb), encoding="utf-8")
    conteudo.run(tmp_path, pptx=False)
    comp = json.loads((tmp_path / "08-conteudo" / "composicao.json").read_text(encoding="utf-8"))
    caminhos = [s["layers"][0]["path"] for s in comp["slides"]]
    assert caminhos[0] != caminhos[1]
    assert Image.open(tmp_path / "08-conteudo" / caminhos[0]).getpixel((5, 5)) != \
        Image.open(tmp_path / "08-conteudo" / caminhos[1]).getpixel((5, 5))
