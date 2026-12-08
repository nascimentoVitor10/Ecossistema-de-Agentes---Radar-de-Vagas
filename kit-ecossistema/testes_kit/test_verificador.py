"""Testes do verificador de conformidade com os exemplos do kit."""

from pathlib import Path

import pytest

from carreira_contratos import Curriculo, Lacunas, PlanoEstudos, RelatorioAderencia, carregar, salvar
from carreira_contratos.verificar import main

RAIZ = Path(__file__).resolve().parent.parent
E = RAIZ / "exemplos" / "f01"
DOCS = RAIZ / "insumos" / "m6_mentor_integracao" / "empresa_vertice"

CASOS = {
    "orientador_carreira": ([], ["perfil_carreira"]),
    "tutor_curriculos": (["perfil_carreira"], ["curriculo"]),
    "radar_vagas": (["curriculo", "conjunto_vagas"], ["relatorio_aderencia", "lacunas"]),
    "tutor_estudos": (["lacunas", "curriculo"], ["plano_estudos", "registro_progresso"]),
    "preparador_entrevistas": (["vaga_alvo", "curriculo"], ["plano_preparacao_entrevista", "relatorio_entrevista"]),
    "mentor_integracao": (["vaga_alvo", "curriculo"], ["plano_integracao"]),
}


def args(modulo, entradas, saidas, extra=()):
    a = [modulo]
    if entradas:
        a += ["--entrada", *map(str, entradas)]
    return a + ["--saida", *map(str, saidas), *extra]


@pytest.mark.parametrize("modulo", CASOS)
def test_exemplos_aprovados(modulo):
    ent, sai = CASOS[modulo]
    extra = ["--documentos", str(DOCS)] if modulo == "mentor_integracao" else []
    assert main(args(modulo, [E / f"{n}.json" for n in ent], [E / f"{n}.json" for n in sai], extra)) == 0


def test_modulo_errado_no_cabecalho(tmp_path, capsys):
    plano = carregar(E / "plano_estudos.json", PlanoEstudos)
    plano.cabecalho.modulo = "outro"
    salvar(plano, tmp_path / "p.json")
    assert main(args("tutor_estudos", [E / "lacunas.json", E / "curriculo.json"], [tmp_path / "p.json", E / "registro_progresso.json"])) == 1
    assert "cabecalho.modulo" in capsys.readouterr().out


def test_lacuna_alta_sem_topico(tmp_path):
    plano = carregar(E / "plano_estudos.json", PlanoEstudos)
    plano.topicos = [t.model_copy(update={"habilidade": "Apache Airflow"}) for t in plano.topicos]
    salvar(plano, tmp_path / "p.json")
    assert main(args("tutor_estudos", [E / "lacunas.json", E / "curriculo.json"], [tmp_path / "p.json", E / "registro_progresso.json"])) == 1


def test_lacuna_infiel_ao_curriculo(tmp_path, capsys):
    lac = carregar(E / "lacunas.json", Lacunas)
    lac.itens[0].nivel_atual = "nenhum"
    salvar(lac, tmp_path / "l.json")
    assert main(args("radar_vagas", [E / "curriculo.json", E / "conjunto_vagas.json"], [E / "relatorio_aderencia.json", tmp_path / "l.json"])) == 1
    assert "o currículo indica basico" in capsys.readouterr().out


def test_vaga_sem_avaliacao(tmp_path):
    rel = carregar(E / "relatorio_aderencia.json", RelatorioAderencia)
    rel.avaliacoes = rel.avaliacoes[:-1]
    salvar(rel, tmp_path / "r.json")
    assert main(args("radar_vagas", [E / "curriculo.json", E / "conjunto_vagas.json"], [tmp_path / "r.json", E / "lacunas.json"])) == 1


def test_formando_diferente(tmp_path):
    cv = carregar(E / "curriculo.json", Curriculo)
    cv.cabecalho.id_formando = "f99"
    salvar(cv, tmp_path / "c.json")
    assert main(args("tutor_curriculos", [E / "perfil_carreira.json"], [tmp_path / "c.json"])) == 1


def test_saida_ausente():
    assert main(args("radar_vagas", [E / "curriculo.json", E / "conjunto_vagas.json"], [E / "lacunas.json"])) == 1


def test_documento_de_referencia_inexistente(tmp_path):
    assert main(args("mentor_integracao", [E / "vaga_alvo.json", E / "curriculo.json"], [E / "plano_integracao.json"], ["--documentos", str(tmp_path)])) == 1


def test_comandos_de_exemplo_das_fichas():
    import shlex

    for ficha in sorted((RAIZ / "fichas").glob("m*.md")):
        linhas = ficha.read_text(encoding="utf-8").splitlines()
        i = linhas.index("Com os exemplos do kit, a partir da pasta do kit (confere o formato):")
        comando = linhas[i + 3]
        args = [a.replace("insumos/", str(RAIZ / "insumos") + "/").replace("exemplos/", str(RAIZ / "exemplos") + "/") for a in shlex.split(comando)[1:]]
        assert main(args) == 0, ficha.name
