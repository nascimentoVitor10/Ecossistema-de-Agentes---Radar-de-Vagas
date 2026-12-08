"""Confere se todos os arquivos de exemplo do kit obedecem aos contratos."""

import json
from pathlib import Path

import pytest

from carreira_contratos import identificar

RAIZ = Path(__file__).resolve().parent.parent
ARQUIVOS = sorted((RAIZ / "exemplos").glob("*/*.json"))

ESPERADO = {
    "perfil_carreira": "PerfilCarreira", "conjunto_vagas": "ConjuntoVagas", "curriculo": "Curriculo", "vaga_alvo": "VagaAlvo", "lacunas": "Lacunas",
    "relatorio_aderencia": "RelatorioAderencia",
    "plano_estudos": "PlanoEstudos", "registro_progresso": "RegistroProgresso", "plano_preparacao_entrevista": "PlanoPreparacaoEntrevista",
    "relatorio_entrevista": "RelatorioEntrevista", "plano_integracao": "PlanoIntegracao",
}


def test_ha_exemplos():
    assert len(ARQUIVOS) >= 18


@pytest.mark.parametrize("arquivo", ARQUIVOS, ids=lambda a: f"{a.parent.name}/{a.name}")
def test_exemplo_valido(arquivo):
    assert identificar(json.loads(arquivo.read_text(encoding="utf-8"))) == [ESPERADO[arquivo.stem]]


@pytest.mark.parametrize("arquivo", ARQUIVOS, ids=lambda a: f"{a.parent.name}/{a.name}")
def test_id_formando_coerente(arquivo):
    dados = json.loads(arquivo.read_text(encoding="utf-8"))
    assert dados["cabecalho"]["id_formando"] == arquivo.parent.name
