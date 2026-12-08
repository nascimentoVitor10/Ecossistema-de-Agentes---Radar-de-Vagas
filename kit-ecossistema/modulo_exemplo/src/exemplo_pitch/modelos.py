"""Modelos próprios do módulo de exemplo.

ApresentacaoPessoal não faz parte do contrato do ecossistema: existe apenas para demonstrar como um módulo define e valida a sua saída. Os módulos do trabalho usam os documentos do pacote carreira_contratos.
"""

from typing import Optional

from pydantic import BaseModel, Field

from carreira_contratos import Curriculo, Documento, Modelo, VagaAlvo


class Afirmacao(Modelo):
    texto: str = Field(min_length=1, description="Afirmação feita na apresentação.")
    evidencia: str = Field(min_length=1, description="Nome exato do item do currículo que sustenta a afirmação.")


class RascunhoApresentacao(BaseModel):
    """Saída estruturada pedida ao modelo de linguagem, sem cabeçalho."""

    texto: str = Field(description="Apresentação em primeira pessoa, com até 90 palavras.")
    pontos_destacados: list[str] = Field(description="De dois a quatro pontos fortes destacados no texto.")
    afirmacoes: list[Afirmacao] = Field(description="Cada afirmação do texto ligada ao item do currículo que a sustenta.")


class ApresentacaoPessoal(Documento):
    id_vaga: Optional[str] = None
    texto: str = Field(min_length=1)
    pontos_destacados: list[str] = []
    afirmacoes: list[Afirmacao] = []


class Entrada(BaseModel):
    """Corpo das rotas do contrato: o currículo e, opcionalmente, a vaga-alvo."""

    curriculo: Curriculo
    vaga_alvo: Optional[VagaAlvo] = None


class SessaoIniciada(BaseModel):
    id_sessao: str
    mensagem: str
