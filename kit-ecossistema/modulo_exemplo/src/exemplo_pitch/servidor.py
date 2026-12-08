"""Servidor AgentOS do módulo, com as rotas do contrato."""

from agno.os import AgentOS
from fastapi import FastAPI, HTTPException

from .modelos import ApresentacaoPessoal, Entrada, SessaoIniciada
from .servico import ErroFidelidade, SessaoInexistente, Servico


def criar_agent_os(servico: Servico, telemetria: bool = False) -> AgentOS:
    base = FastAPI(title="Módulo de exemplo: apresentação pessoal", version="1.0.0")

    @base.post("/contrato/executar", response_model=ApresentacaoPessoal, tags=["Contrato"])
    def executar(entrada: Entrada) -> ApresentacaoPessoal:
        try:
            return servico.executar(entrada.curriculo, entrada.vaga_alvo)
        except ErroFidelidade as e:
            raise HTTPException(status_code=422, detail={"erro": "fidelidade", "problemas": e.problemas})

    @base.post("/contrato/iniciar", response_model=SessaoIniciada, tags=["Contrato"])
    def iniciar(entrada: Entrada) -> SessaoIniciada:
        id_sessao, mensagem = servico.iniciar(entrada.curriculo, entrada.vaga_alvo)
        return SessaoIniciada(id_sessao=id_sessao, mensagem=mensagem)

    @base.get("/contrato/resultado/{id_sessao}", response_model=ApresentacaoPessoal, tags=["Contrato"])
    def resultado(id_sessao: str) -> ApresentacaoPessoal:
        try:
            return servico.resultado(id_sessao)
        except SessaoInexistente:
            raise HTTPException(status_code=404, detail="Sessão não encontrada ou não iniciada por /contrato/iniciar.")
        except ErroFidelidade as e:
            raise HTTPException(status_code=422, detail={"erro": "fidelidade", "problemas": e.problemas})

    return AgentOS(
        id="exemplo-pitch", name="Módulo de exemplo: apresentação pessoal",
        agents=[servico.conversador], base_app=base, telemetry=telemetria,
    )
