"""Teste opt-in de execução real (requer Agno, Groq e .env)."""
import os
from pathlib import Path
import pytest
from carreira_contratos import Curriculo,ConjuntoVagas,carregar
from radar_vagas.modelos import Entrada

@pytest.mark.skipif(os.getenv('RADAR_TESTE_LLM')!='1',reason='Integração real opt-in: RADAR_TESTE_LLM=1')
def test_agno_real():
    from radar_vagas.cli import servico
    from radar_vagas.servidor import criar_agent_os
    from fastapi.testclient import TestClient
    root=Path(__file__).resolve().parents[1]
    c=carregar(root/'insumos/m3_radar_vagas/conjunto_vagas.json',ConjuntoVagas)
    e=Entrada(curriculo=carregar(root/'exemplos/f01/curriculo.json',Curriculo),conjunto_vagas=c.model_copy(update={'vagas':c.vagas[:1]}))
    sv=servico();app=criar_agent_os(sv).get_app()
    with TestClient(app) as client:
        res=client.post('/contrato/executar',json=e.model_dump(mode='json'));assert res.status_code==200,res.text
        assert res.json()['relatorio_aderencia']['id_vaga_recomendada']=='v01'
