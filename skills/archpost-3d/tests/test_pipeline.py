import json

import pytest

import pipeline


def test_init_cria_pastas_e_manifesto(tmp_path):
    projeto = pipeline.init_project(tmp_path, "casa-teste", [3, 5])
    for stage in pipeline.STAGES:
        assert (projeto / f"{stage.id:02d}-{stage.slug}").is_dir()
    assert pipeline.load_manifest(projeto)["etapas"] == [3, 5]


@pytest.mark.parametrize("slug", ["Casa Ação!", "../fora", ""])
def test_init_recusa_slug_invalido(tmp_path, slug):
    with pytest.raises(ValueError):
        pipeline.init_project(tmp_path, slug)


def test_init_nao_sobrescreve(tmp_path):
    projeto = pipeline.init_project(tmp_path, "casa-teste", [1])
    with pytest.raises(FileExistsError):
        pipeline.init_project(tmp_path, "casa-teste", [2])
    assert pipeline.load_manifest(projeto)["etapas"] == [1]


def test_missing_inputs_lista_arquivos(tmp_path):
    projeto = pipeline.init_project(tmp_path, "casa-teste")
    assert pipeline.missing_inputs(projeto, 3) == ["01-planta/planta.json"]


def test_run_stage_sem_entrada_fica_bloqueada(tmp_path):
    projeto = pipeline.init_project(tmp_path, "casa-teste")
    chamadas = []
    resultado = pipeline.run_stages(projeto, [3], {3: lambda p: chamadas.append(p)})
    assert resultado == {3: "bloqueado"}
    assert chamadas == []
    assert pipeline.load_manifest(projeto)["status"]["3"] == "bloqueado"


def test_run_stage_falha_registra_e_continua(tmp_path):
    projeto = pipeline.init_project(tmp_path, "casa-teste")
    (projeto / "00-brief" / "brief.json").write_text("{}", encoding="utf-8")
    (projeto / "01-planta" / "planta.json").write_text("{}", encoding="utf-8")

    def falha(_):
        raise RuntimeError("boom")

    resultado = pipeline.run_stages(projeto, [1, 2], {1: falha, 2: lambda p: None})
    assert resultado == {1: "falhou", 2: "feito"}


def test_mark_stage_persiste(tmp_path):
    projeto = pipeline.init_project(tmp_path, "casa-teste")
    pipeline.mark_stage(projeto, 2, "feito")
    assert json.loads((projeto / "pipeline.json").read_text(encoding="utf-8"))["status"]["2"] == "feito"


def test_cli_mark_atualiza_status(tmp_path):
    pipeline.init_project(tmp_path, "casa-teste")
    codigo = pipeline.main(["--raiz", str(tmp_path), "mark", "casa-teste", "2", "feito"])
    assert codigo == 0
    assert pipeline.load_manifest(tmp_path / "casa-teste")["status"]["2"] == "feito"


def test_cli_status_projeto_inexistente_nao_levanta(tmp_path, capsys):
    assert pipeline.main(["--raiz", str(tmp_path), "status", "nao-existe"]) == 2
    assert "pipeline.json" in capsys.readouterr().err


def test_executor_com_erro_de_import_nao_some_em_silencio(tmp_path, monkeypatch):
    import builtins
    real = builtins.__import__

    def falso(nome, *a, **k):
        if nome == "planta":
            raise ModuleNotFoundError("No module named 'PIL'", name="PIL")
        return real(nome, *a, **k)

    monkeypatch.setattr(builtins, "__import__", falso)
    runners = pipeline.default_runners()
    assert 1 in runners
    with pytest.raises(ModuleNotFoundError):
        runners[1](tmp_path)
