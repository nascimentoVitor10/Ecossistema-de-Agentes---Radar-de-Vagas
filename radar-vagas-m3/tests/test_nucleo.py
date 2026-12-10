import json
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from carreira_contratos import Curriculo, ConjuntoVagas, PerfilCarreira, Requisito, carregar, Vaga
from radar_vagas.modelos import Entrada,Filtros
from radar_vagas.normalizacao import canonico,inventario
from radar_vagas.nucleo import executar,avaliar,normalizar,comparar_requisito,consolidar,SemVagaElegivel,elegivel,frequencias
from radar_vagas.extracao import ExtratorAnotado,validar_evidencias,conjunto_textos
from radar_vagas.servidor import criar_api
from radar_vagas.cli import main

ROOT=Path(__file__).resolve().parents[1]
@pytest.fixture
def cat():return carregar(ROOT/'insumos/m3_radar_vagas/conjunto_vagas.json',ConjuntoVagas)
@pytest.fixture
def ext(cat):return ExtratorAnotado(ROOT/'casos_teste/requisitos_anotados.json',cat)
@pytest.fixture
def entrada(cat):return Entrada(curriculo=carregar(ROOT/'exemplos/f01/curriculo.json',Curriculo),conjunto_vagas=cat)

def req(h,n=None,o=True):return Requisito(descricao=h,habilidade=h,nivel_minimo=n,obrigatorio=o)

@pytest.mark.parametrize('origem,esperado',[('PostgreSQL','SQL'),('Python avançado','Python'),('REDES TCP/IP','Redes de computadores'),('PowerBI','Power BI'),('Django','Django')])
def test_alias(origem,esperado):assert canonico(origem)==esperado

@pytest.mark.parametrize('origem,esperado',[('atendimento_ao_usuario','Atendimento ao usuário'),('banco de dados relacionais','SQL'),('power_bi','Power BI'),('Noções de AWS','AWS'),('Fundamentos de estatística','Estatística'),('Conhecimento em Linux','Linux')])
def test_alias_variacoes_do_modelo(origem,esperado):assert canonico(origem)==esperado

def test_sublinhado_casa_com_o_curriculo(entrada):
    inv=inventario(entrada.curriculo.model_copy(update={'habilidades':[h.model_copy(update={'nome':'Trabalho em equipe'}) for h in entrada.curriculo.habilidades[:1]]}))
    assert float(comparar_requisito(req('trabalho_em_equipe'),inv)[0])==1

@pytest.mark.parametrize('h,n,esperado',[('Python','intermediario',1),('Python','avancado',2/3),('Docker','basico',0),('Python ou Java','basico',1),('Inglês','intermediario',1),('SQL',None,1)])
def test_comparacao(entrada,h,n,esperado):assert float(comparar_requisito(req(h,n),inventario(entrada.curriculo))[0])==pytest.approx(esperado)

def test_pesos(entrada,cat):
    v=cat.vagas[0].model_copy(update={'requisitos':[req('Python','intermediario'),req('Docker',o=False)]})
    a,_=avaliar(v,inventario(entrada.curriculo));assert a.nota==75

def test_duplicacao():assert len(normalizar([req('SQL'),req('PostgreSQL','intermediario')]))==1

def test_prioridade():
    gaps=[('X',0,1,True,'a'),('X',0,2,True,'b'),('Y',0,1,False,'a')]; x,y=consolidar(gaps)
    assert (x.prioridade,x.frequencia,x.nivel_necessario,y.prioridade)==('alta',2,'intermediario','baixa')

def test_evidencia_inventada():
    with pytest.raises(ValueError):validar_evidencias([req('Kubernetes')],'Python básico')

def test_evidencia_valida():assert validar_evidencias([req('Python')],'Python básico')

def test_texto(cat, ext):
    p = ROOT / "insumos/m3_radar_vagas/vagas_texto/v01.txt"

    c = conjunto_textos(
        [("v01", p.read_text(encoding="utf-8-sig"))],
        "f01",
        ext,
        cat,
    )

    assert len(c.vagas) == 1
    assert c.vagas[0].regime == "hibrido"
    assert c.vagas[0].requisitos

def test_filtro_cidade(cat):assert elegivel(cat.vagas[0],Filtros(cidades=['Serra']))

def test_sem_elegivel(entrada,ext):
    with pytest.raises(SemVagaElegivel):executar(entrada,ext,Filtros(cidades=['Manaus']))

def test_filtro_mantem_todas(entrada,ext):
    s=executar(entrada,ext,Filtros(regimes=['presencial'],niveis=['junior']));r=s.relatorio_aderencia
    assert len(r.avaliacoes)==30 and next(v for v in r.vagas_estruturadas if v.id_vaga==r.id_vaga_recomendada).regime=='presencial'

def test_perfil_incompativel(entrada,ext):
    entrada.perfil_carreira=carregar(ROOT/'exemplos/f02/perfil_carreira.json',PerfilCarreira)
    with pytest.raises(ValueError):executar(entrada,ext)

@pytest.mark.parametrize('id_',['f01','f02','f03'])
def test_contrato(cat,ext,id_):
    e=Entrada(curriculo=carregar(ROOT/f'exemplos/{id_}/curriculo.json',Curriculo),conjunto_vagas=cat);s=executar(e,ext);r=s.relatorio_aderencia
    assert len(r.avaliacoes)==30 and r.cabecalho.id_formando==id_ and all(v.requisitos for v in r.vagas_estruturadas)
    assert r.avaliacoes[0].id_vaga==r.id_vaga_recomendada
    assert [a.nota for a in r.avaliacoes]==sorted([a.nota for a in r.avaliacoes],reverse=True)

def test_api(entrada,ext):
    class Servico:
        def executar(self,e):return executar(e,ext)
    c=TestClient(criar_api(Servico()));r=c.post('/contrato/executar',json=entrada.model_dump(mode='json'))
    assert r.status_code==200 and set(r.json())=={'relatorio_aderencia','lacunas'}
    assert c.post('/contrato/executar',json={}).status_code==422

def test_cli(tmp_path,monkeypatch):
    monkeypatch.chdir(ROOT)
    assert main(['executar','--modo-anotado','--entrada','exemplos/f01/curriculo.json','insumos/m3_radar_vagas/conjunto_vagas.json','--saida',str(tmp_path)])==0
    assert all((tmp_path/x).exists() for x in ['relatorio.md','relatorio_aderencia.json','lacunas.json'])
