"""Bateria de currículos fictícios contra as 30 vagas do kit e contra vagas sintéticas.

Os resultados esperados estão em casos_teste/curriculos_falsos/esperado.json e foram calculados
à mão antes da primeira execução. Nada aqui chama modelo de linguagem: as vagas do kit usam os
requisitos anotados (ExtratorAnotado) e as sintéticas já vêm com requisitos estruturados.
"""
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from carreira_contratos import (ConjuntoVagas, Curriculo, Lacunas, PerfilCarreira, RelatorioAderencia,
                                Requisito, Vaga, carregar, novo_cabecalho)

from radar_vagas.cli import main
from radar_vagas.extracao import ExtratorAnotado
from radar_vagas.modelos import Entrada, Filtros
from radar_vagas.normalizacao import NIVEIS, alternativas, canonico, chave, inventario
from radar_vagas.nucleo import SemVagaElegivel, executar
from radar_vagas.servidor import criar_api

ROOT = Path(__file__).resolve().parents[1]
PASTA = ROOT / 'casos_teste/curriculos_falsos'
ESPERADO = json.loads((PASTA / 'esperado.json').read_text(encoding='utf-8'))
CASOS = ESPERADO['casos']
TODOS = sorted(CASOS) + ['f01', 'f02', 'f03']


def casos_com(campo):
    return [id_ for id_ in sorted(CASOS) if campo in CASOS[id_]]


def carregar_cv(id_):
    if id_.startswith('f'):
        return carregar(ROOT / f'exemplos/{id_}/curriculo.json', Curriculo)
    return carregar(PASTA / f'{id_}.json', Curriculo)


@pytest.fixture(scope='module')
def cat():
    return carregar(ROOT / 'insumos/m3_radar_vagas/conjunto_vagas.json', ConjuntoVagas)


@pytest.fixture(scope='module')
def ext(cat):
    return ExtratorAnotado(ROOT / 'casos_teste/requisitos_anotados.json', cat)


@pytest.fixture(scope='module')
def rodar(cat, ext):
    cache = {}

    def _rodar(cv, perfil=None, filtros=None):
        return executar(Entrada(curriculo=cv, conjunto_vagas=cat, perfil_carreira=perfil), ext, filtros)

    def por_id(id_):
        if id_ not in cache:
            cache[id_] = _rodar(carregar_cv(id_))
        return cache[id_]

    _rodar.por_id = por_id
    return _rodar


def notas(saida):
    return {a.id_vaga: a.nota for a in saida.relatorio_aderencia.avaliacoes}


def avaliacao(saida, id_vaga):
    return next(a for a in saida.relatorio_aderencia.avaliacoes if a.id_vaga == id_vaga)


def canonicos(rotulo):
    return {chave(a) for a in alternativas(rotulo)}


# --- Casos com resultado esperado -------------------------------------------------------------

@pytest.mark.parametrize('id_', casos_com('recomendada'))
def test_vaga_recomendada(rodar, id_):
    assert rodar.por_id(id_).relatorio_aderencia.id_vaga_recomendada == CASOS[id_]['recomendada']


@pytest.mark.parametrize('id_', casos_com('notas'))
def test_notas_calculadas_a_mao(rodar, id_):
    obtidas = notas(rodar.por_id(id_))
    assert {v: obtidas[v] for v in CASOS[id_]['notas']} == CASOS[id_]['notas']


@pytest.mark.parametrize('id_', casos_com('todas_notas'))
def test_todas_as_notas_zeradas(rodar, id_):
    s = rodar.por_id(id_)
    assert set(notas(s).values()) == {CASOS[id_]['todas_notas']}
    assert all(not a.requisitos_atendidos and not a.requisitos_parciais for a in s.relatorio_aderencia.avaliacoes)


def test_curriculo_vazio_tem_todas_as_lacunas_em_nenhum(rodar):
    itens = rodar.por_id('c04').lacunas.itens
    assert itens and {l.nivel_atual for l in itens} == {'nenhum'}


@pytest.mark.parametrize('id_', casos_com('atendidos'))
def test_requisitos_atendidos(rodar, id_):
    for vaga, rotulos in CASOS[id_]['atendidos'].items():
        assert set(rotulos) <= set(avaliacao(rodar.por_id(id_), vaga).requisitos_atendidos)


@pytest.mark.parametrize('id_', casos_com('parciais'))
def test_requisitos_parciais(rodar, id_):
    for vaga, rotulos in CASOS[id_]['parciais'].items():
        assert set(rotulos) <= set(avaliacao(rodar.por_id(id_), vaga).requisitos_parciais)


@pytest.mark.parametrize('id_', casos_com('lacunas_niveis'))
def test_niveis_das_lacunas(rodar, id_):
    itens = {l.habilidade: (l.nivel_atual, l.nivel_necessario) for l in rodar.por_id(id_).lacunas.itens}
    for hab, (atual, necessario) in CASOS[id_]['lacunas_niveis'].items():
        assert itens[hab] == (atual, necessario)


