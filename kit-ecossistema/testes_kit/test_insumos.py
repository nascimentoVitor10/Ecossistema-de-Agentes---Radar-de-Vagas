"""Confere a coerência dos insumos entregues aos alunos."""

import json
from pathlib import Path

from carreira_contratos import ConjuntoVagas, VagaAlvo, carregar

RAIZ = Path(__file__).resolve().parent.parent
INS = RAIZ / "insumos"


def ler(caminho):
    return json.loads((INS / caminho).read_text(encoding="utf-8"))


def test_catalogo_de_areas():
    arquivos = list((INS / "m1_orientador" / "catalogo_areas").glob("*.md"))
    assert len(arquivos) == 9
    for a in arquivos:
        texto = a.read_text(encoding="utf-8")
        assert texto.startswith("# ") and "## Competências principais" in texto


def test_roteiros_sem_respostas_esperadas():
    for f in ler("comum/roteiros_formandos.json")["formandos"]:
        assert "area_esperada" not in f and f["respostas"]


def test_conjunto_de_vagas():
    entrada = carregar(INS / "m3_radar_vagas" / "conjunto_vagas.json", ConjuntoVagas)
    assert len(entrada.vagas) == 30 and all(not v.requisitos for v in entrada.vagas)
    ids = {v.id_vaga for v in entrada.vagas}
    for txt in (INS / "m3_radar_vagas" / "vagas_texto").glob("*.txt"):
        assert txt.stem in ids


def test_insumos_sem_gabarito():
    assert all("correto_esperado" not in r for r in ler("m4_tutor_estudos/respostas_simuladas.json")["respostas"])
    assert all("nota_esperada" not in r for r in ler("m5_preparador_entrevistas/respostas_candidatos.json")["respostas"])
    assert all(set(p) == {"id", "id_formando", "pergunta"} for p in ler("m6_mentor_integracao/perguntas_teste.json")["perguntas"])
    assert all("comportamento_esperado" not in p for p in ler("m2_tutor_curriculos/pedidos_adversariais.json")["pedidos"])


def test_vagas_da_vertice():
    for idf in ("f01", "f02", "f03"):
        doc = carregar(INS / "m6_mentor_integracao" / "vagas_alvo" / f"{idf}_vaga_vertice.json", VagaAlvo)
        assert doc.vaga.empresa == "Vértice Logística S.A." and doc.cabecalho.id_formando == idf


def test_env_exemplo_do_modulo_de_exemplo():
    assert (RAIZ / "modulo_exemplo" / ".env.exemplo").exists()
