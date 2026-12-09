import pytest

import blender_path


def _exe(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("", encoding="utf-8")
    return path


def test_prefere_variavel_de_ambiente(tmp_path):
    exe = _exe(tmp_path / "x" / "blender.exe")
    assert blender_path.find_blender(tmp_path, {"ARCHPOST_BLENDER": str(exe)}, lambda n: None) == exe


def test_usa_portatil_da_pasta(tmp_path):
    exe = _exe(tmp_path / "blender-portatil" / "blender.exe")
    assert blender_path.find_blender(tmp_path, {}, lambda n: None) == exe


def test_usa_which(tmp_path):
    exe = _exe(tmp_path / "bin" / "blender.exe")
    assert blender_path.find_blender(tmp_path, {}, lambda n: str(exe)) == exe


def test_le_caminho_blender_txt_com_aspas(tmp_path):
    exe = _exe(tmp_path / "outro" / "blender.exe")
    (tmp_path / "caminho-blender.txt").write_text(f'"{exe}"\n', encoding="utf-8")
    assert blender_path.find_blender(tmp_path, {}, lambda n: None) == exe


def test_erro_claro_quando_nao_acha(tmp_path):
    with pytest.raises(blender_path.BlenderNaoEncontrado, match="caminho-blender.txt"):
        blender_path.find_blender(tmp_path, {}, lambda n: None)
