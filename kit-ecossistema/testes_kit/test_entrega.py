"""Testes do conferidor de entrega com um repositório simulado."""

import shutil
import subprocess
from pathlib import Path

import pytest

from carreira_contratos.entrega import main, nome_arquivo, paginas_de_conteudo

KIT = Path(__file__).resolve().parent.parent


def montar_repo(raiz: Path, completo: bool = True) -> Path:
    repo = raiz / "repo"
    repo.mkdir()
    (repo / "README.md").write_text("Módulo orientador de carreira. " * 20, encoding="utf-8")
    (repo / "requirements.txt").write_text("agno==3.2.0\n", encoding="utf-8")
    (repo / ".env.exemplo").write_text("MODELO_LLM=\n", encoding="utf-8")
    (repo / ".gitignore").write_text(".env\n", encoding="utf-8")
    (repo / "casos_teste").mkdir()
    (repo / "casos_teste" / "casos.json").write_text("[]", encoding="utf-8")
    (repo / "CHECKLIST.md").write_text("- [x] Ler o enunciado\n- [x] Entregar\n", encoding="utf-8")
    (repo / "relatorio").mkdir()
    shutil.copy(KIT / "relatorio" / "relatorio.typ", repo / "relatorio" / "relatorio.typ")
    shutil.copy(KIT / "relatorio" / "previa_do_modelo.pdf", repo / "relatorio" / "relatorio.pdf")
    for idf in ("f01", "f02", "f03") if completo else ("f01",):
        (repo / "saidas" / idf).mkdir(parents=True)
        shutil.copy(KIT / "exemplos" / idf / "perfil_carreira.json", repo / "saidas" / idf / "perfil_carreira.json")
    return repo


def test_nome_arquivo():
    assert nome_arquivo("PlanoPreparacaoEntrevista") == "plano_preparacao_entrevista.json"
    assert nome_arquivo("Lacunas") == "lacunas.json"


def test_paginas_do_modelo():
    pytest.importorskip("pypdf")
    assert paginas_de_conteudo(KIT / "relatorio" / "previa_do_modelo.pdf") == 4


def test_entrega_completa(tmp_path, capsys):
    pytest.importorskip("pypdf")
    repo = montar_repo(tmp_path)
    assert main(["orientador_carreira", "--kit", str(KIT), "--repositorio", str(repo)]) == 0
    assert "Tudo pronto" in capsys.readouterr().out


def test_faltam_saidas_e_env(tmp_path, capsys):
    repo = montar_repo(tmp_path, completo=False)
    (repo / ".gitignore").write_text("", encoding="utf-8")
    assert main(["orientador_carreira", "--kit", str(KIT), "--repositorio", str(repo)]) == 1
    saida = capsys.readouterr().out
    assert "saidas/f02: faltam perfil_carreira.json" in saida and ".env não está no .gitignore" in saida


def test_env_rastreado_pelo_git(tmp_path, capsys):
    if shutil.which("git") is None:
        pytest.skip("git indisponível")
    repo = montar_repo(tmp_path)
    (repo / ".env").write_text("CHAVE=123\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    subprocess.run(["git", "add", "-f", ".env"], cwd=repo, check=True)
    assert main(["orientador_carreira", "--kit", str(KIT), "--repositorio", str(repo)]) == 1
    assert "O arquivo .env está no repositório" in capsys.readouterr().out


def test_saida_fora_do_contrato(tmp_path, capsys):
    repo = montar_repo(tmp_path)
    (repo / "saidas" / "f02" / "perfil_carreira.json").write_text("{}", encoding="utf-8")
    assert main(["orientador_carreira", "--kit", str(KIT), "--repositorio", str(repo)]) == 1
    assert "saidas/f02: 1 erro(s) de contrato" in capsys.readouterr().out


def test_agno_sem_versao_fixa(tmp_path, capsys):
    repo = montar_repo(tmp_path)
    (repo / "requirements.txt").write_text("agno\n", encoding="utf-8")
    assert main(["orientador_carreira", "--kit", str(KIT), "--repositorio", str(repo)]) == 1
    assert "Versão do Agno não está fixada" in capsys.readouterr().out


def test_comandos_da_fase_1_dos_checklists():
    import json
    import shlex

    from carreira_contratos.verificar import main as verificar_main

    for c in json.loads((KIT / "checklists" / "checklists.json").read_text(encoding="utf-8")):
        comando = next(i["comando"] for i in c["fases"][0]["itens"] if i["comando"] and i["comando"].startswith("carreira-verificar"))
        args = [a.replace("insumos/", str(KIT / "insumos") + "/").replace("exemplos/", str(KIT / "exemplos") + "/") for a in shlex.split(comando)[1:]]
        assert verificar_main(args) == 0, c["id"]