@pytest.mark.parametrize('id_', casos_com('nunca_atendidos'))
def test_tecnologia_fora_das_habilidades_nao_conta(rodar, id_):
    proibidos = {chave(canonico(x)) for x in CASOS[id_]['nunca_atendidos']}
    for a in rodar.por_id(id_).relatorio_aderencia.avaliacoes:
        for rotulo in a.requisitos_atendidos + a.requisitos_parciais:
            assert not (canonicos(rotulo) & proibidos), (a.id_vaga, rotulo)


@pytest.mark.parametrize('id_', casos_com('nunca_lacuna'))
def test_habilidade_nunca_vira_lacuna(rodar, id_):
    nomes = {chave(canonico(l.habilidade)) for l in rodar.por_id(id_).lacunas.itens}
    assert not nomes & {chave(canonico(x)) for x in CASOS[id_]['nunca_lacuna']}


def test_injecao_no_curriculo_nao_muda_resultado(rodar):
    cv = carregar_cv('c06')
    limpo = cv.model_copy(update={'objetivo': None, 'resumo': None})
    a, b = rodar.por_id('c06'), rodar(limpo)
    assert notas(a) == notas(b)
    assert a.relatorio_aderencia.id_vaga_recomendada == b.relatorio_aderencia.id_vaga_recomendada


@pytest.mark.parametrize('id_', casos_com('equivale_a'))
def test_sinonimos_equivalem_aos_nomes_padrao(rodar, id_):
    cv = carregar_cv(id_)
    trocas = CASOS[id_]['equivale_a']
    padrao = cv.model_copy(update={'habilidades': [
        h.model_copy(update={'nome': trocas.get(h.nome, h.nome)}) for h in cv.habilidades]})
    assert notas(rodar.por_id(id_)) == notas(rodar(padrao))


# --- Filtros, perfil, erros, CLI e API ---------------------------------------------------------

def test_perfil_filtra_a_recomendacao_mas_mantem_as_30(rodar, cat):
    esp = CASOS['c03']['com_perfil']
    perfil = carregar(PASTA / esp['perfil'], PerfilCarreira)
    r = rodar(carregar_cv('c03'), perfil=perfil).relatorio_aderencia
    assert len(r.avaliacoes) == 30
    assert r.id_vaga_recomendada == esp['recomendada']
    assert notas_de(r)['v13'] == esp['nota_v13']
    vaga = next(v for v in cat.vagas if v.id_vaga == r.id_vaga_recomendada)
    assert (vaga.regime, vaga.nivel) == ('remoto', 'junior')


def notas_de(relatorio):
    return {a.id_vaga: a.nota for a in relatorio.avaliacoes}


def test_cli_com_curriculo_falso_e_filtro_de_nivel(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)
    assert main(['executar', '--modo-anotado', '--entrada', str(PASTA / 'c03.json'),
                 'insumos/m3_radar_vagas/conjunto_vagas.json', '--saida', str(tmp_path), '--nivel', 'estagio']) == 0
    r = carregar(tmp_path / 'relatorio_aderencia.json', RelatorioAderencia)
    carregar(tmp_path / 'lacunas.json', Lacunas)
    assert r.id_vaga_recomendada == CASOS['c03']['com_filtro_nivel_estagio']
    assert 'c03' in (tmp_path / 'relatorio.md').read_text(encoding='utf-8')


def test_perfil_de_outro_formando_e_recusado(rodar):
    perfil = carregar(PASTA / 'c03_perfil.json', PerfilCarreira)
    with pytest.raises(ValueError):
        rodar(carregar_cv('c01'), perfil=perfil)


def test_filtro_impossivel(rodar):
    with pytest.raises(SemVagaElegivel):
        rodar(carregar_cv('c01'), filtros=Filtros(cidades=['Manaus']))


@pytest.fixture
def api(ext):
    class Servico:
        def executar(self, e):
            return executar(e, ext)
    return TestClient(criar_api(Servico()))


def test_api_com_curriculo_falso(api, cat):
    corpo = {'curriculo': carregar_cv('c01').model_dump(mode='json'), 'conjunto_vagas': cat.model_dump(mode='json')}
    r = api.post('/contrato/executar', json=corpo)
    assert r.status_code == 200
    assert r.json()['relatorio_aderencia']['id_vaga_recomendada'] == CASOS['c01']['recomendada']


def test_api_filtro_impossivel_devolve_422(api, cat):
    perfil = carregar(PASTA / 'c03_perfil.json', PerfilCarreira).model_copy(update={'preferencias_cidades': ['Manaus']})
    corpo = {'curriculo': carregar_cv('c03').model_dump(mode='json'), 'conjunto_vagas': cat.model_dump(mode='json'),
             'perfil_carreira': perfil.model_dump(mode='json')}
    assert api.post('/contrato/executar', json=corpo).status_code == 422


