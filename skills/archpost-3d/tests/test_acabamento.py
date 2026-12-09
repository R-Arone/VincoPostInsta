import json

import pytest
from PIL import Image, ImageDraw

import acabamento


def imagem(deslocamento=0, textura=False):
    img = Image.new("RGB", (1080, 1350), "#F4EEE3")
    d = ImageDraw.Draw(img)
    x = 200 + deslocamento
    d.rectangle([x, 300, x + 500, 1000], outline="black", width=12)
    d.rectangle([x + 100, 500, x + 250, 700], outline="black", width=10)
    if textura:
        for i in range(0, 1080, 40):
            d.line([i, 0, i, 1350], fill="#EFE7D8", width=1)
    return img


def salvar(tmp_path, nome, img):
    caminho = tmp_path / nome
    img.save(caminho)
    return caminho


def test_prompt_preserva_vaos_e_ponto_de_vista():
    texto = acabamento.gerar_prompt({"estilo": "greco-goiano"}, "fachada")
    assert "vãos" in texto and "ponto de vista" in texto and "fachada" in texto


def test_imagem_igual_aprovada(tmp_path):
    a = salvar(tmp_path, "a.png", imagem())
    r = acabamento.comparar_geometria(a, a)
    assert r["diferenca"] < 0.01 and r["aprovado"] is True


def test_textura_nova_sem_mexer_na_geometria_aprovada(tmp_path):
    a = salvar(tmp_path, "a.png", imagem())
    b = salvar(tmp_path, "b.png", imagem(textura=True))
    assert acabamento.comparar_geometria(a, b)["aprovado"] is True


def test_parede_deslocada_reprovada(tmp_path):
    a = salvar(tmp_path, "a.png", imagem())
    b = salvar(tmp_path, "b.png", imagem(deslocamento=120))
    r = acabamento.comparar_geometria(a, b)
    assert r["aprovado"] is False and r["diferenca"] > 0.12


def preparar(tmp_path, com_ia=None):
    for pasta in ("00-brief", "05-cameras", "06-render", "07-acabamento"):
        (tmp_path / pasta).mkdir()
    (tmp_path / "00-brief" / "brief.json").write_text(json.dumps({"estilo": "greco-goiano"}), encoding="utf-8")
    (tmp_path / "05-cameras" / "cameras.json").write_text(
        json.dumps([{"nome": "fachada", "posicao": [0, 0, 1], "alvo": [0, 1, 1], "lente_mm": 28}]), encoding="utf-8")
    (tmp_path / "06-render" / "render.json").write_text("{}", encoding="utf-8")
    imagem().save(tmp_path / "06-render" / "fachada.png")
    if com_ia is not None:
        (tmp_path / "07-acabamento" / "ia").mkdir()
        com_ia.save(tmp_path / "07-acabamento" / "ia" / "fachada.png")


def test_run_sem_ia_entrega_prompt(tmp_path):
    preparar(tmp_path)
    acabamento.run(tmp_path)
    assert "fachada" in (tmp_path / "07-acabamento" / "prompt.md").read_text(encoding="utf-8")
    ver = json.loads((tmp_path / "07-acabamento" / "verificacao.json").read_text(encoding="utf-8"))
    assert ver["status"] == "aguardando imagem de IA"


def test_run_ia_com_geometria_alterada_falha(tmp_path):
    preparar(tmp_path, com_ia=imagem(deslocamento=120))
    with pytest.raises(RuntimeError, match="fachada"):
        acabamento.run(tmp_path)
    ver = json.loads((tmp_path / "07-acabamento" / "verificacao.json").read_text(encoding="utf-8"))
    assert ver["cameras"]["fachada"]["aprovado"] is False
