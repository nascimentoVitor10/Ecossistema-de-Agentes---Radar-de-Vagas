"""Tools do agente explicador, sem chamar o modelo: conteúdo correto e tamanho pequeno."""
import json
from pathlib import Path

import pytest
from carreira_contratos import ConjuntoVagas, Curriculo, PerfilCarreira, carregar

from radar_vagas.extracao import ExtratorAnotado
from radar_vagas.modelos import Entrada

ROOT = Path(__file__).resolve().parents[1]
# Limite de tokens por minuto da camada gratuita do Groq para o modelo sugerido: 8 mil.
# Aproximação conservadora: 1 token a cada 3 caracteres.
LIMITE_CARACTERES = 3 * 2500


@pytest.fixture
def sv(monkeypatch, tmp_path):
    monkeypatch.chdir(ROOT)
    monkeypatch.setenv('GROQ_API_KEY', 'chave-falsa-sem-rede')
    monkeypatch.setenv('MODELO_LLM', 'groq:openai/gpt-oss-120b')
    monkeypatch.setenv('BANCO_SQLITE', str(tmp_path / 'radar.db'))
    from radar_vagas.cli import servico
    s = servico()
    cat = carregar('insumos/m3_radar_vagas/conjunto_vagas.json', ConjuntoVagas)
    s.extrator = ExtratorAnotado('casos_teste/requisitos_anotados.json', cat)
    s.executar(Entrada(curriculo=carregar('exemplos/f01/curriculo.json', Curriculo), conjunto_vagas=cat,
                       perfil_carreira=carregar('exemplos/f01/perfil_carreira.json', PerfilCarreira)))
    return s


def test_resumo_pequeno_e_completo(sv):
    texto = sv.resumo()
    assert len(texto) < LIMITE_CARACTERES
    r = json.loads(texto)
    assert r['id_formando'] == 'f01' and len(r['ranking']) == 30
    assert r['vaga_recomendada'] in r['ranking'][0] or 'elegível' in next(l for l in r['ranking'] if r['vaga_recomendada'] in l)
    assert any('fora dos filtros' in l for l in r['ranking'])


def test_ver_vaga_traz_a_conta(sv):
    v = json.loads(sv.ver_vaga('v25'))
    assert v['id_vaga'] == 'v25' and v['requisitos'] and 'peso 3' in v['regra_da_nota']
    assert set(v) >= {'atendidos', 'parciais', 'faltantes', 'nota', 'posicao'}
    assert len(sv.ver_vaga('v25')) < LIMITE_CARACTERES


def test_ver_lacunas(sv):
    l = json.loads(sv.ver_lacunas(limite=5))
    assert len(l['lacunas']) == 5 and l['total'] >= 5


def test_erros_viram_texto_para_o_modelo(sv):
    assert sv.ver_vaga('v99').startswith('Erro')
    assert sv.resumo('../../etc').startswith('Erro')
    assert sv.resumo('f99').startswith('Erro')


def test_le_resultados_prontos_de_saidas(sv):
    r = json.loads(sv.resumo('f02'))
    assert r['id_formando'] == 'f02' and r['vaga_recomendada']


def test_contexto_do_explicador_cabe_no_limite(sv):
    # Instruções + estado da sessão com o resumo: o que vai em todo pedido ao modelo.
    fixo = '\n'.join(sv.conversador.instructions) + json.dumps({'resumo': sv.resumo_dict()}, ensure_ascii=False)
    assert len(fixo) < LIMITE_CARACTERES