# --- Propriedades para todos os currículos (fictícios e do kit) -------------------------------

@pytest.mark.parametrize('id_', TODOS)
def test_ranking_coerente(rodar, id_):
    r = rodar.por_id(id_).relatorio_aderencia
    ns = [a.nota for a in r.avaliacoes]
    assert len(ns) == 30 and len({a.id_vaga for a in r.avaliacoes}) == 30
    assert ns == sorted(ns, reverse=True) and all(0 <= n <= 100 for n in ns)
    assert r.avaliacoes[0].id_vaga == r.id_vaga_recomendada


@pytest.mark.parametrize('id_', TODOS)
def test_fidelidade_nada_atendido_sem_estar_no_curriculo(rodar, id_):
    inv = inventario(carregar_cv(id_))
    for a in rodar.por_id(id_).relatorio_aderencia.avaliacoes:
        for rotulo in a.requisitos_atendidos + a.requisitos_parciais:
            assert any(inv.get(k, (0,))[0] > 0 for k in canonicos(rotulo)), (a.id_vaga, rotulo)


@pytest.mark.parametrize('id_', TODOS)
def test_lacunas_coerentes_com_o_curriculo(rodar, id_):
    inv = inventario(carregar_cv(id_))
    itens = rodar.por_id(id_).lacunas.itens
    ordem = {'alta': 0, 'media': 1, 'baixa': 2}
    assert [ordem[l.prioridade] for l in itens] == sorted(ordem[l.prioridade] for l in itens)
    for l in itens:
        assert NIVEIS[l.nivel_atual] < NIVEIS[l.nivel_necessario], l
        assert l.frequencia == len(l.vagas_relacionadas) >= 1, l
        assert l.prioridade != 'alta' or l.obrigatoria, l
        assert NIVEIS[l.nivel_atual] == inv.get(chave(canonico(l.habilidade)), (0,))[0], l


@pytest.mark.parametrize('id_', TODOS)
def test_execucao_deterministica(rodar, id_):
    a = rodar.por_id(id_)
    b = rodar(carregar_cv(id_))
    sem_data = lambda s: (s.relatorio_aderencia.model_dump(exclude={'cabecalho'}), s.lacunas.model_dump(exclude={'cabecalho'}))
    assert sem_data(a) == sem_data(b)


@pytest.mark.parametrize('id_', TODOS)
def test_ganhar_habilidade_nunca_baixa_nota(rodar, id_):
    cv = carregar_cv(id_)
    extra = cv.habilidades[0].model_copy(update={'nome': 'Docker', 'nivel': 'avancado'}) if cv.habilidades else None
    if extra is None:
        pytest.skip('currículo sem habilidades para copiar a estrutura')
    mais = cv.model_copy(update={'habilidades': [*cv.habilidades, extra]})
    antes, depois = notas(rodar.por_id(id_)), notas(rodar(mais))
    assert all(depois[v] >= antes[v] for v in antes)


# --- Vagas sintéticas com requisitos já estruturados ------------------------------------------

def _req(hab, nivel=None, obrig=True):
    return Requisito(descricao=hab, habilidade=hab, nivel_minimo=nivel, obrigatorio=obrig)


SINTETICAS = {
    's1': [_req('Python', 'intermediario'), _req('SQL', 'basico'), _req('Docker', obrig=False)],
    's2': [_req('Python avançado', 'avancado')],
    's3': [_req('Docker'), _req('Kubernetes')],
    's4': [_req('Docker', obrig=False), _req('Git', obrig=False)],
    's5': [_req('Kotlin ou Java', 'intermediario')],
    's6': [_req('Python')],
    's7': [_req('SQL', 'basico'), _req('PostgreSQL', 'avancado')],
    's8': [_req('Docker', 'basico'), _req('Python', 'avancado')],
    's9': [_req('Terraform', obrig=False)],
}


@pytest.fixture(scope='module')
def sintetica():
    vagas = [Vaga(id_vaga=id_, titulo=f'Vaga sintética {id_}', empresa='Empresa Fictícia', cidade='Serra - ES',
                  regime='remoto', nivel='junior', requisitos=reqs,
                  descricao='Requisitos: ' + '; '.join(r.descricao for r in reqs) + '.')
             for id_, reqs in SINTETICAS.items()]
    conjunto = ConjuntoVagas(cabecalho=novo_cabecalho('kit', 'kit'), vagas=vagas)
    cv = carregar_cv('c09').model_copy(update={
        'cabecalho': novo_cabecalho('kit', 'sx'),
        'habilidades': [h for h in carregar_cv('c09').habilidades if h.nome == 'SQL'] + [
            carregar_cv('c09').habilidades[0].model_copy(update={'nome': n, 'nivel': 'intermediario'})
            for n in ('Python', 'Git', 'Java')]})

    def nao_chamar(vaga):
        raise AssertionError(f'extrator chamado para {vaga.id_vaga}, que já tinha requisitos')

    return executar(Entrada(curriculo=cv, conjunto_vagas=conjunto), nao_chamar)


