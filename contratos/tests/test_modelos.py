import json
from datetime import date, datetime

import pytest
from pydantic import ValidationError

from carreira_contratos import (
    DOCUMENTOS, AvaliacaoVaga, Cabecalho, ConjuntoVagas, Curriculo, DadosPessoais, Experiencia,
    Habilidade, Lacuna, Lacunas, PerfilCarreira, AreaRecomendada, PlanoEstudos,
    RegistroProgresso, RelatorioAderencia, TopicoEstudo, Vaga, carregar, identificar, novo_cabecalho, salvar,
)
from carreira_contratos.validar import main as validar_main

CAB = {"versao_contrato": "1.0", "modulo": "teste", "gerado_em": "2026-11-13T10:00:00-03:00", "id_formando": "f00"}


def vaga(id_vaga="v1"):
    return Vaga(id_vaga=id_vaga, titulo="Analista", empresa="Empresa", cidade="Serra", regime="hibrido",
                nivel="junior", descricao="Texto da vaga.")


def test_cabecalho_padrao():
    c = novo_cabecalho("radar_vagas", "f01")
    assert c.versao_contrato == "1.0" and c.modulo == "radar_vagas" and c.gerado_em.tzinfo is not None


def test_versao_errada_rejeitada():
    with pytest.raises(ValidationError):
        Cabecalho(**{**CAB, "versao_contrato": "2.0"})


def test_campo_extra_rejeitado():
    with pytest.raises(ValidationError):
        Lacunas.model_validate({"cabecalho": CAB, "itens": [], "observacao": "x"})


def test_curriculo_minimo_e_email():
    dp = {"nome": "Fulana", "email": "fulana@example.com", "cidade": "Serra"}
    Curriculo.model_validate({"cabecalho": CAB, "dados_pessoais": dp})
    with pytest.raises(ValidationError):
        Curriculo.model_validate({"cabecalho": CAB, "dados_pessoais": {**dp, "email": "sem-arroba"}})


def test_datas_ano_mes():
    base = dict(cargo="Estagiário", organizacao="Org", tipo="estagio")
    Experiencia(**base, inicio="2025-03", fim="2025-12")
    with pytest.raises(ValidationError):
        Experiencia(**base, inicio="2025-13")
    with pytest.raises(ValidationError):
        Experiencia(**base, inicio="2025-06", fim="2025-01")


def test_areas_em_ordem_decrescente():
    a = lambda c: AreaRecomendada(area=f"A{c}", compatibilidade=c, justificativa="j")
    base = dict(cabecalho=CAB, nome="N", area_escolhida="A", cargo_pretendido="C", nivel_pretendido="junior")
    PerfilCarreira(**base, areas_recomendadas=[a(0.9), a(0.5)])
    with pytest.raises(ValidationError):
        PerfilCarreira(**base, areas_recomendadas=[a(0.5), a(0.9)])


def test_ids_de_vaga_unicos():
    with pytest.raises(ValidationError):
        ConjuntoVagas(cabecalho=CAB, vagas=[vaga("v1"), vaga("v1")])


def test_relatorio_aderencia_coerente():
    av = lambda i, n: AvaliacaoVaga(id_vaga=i, nota=n, justificativa="j")
    base = dict(cabecalho=CAB, vagas_estruturadas=[vaga("v1"), vaga("v2")], justificativa_recomendacao="j")
    RelatorioAderencia(**base, avaliacoes=[av("v1", 80), av("v2", 40)], id_vaga_recomendada="v1")
    with pytest.raises(ValidationError):
        RelatorioAderencia(**base, avaliacoes=[av("v1", 40), av("v2", 80)], id_vaga_recomendada="v1")
    with pytest.raises(ValidationError):
        RelatorioAderencia(**base, avaliacoes=[av("v9", 80)], id_vaga_recomendada="v1")
    with pytest.raises(ValidationError):
        RelatorioAderencia(**base, avaliacoes=[av("v1", 80)], id_vaga_recomendada="v9")


def test_lacunas_por_prioridade():
    l = lambda p: Lacuna(habilidade="X", nivel_atual="nenhum", nivel_necessario="basico", prioridade=p, obrigatoria=True, frequencia=1)
    Lacunas(cabecalho=CAB, itens=[l("alta"), l("media"), l("baixa")])
    with pytest.raises(ValidationError):
        Lacunas(cabecalho=CAB, itens=[l("baixa"), l("alta")])


def test_plano_estudos_ordem_e_datas():
    t = lambda o: TopicoEstudo(ordem=o, habilidade="SQL", titulo="t", horas_estimadas=2)
    PlanoEstudos(cabecalho=CAB, horas_semanais=6, data_inicio=date(2026, 11, 16), data_prevista_conclusao=date(2026, 12, 20), topicos=[t(1), t(2)])
    with pytest.raises(ValidationError):
        PlanoEstudos(cabecalho=CAB, horas_semanais=6, data_inicio=date(2026, 11, 16), data_prevista_conclusao=date(2026, 12, 20), topicos=[t(1), t(3)])
    with pytest.raises(ValidationError):
        PlanoEstudos(cabecalho=CAB, horas_semanais=6, data_inicio=date(2026, 12, 20), data_prevista_conclusao=date(2026, 11, 16), topicos=[t(1)])


def test_habilidade_adquirida_exige_evidencia():
    h = Habilidade(nome="Docker", categoria="ferramenta", nivel="basico")
    with pytest.raises(ValidationError):
        RegistroProgresso(cabecalho=CAB, habilidades_adquiridas=[h])
    RegistroProgresso(cabecalho=CAB, habilidades_adquiridas=[h.model_copy(update={"evidencias": ["Exercícios 1 a 5 corretos"]})])


def test_salvar_e_carregar(tmp_path):
    doc = Lacunas(cabecalho=Cabecalho(**CAB), itens=[])
    arq = tmp_path / "lacunas.json"
    salvar(doc, arq)
    assert carregar(arq, Lacunas) == doc


def test_identificar_e_validador(tmp_path, capsys):
    doc = ConjuntoVagas(cabecalho=Cabecalho(**CAB), vagas=[vaga()])
    arq = tmp_path / "vagas.json"
    salvar(doc, arq)
    assert identificar(json.loads(arq.read_text())) == ["ConjuntoVagas"]
    assert validar_main([str(arq)]) == 0
    assert validar_main([str(arq), "--modelo", "Curriculo"]) == 1
    ruim = tmp_path / "ruim.json"
    ruim.write_text("{ não é json")
    assert validar_main([str(ruim)]) == 1
    assert "JSON inválido" in capsys.readouterr().out


def test_todos_os_documentos_tem_esquema():
    for nome, cls in DOCUMENTOS.items():
        esquema = cls.model_json_schema()
        assert "cabecalho" in esquema["properties"], nome
