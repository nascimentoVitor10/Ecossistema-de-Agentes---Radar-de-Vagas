"""Modelo de linguagem roteirizado: devolve respostas predefinidas, sem acessar a rede.

Permite testar agentes, rotas e linha de comando de forma determinística. Cada chamada ao modelo consome a próxima resposta da lista.
"""

import json
from dataclasses import dataclass, field
from pathlib import Path

import pytest
from agno.db.sqlite import SqliteDb
from agno.models.base import Model
from agno.models.response import ModelResponse

from carreira_contratos import Curriculo, VagaAlvo, carregar
from exemplo_pitch.servico import Servico

EXEMPLOS = Path(__file__).resolve().parents[2] / "exemplos"


@dataclass
class ModeloRoteirizado(Model):
    id: str = "roteirizado"
    name: str = "ModeloRoteirizado"
    provider: str = "teste"
    respostas: list = field(default_factory=list)
    chamadas: int = 0

    def invoke(self, *args, **kwargs):
        self.chamadas += 1
        texto = self.respostas.pop(0) if self.respostas else "Sem resposta roteirizada."
        return ModelResponse(role="assistant", content=texto)

    async def ainvoke(self, *args, **kwargs):
        return self.invoke()

    def invoke_stream(self, *args, **kwargs):
        yield self.invoke()

    async def ainvoke_stream(self, *args, **kwargs):
        yield self.invoke()

    def _parse_provider_response(self, response, **kwargs):
        return response

    def _parse_provider_response_delta(self, response):
        return response


def rascunho(texto="Sou estudante de Sistemas de Informação e monitora de Banco de Dados.", evidencias=("Monitora de Banco de Dados", "SQL")):
    return json.dumps({
        "texto": texto,
        "pontos_destacados": ["SQL", "Análise de dados"],
        "afirmacoes": [{"texto": f"Afirmação sobre {e}", "evidencia": e} for e in evidencias],
    }, ensure_ascii=False)


@pytest.fixture
def cv() -> Curriculo:
    return carregar(EXEMPLOS / "f01" / "curriculo.json", Curriculo)


@pytest.fixture
def vaga() -> VagaAlvo:
    return carregar(EXEMPLOS / "f01" / "vaga_alvo.json", VagaAlvo)


@pytest.fixture
def fabrica(tmp_path):
    def criar(*respostas):
        modelo = ModeloRoteirizado(respostas=list(respostas))
        return Servico(modelo, SqliteDb(db_file=str(tmp_path / "teste.db"))), modelo
    return criar
