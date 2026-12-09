import elementos


def bbox(malha):
    verts, _ = malha
    xs, ys, zs = zip(*verts)
    return (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))


def test_parede_dimensoes():
    dx, dy, dz = bbox(elementos.parede(0, 0, 4, 2.8))
    assert (round(dx, 3), round(dy, 3), round(dz, 3)) == (4.0, 0.2, 2.8)


def test_coluna_altura():
    assert round(bbox(elementos.coluna(2.5))[2], 3) == 2.5


def test_frontao_e_balaustre_tem_geometria():
    for malha in (elementos.frontao(3.0, 0.8), elementos.balaustre(0.8), elementos.platibanda(4.0)):
        assert len(malha[0]) >= 4 and len(malha[1]) >= 1


PLANTA = {
    "lote": {"largura_m": 12.0, "comprimento_m": 30.0},
    "ambientes": [
        {"nome": "Sala", "x_m": 1, "y_m": 1, "largura_m": 5, "comprimento_m": 4, "area_m2": 20.0},
        {"nome": "Quarto", "x_m": 6, "y_m": 1, "largura_m": 4, "comprimento_m": 4, "area_m2": 16.0},
    ],
}


def test_montar_casa_tem_piso_parede_e_platibanda():
    nomes = [n for n, _ in elementos.montar_casa(PLANTA)]
    assert any(n.startswith("Piso") for n in nomes)
    assert any(n.startswith("Parede") for n in nomes)
    assert any(n.startswith("Platibanda") for n in nomes)
    assert any(n.startswith("Coluna") for n in nomes)


def test_nomes_unicos():
    nomes = [n for n, _ in elementos.montar_casa(PLANTA)]
    assert len(nomes) == len(set(nomes))


def test_malhas_sem_indices_invalidos():
    for nome, (verts, faces) in elementos.montar_casa(PLANTA):
        assert all(0 <= i < len(verts) for face in faces for i in face), nome
