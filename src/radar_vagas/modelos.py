from typing import Literal
from pydantic import BaseModel, ConfigDict, Field
from carreira_contratos import Curriculo, ConjuntoVagas, PerfilCarreira, RelatorioAderencia, Lacunas, Requisito

class Estrito(BaseModel):
    model_config = ConfigDict(extra='forbid')

class Filtros(Estrito):
    regimes: list[Literal['presencial','hibrido','remoto']] | None = None
    cidades: list[str] | None = None
    niveis: list[Literal['estagio','trainee','junior','pleno','senior']] | None = None

class Entrada(Estrito):
    curriculo: Curriculo
    conjunto_vagas: ConjuntoVagas
    perfil_carreira: PerfilCarreira | None = None

class Saida(Estrito):
    relatorio_aderencia: RelatorioAderencia
    lacunas: Lacunas

class Extracao(Estrito):
    requisitos: list[Requisito] = Field(min_length=1)

class MetadadosTexto(Estrito):
    titulo: str = Field(min_length=1)
    empresa: str = Field(min_length=1)
    cidade: str = Field(min_length=1)
    regime: Literal['presencial','hibrido','remoto'] | None = None
    nivel: Literal['estagio','trainee','junior','pleno','senior'] | None = None
