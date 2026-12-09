"""Geometria pura (sem bpy) da casa greco-goiana. Unidades em metros, Z para cima."""
from __future__ import annotations

from math import cos, pi, sin
from typing import List, Tuple

Vert = Tuple[float, float, float]
Malha = Tuple[List[Vert], List[Tuple[int, ...]]]

PE_DIREITO = 2.8
ESPESSURA = 0.2


def _caixa(x: float, y: float, z: float, dx: float, dy: float, dz: float) -> Malha:
    v = [(x, y, z), (x + dx, y, z), (x + dx, y + dy, z), (x, y + dy, z),
         (x, y, z + dz), (x + dx, y, z + dz), (x + dx, y + dy, z + dz), (x, y + dy, z + dz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return v, f


def _prisma(x: float, y: float, z: float, raio: float, altura: float, lados: int = 8) -> Malha:
    base = [(x + raio * cos(2 * pi * i / lados), y + raio * sin(2 * pi * i / lados), z) for i in range(lados)]
    topo = [(px, py, z + altura) for px, py, _ in base]
    faces = [tuple(range(lados - 1, -1, -1)), tuple(range(lados, 2 * lados))]
    faces += [(i, (i + 1) % lados, lados + (i + 1) % lados, lados + i) for i in range(lados)]
    return base + topo, faces


def parede(x: float, y: float, comprimento: float, altura: float = PE_DIREITO,
           espessura: float = ESPESSURA) -> Malha:
    return _caixa(x, y, 0.0, comprimento, espessura, altura)


def platibanda(comprimento: float, altura: float = 0.6, x: float = 0.0, y: float = 0.0,
               z: float = PE_DIREITO, espessura: float = ESPESSURA) -> Malha:
    return _caixa(x, y, z, comprimento, espessura, altura)


def coluna(altura: float, diametro: float = 0.3, x: float = 0.0, y: float = 0.0) -> Malha:
    return _prisma(x, y, 0.0, diametro / 2, altura)


def balaustre(altura: float = 0.8, x: float = 0.0, y: float = 0.0, z: float = 0.0) -> Malha:
    return _prisma(x, y, z, 0.05, altura, lados=6)


def frontao(largura: float, altura: float, x: float = 0.0, y: float = 0.0, z: float = PE_DIREITO) -> Malha:
    v = [(x, y, z), (x + largura, y, z), (x + largura / 2, y, z + altura),
         (x, y + ESPESSURA, z), (x + largura, y + ESPESSURA, z), (x + largura / 2, y + ESPESSURA, z + altura)]
    f = [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]
    return v, f


def janela_vao(largura: float, altura: float, x: float = 0.0, y: float = 0.0, z: float = 0.9) -> Malha:
    return _caixa(x, y, z, largura, ESPESSURA + 0.02, altura)


def _paredes_do_ambiente(a: dict) -> List[Tuple[str, Malha]]:
    x, y, w, c = a["x_m"], a["y_m"], a["largura_m"], a["comprimento_m"]
    nome = a["nome"]
    return [
        (f"Parede {nome} sul", parede(x, y, w)),
        (f"Parede {nome} norte", parede(x, y + c - ESPESSURA, w)),
        (f"Parede {nome} oeste", _caixa(x, y + ESPESSURA, 0.0, ESPESSURA, c - 2 * ESPESSURA, PE_DIREITO)),
        (f"Parede {nome} leste", _caixa(x + w - ESPESSURA, y + ESPESSURA, 0.0, ESPESSURA,
                                        c - 2 * ESPESSURA, PE_DIREITO)),
    ]


def montar_casa(planta: dict) -> List[Tuple[str, Malha]]:
    objetos: List[Tuple[str, Malha]] = []
    ambientes = planta["ambientes"]
    for a in ambientes:
        objetos.append((f"Piso {a['nome']}", _caixa(a["x_m"], a["y_m"], -0.1, a["largura_m"], a["comprimento_m"], 0.1)))
        objetos.extend(_paredes_do_ambiente(a))
    x0 = min(a["x_m"] for a in ambientes)
    y0 = min(a["y_m"] for a in ambientes)
    x1 = max(a["x_m"] + a["largura_m"] for a in ambientes)
    largura = x1 - x0
    objetos.append(("Platibanda fachada", platibanda(largura, x=x0, y=y0)))
    objetos.append(("Frontao fachada", frontao(min(3.0, largura), 0.9, x=x0 + (largura - min(3.0, largura)) / 2,
                                               y=y0, z=PE_DIREITO + 0.6)))
    n_colunas = max(2, int(largura // 2.5) + 1)
    passo = (largura - 0.3) / (n_colunas - 1)
    for i in range(n_colunas):
        objetos.append((f"Coluna {i + 1}", coluna(PE_DIREITO, 0.3, x=x0 + 0.15 + i * passo, y=y0 - 0.2)))
    n_balaustres = max(3, int(largura / 0.3))
    for i in range(n_balaustres):
        objetos.append((f"Balaustre {i + 1}", balaustre(0.4, x=x0 + 0.1 + i * (largura - 0.2) / (n_balaustres - 1),
                                                         y=y0 + 0.1, z=PE_DIREITO + 0.6)))
    return objetos
