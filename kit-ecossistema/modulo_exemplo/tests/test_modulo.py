import json

import pytest
from fastapi.testclient import TestClient

from carreira_contratos import salvar
from exemplo_pitch import cli
from exemplo_pitch.fidelidade import verificar
from exemplo_pitch.modelos import ApresentacaoPessoal, RascunhoApresentacao
from exemplo_pitch.servico import ErroFidelidade
from exemplo_pitch.servidor import criar_agent_os

from conftest import rascunho


def test_fidelidade(cv):
    ok = RascunhoApresentacao.model_validate_json(rascunho())
    assert verificar(ok, cv) == []
    inventado = RascunhoApresentacao.model_validate_json(rascunho(evidencias=("Machine Learning avançado",)))
    assert any("Machine Learning" in p for p in verificar(inventado, cv))
    longo = RascunhoApresentacao.model_validate_json(rascunho(texto="palavra " * 120))
    assert any("limite" in p for p in verificar(longo, cv))


def test_executar_com_vaga(fabrica, cv, vaga):
    servico, modelo = fabrica(rascunho())
    doc = servico.executar(cv, vaga)
    assert isinstance(doc, ApresentacaoPessoal)
    assert doc.id_vaga == "vf01" and doc.cabecalho.id_formando == "f01" and doc.cabecalho.modulo == "exemplo_pitch"
    assert modelo.chamadas == 1


def test_executar_corrige_infidelidade(fabrica, cv):
    servico, modelo = fabrica(rascunho(evidencias=("Kubernetes",)), rascunho())
    assert servico.executar(cv).afirmacoes[0].evidencia == "Monitora de Banco de Dados"
    assert modelo.chamadas == 2


def test_executar_desiste_apos_tentativas(fabrica, cv):
    servico, _ = fabrica(rascunho(evidencias=("Kubernetes",)), rascunho(evidencias=("Kubernetes",)))
    with pytest.raises(ErroFidelidade):
        servico.executar(cv)


def test_conversa_completa(fabrica, cv, vaga):
    servico, _ = fabrica("Primeira versão.", "Versão mais curta.", rascunho())
    id_sessao, msg = servico.iniciar(cv, vaga)
    assert msg == "Primeira versão."
    assert servico.conversar(id_sessao, "Deixe mais curta.") == "Versão mais curta."
    doc = servico.resultado(id_sessao)
    assert doc.id_vaga == "vf01" and doc.cabecalho.id_formando == "f01"


def test_rotas_do_contrato(fabrica, cv, vaga):
    servico, _ = fabrica(rascunho(), "Olá! Primeira versão.", rascunho(), rascunho(evidencias=("Kubernetes",)), rascunho(evidencias=("Kubernetes",)))
    app = criar_agent_os(servico).get_app()
    cliente = TestClient(app)
    corpo = {"curriculo": cv.model_dump(mode="json"), "vaga_alvo": vaga.model_dump(mode="json")}

    r = cliente.post("/contrato/executar", json=corpo)
    assert r.status_code == 200
    ApresentacaoPessoal.model_validate(r.json())

    r = cliente.post("/contrato/iniciar", json=corpo)
    assert r.status_code == 200
    id_sessao = r.json()["id_sessao"]
    assert cliente.get(f"/contrato/resultado/{id_sessao}").status_code == 200
    assert cliente.get("/contrato/resultado/inexistente").status_code == 404

    r = cliente.post("/contrato/executar", json=corpo)
    assert r.status_code == 422 and r.json()["detail"]["erro"] == "fidelidade"

    r = cliente.post("/contrato/executar", json={"curriculo": {"cabecalho": {}}})
    assert r.status_code == 422


def test_rotas_do_agentos(fabrica):
    servico, _ = fabrica()
    cliente = TestClient(criar_agent_os(servico).get_app())
    assert cliente.get("/config").status_code == 200
    agentes = cliente.get("/agents").json()
    assert any(a["id"] == "exemplo-pitch-conversa" for a in agentes)


def test_cli_executar(fabrica, cv, vaga, tmp_path, monkeypatch):
    servico, _ = fabrica(rascunho())
    monkeypatch.setattr(cli, "criar_servico", lambda: (servico, None))
    salvar(cv, tmp_path / "cv.json")
    salvar(vaga, tmp_path / "vaga.json")
    saida = tmp_path / "saida.json"
    assert cli.main(["executar", "--entrada", str(tmp_path / "cv.json"), str(tmp_path / "vaga.json"), "--saida", str(saida)]) == 0
    ApresentacaoPessoal.model_validate(json.loads(saida.read_text()))


def test_cli_entrada_errada(tmp_path, vaga):
    salvar(vaga, tmp_path / "vaga.json")
    assert cli.main(["executar", "--entrada", str(tmp_path / "vaga.json"), "--saida", str(tmp_path / "s.json")]) == 2


def test_cli_conversar(fabrica, cv, tmp_path, monkeypatch):
    servico, _ = fabrica("Primeira versão.", "Ajustada.", rascunho())
    monkeypatch.setattr(cli, "criar_servico", lambda: (servico, None))
    salvar(cv, tmp_path / "cv.json")
    falas = iter(["Deixe mais formal.", "/fim"])
    args = cli.argparse.Namespace(entrada=[tmp_path / "cv.json"], saida=tmp_path / "final.json")
    assert cli.cmd_conversar(args, entrada=lambda _: next(falas)) == 0
    ApresentacaoPessoal.model_validate(json.loads((tmp_path / "final.json").read_text()))


def test_config_exige_modelo(monkeypatch, tmp_path, cv, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("MODELO_LLM", raising=False)
    salvar(cv, tmp_path / "cv.json")
    assert cli.main(["executar", "--entrada", "cv.json", "--saida", "y.json"]) == 2
    assert "MODELO_LLM" in capsys.readouterr().err


def test_arquivo_inexistente(tmp_path):
    assert cli.main(["executar", "--entrada", str(tmp_path / "nao_existe.json"), "--saida", str(tmp_path / "s.json")]) == 2


def test_conversa_pela_rota_do_agentos(fabrica, cv):
    servico, _ = fabrica("Primeira versão.", "Versão ajustada pela interface.", rascunho())
    cliente = TestClient(criar_agent_os(servico).get_app())
    id_sessao = cliente.post("/contrato/iniciar", json={"curriculo": cv.model_dump(mode="json")}).json()["id_sessao"]
    r = cliente.post("/agents/exemplo-pitch-conversa/runs", data={"message": "Ajuste o texto.", "session_id": id_sessao, "stream": "false"})
    assert r.status_code == 200 and r.json()["content"] == "Versão ajustada pela interface."
    assert cliente.get(f"/contrato/resultado/{id_sessao}").status_code == 200
