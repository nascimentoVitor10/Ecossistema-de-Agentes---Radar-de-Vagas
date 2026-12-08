from fastapi import FastAPI, HTTPException
from .modelos import Entrada, Saida

def criar_api(servico):
    app=FastAPI(title='M3 — Radar de vagas',version='1.0.0')
    @app.post('/contrato/executar',response_model=Saida,tags=['Contrato'])
    def executar(entrada:Entrada)->Saida:
        try:return servico.executar(entrada)
        except ValueError as e:raise HTTPException(status_code=422,detail=str(e)) from e
        except Exception as e:raise HTTPException(status_code=503,detail='Falha ao executar o radar. Confira configuração e logs locais.') from e
    return app

def criar_agent_os(servico):
    from agno.os import AgentOS
    return AgentOS(id='radar-vagas',name='Módulo 3 — Radar de vagas',agents=[servico.conversador],workflows=[servico.workflow],base_app=criar_api(servico),telemetry=servico.cfg.telemetria)