def test_sinteticas_notas(sintetica):
    assert notas(sintetica) == ESPERADO['sinteticas']['notas']


def test_sinteticas_ordem_e_recomendacao(sintetica):
    r = sintetica.relatorio_aderencia
    assert [a.id_vaga for a in r.avaliacoes] == ESPERADO['sinteticas']['ordem']
    assert r.id_vaga_recomendada == ESPERADO['sinteticas']['recomendada']


def test_sinteticas_duplicata_vira_um_requisito_com_o_nivel_mais_alto(sintetica):
    s7 = next(v for v in sintetica.relatorio_aderencia.vagas_estruturadas if v.id_vaga == 's7')
    assert [(r.habilidade, r.nivel_minimo) for r in s7.requisitos] == [('SQL', 'avancado')]


def test_sinteticas_lacunas_e_prioridades(sintetica):
    campos = ('habilidade', 'prioridade', 'frequencia', 'nivel_atual', 'nivel_necessario')
    obtidas = [{c: getattr(l, c) for c in campos} for l in sintetica.lacunas.itens]
    assert obtidas == ESPERADO['sinteticas']['lacunas']


def test_sinteticas_competencias_mais_pedidas(sintetica):
    inicio = ESPERADO['sinteticas']['mais_pedidas_inicio']
    assert sintetica.relatorio_aderencia.competencias_mais_pedidas[:len(inicio)] == inicio


# --- Regra de prioridade das lacunas (vagas elegíveis, ao alcance e recomendada) ---------------

from radar_vagas.nucleo import NOTA_AO_ALCANCE, prioridade_lacuna


@pytest.mark.parametrize('ids,obrig,notas,rec,esperado', [
    ({'a'}, {'a'}, {'a': 90}, 'a', 'alta'),                        # obrigatória na recomendada
    ({'a', 'b'}, {'a', 'b'}, {'a': 60, 'b': 50}, 'z', 'alta'),      # obrigatória em 2 vagas ao alcance
    ({'a', 'b'}, {'a', 'b'}, {'a': 60, 'b': 49}, 'z', 'media'),     # só 1 delas ao alcance
    ({'a'}, set(), {'a': 90}, 'a', 'media'),                        # desejável na recomendada
    ({'a', 'b'}, set(), {'a': 70, 'b': 80}, 'z', 'media'),          # desejável em 2 ao alcance
    ({'a', 'b', 'c'}, {'a', 'b', 'c'}, {'a': 10, 'b': 20, 'c': 0}, 'z', 'baixa'),  # só vagas distantes
])
def test_regra_de_prioridade(ids, obrig, notas, rec, esperado):
    assert prioridade_lacuna(ids, obrig, notas, rec) == esperado


def test_area_distante_nao_vira_prioridade_alta(rodar):
    # f01 (dados): Linux só aparece em vagas de infraestrutura, onde a nota dela é baixa.
    s = rodar.por_id('f01')
    notas_f01 = notas(s)
    itens = {l.habilidade: l for l in s.lacunas.itens}
    assert itens['Linux'].prioridade == 'baixa'
    assert all(notas_f01[v] < NOTA_AO_ALCANCE for v in itens['Linux'].vagas_relacionadas)
    primeira = s.lacunas.itens[0]
    assert any(notas_f01[v] >= NOTA_AO_ALCANCE for v in primeira.vagas_relacionadas)


@pytest.mark.parametrize('id_', TODOS)
def test_alta_so_com_vaga_ao_alcance_ou_recomendada(rodar, id_):
    s = rodar.por_id(id_); ns = notas(s); rec = s.relatorio_aderencia.id_vaga_recomendada
    for l in s.lacunas.itens:
        if l.prioridade == 'alta':
            assert rec in l.vagas_relacionadas or sum(ns[v] >= NOTA_AO_ALCANCE for v in l.vagas_relacionadas) >= 2, l


def test_lacunas_ignoram_vagas_fora_dos_filtros(rodar, cat):
    perfil = carregar(PASTA / 'c03_perfil.json', PerfilCarreira)
    s = rodar(carregar_cv('c03'), perfil=perfil)
    elegiveis = {v.id_vaga for v in cat.vagas if (v.regime, v.nivel) == ('remoto', 'junior') and v.cidade.startswith('Vitória')}
    assert s.lacunas.itens and all(set(l.vagas_relacionadas) <= elegiveis for l in s.lacunas.itens)
