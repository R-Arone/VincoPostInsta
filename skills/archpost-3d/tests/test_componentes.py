import pytest

import componentes

OK = {"nome": "Sofa", "url": "https://3dwarehouse.sketchup.com/model/abc", "autor": "Fulano",
      "licenca": "3D Warehouse General Model License", "arquivo": "sofa.dae", "altura_esperada_m": 0.9}


def test_item_valido_passa():
    componentes.validar_escolhidos([OK])


def test_item_sem_licenca_recusado():
    item = {k: v for k, v in OK.items() if k != "licenca"}
    with pytest.raises(ValueError, match="licenca"):
        componentes.validar_escolhidos([item])


def test_item_sem_url_recusado():
    item = {k: v for k, v in OK.items() if k != "url"}
    with pytest.raises(ValueError, match="url"):
        componentes.validar_escolhidos([item])


def test_item_com_formato_nao_suportado_recusado():
    with pytest.raises(ValueError, match="skp"):
        componentes.validar_escolhidos([dict(OK, arquivo="sofa.skp")])


def test_url_fora_do_3d_warehouse_nao_e_exigida_mas_precisa_ser_http():
    with pytest.raises(ValueError, match="url"):
        componentes.validar_escolhidos([dict(OK, url="sofa.dae")])


def test_escala_dentro_da_tolerancia():
    assert componentes.checar_escala(1.0, 0.9) is True


def test_escala_em_polegadas_reprovada():
    assert componentes.checar_escala(2.54, 1.0) is False
