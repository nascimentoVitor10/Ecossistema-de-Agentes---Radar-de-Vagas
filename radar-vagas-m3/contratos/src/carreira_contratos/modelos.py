"""Modelos de dados do ecossistema "Do diploma ao primeiro emprego".

Cada documento trocado entre módulos é uma subclasse de `Documento` e tem um campo `cabecalho`. Os demais modelos são tipos auxiliares usados dentro dos documentos. Todos os modelos rejeitam campos não previstos no contrato.
"""

from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

VERSAO_CONTRATO = "1.0"

AnoMes = str  # Data no formato AAAA-MM, validada pelo padrão abaixo.
PADRAO_ANO_MES = r"^\d{4}-(0[1-9]|1[0-2])$"

Nivel = Literal["basico", "intermediario", "avancado"]
NivelAtual = Literal["nenhum", "basico", "intermediario", "avancado"]
NivelIdioma = Literal["basico", "intermediario", "avancado", "fluente"]
Regime = Literal["presencial", "hibrido", "remoto"]
NivelPretendido = Literal["estagio", "trainee", "junior"]
NivelVaga = Literal["estagio", "trainee", "junior", "pleno", "senior"]
CategoriaHabilidade = Literal["tecnica", "ferramenta", "comportamental", "idioma"]
SituacaoFormacao = Literal["cursando", "concluido", "trancado"]
TipoExperiencia = Literal["emprego", "estagio", "monitoria", "iniciacao_cientifica", "voluntariado", "freelance"]
Prioridade = Literal["alta", "media", "baixa"]
Situacao = Literal["pendente", "em_andamento", "concluido"]
TipoExercicio = Literal["objetiva", "discursiva", "codigo"]
TipoPergunta = Literal["tecnica", "comportamental", "situacional", "sobre_empresa"]


class Modelo(BaseModel):
    """Base de todos os modelos: campos extras são proibidos."""

    model_config = ConfigDict(extra="forbid")


# ---------------------------------------------------------------- tipos comuns

class Cabecalho(Modelo):
    versao_contrato: Literal["1.0"] = VERSAO_CONTRATO
    modulo: str = Field(min_length=1)
    gerado_em: datetime
    id_formando: str = Field(min_length=1)


class Documento(Modelo):
    """Base dos documentos trocados entre módulos."""

    cabecalho: Cabecalho


class Habilidade(Modelo):
    nome: str = Field(min_length=1)
    categoria: CategoriaHabilidade
    nivel: Nivel
    evidencias: list[str] = []


# ---------------------------------------------------------- perfil e currículo

class AreaRecomendada(Modelo):
    area: str = Field(min_length=1)
    compatibilidade: float = Field(ge=0, le=1)
    justificativa: str = Field(min_length=1)
    competencias_chave: list[str] = []
    dia_a_dia: str = ""


class PerfilCarreira(Documento):
    nome: str = Field(min_length=1)
    interesses: list[str] = []
    disciplinas_preferidas: list[str] = []
    experiencias_previas: list[str] = []
    preferencias_regime: list[Regime] = []
    preferencias_cidades: list[str] = []
    areas_recomendadas: list[AreaRecomendada] = []
    area_escolhida: str = Field(min_length=1)
    cargo_pretendido: str = Field(min_length=1)
    nivel_pretendido: NivelPretendido

    @field_validator("areas_recomendadas")
    @classmethod
    def _ordenadas(cls, areas: list[AreaRecomendada]) -> list[AreaRecomendada]:
        notas = [a.compatibilidade for a in areas]
        if notas != sorted(notas, reverse=True):
            raise ValueError("areas_recomendadas deve estar em ordem decrescente de compatibilidade")
        return areas


class DadosPessoais(Modelo):
    nome: str = Field(min_length=1)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    telefone: Optional[str] = None
    cidade: str = Field(min_length=1)
    links: list[str] = []


class Formacao(Modelo):
    curso: str = Field(min_length=1)
    instituicao: str = Field(min_length=1)
    inicio: AnoMes = Field(pattern=PADRAO_ANO_MES)
    conclusao: Optional[AnoMes] = Field(default=None, pattern=PADRAO_ANO_MES)
    situacao: SituacaoFormacao


class Experiencia(Modelo):
    cargo: str = Field(min_length=1)
    organizacao: str = Field(min_length=1)
    tipo: TipoExperiencia
    inicio: AnoMes = Field(pattern=PADRAO_ANO_MES)
    fim: Optional[AnoMes] = Field(default=None, pattern=PADRAO_ANO_MES)
    atividades: list[str] = []
    resultados: list[str] = []
    tecnologias: list[str] = []

    @model_validator(mode="after")
    def _datas(self) -> "Experiencia":
        if self.fim is not None and self.fim < self.inicio:
            raise ValueError("fim anterior ao inicio")
        return self


class Projeto(Modelo):
    nome: str = Field(min_length=1)
    descricao: str = Field(min_length=1)
    tecnologias: list[str] = []
    link: Optional[str] = None
    resultados: list[str] = []


class Idioma(Modelo):
    idioma: str = Field(min_length=1)
    nivel: NivelIdioma


class Certificacao(Modelo):
    nome: str = Field(min_length=1)
    emissor: str = Field(min_length=1)
    ano: int = Field(ge=1950, le=2100)


class Curriculo(Documento):
    dados_pessoais: DadosPessoais
    objetivo: str = ""
    resumo: str = ""
    formacao: list[Formacao] = []
    experiencias: list[Experiencia] = []
    projetos: list[Projeto] = []
    habilidades: list[Habilidade] = []
    idiomas: list[Idioma] = []
    certificacoes: list[Certificacao] = []


# ----------------------------------------------- vagas, aderência e lacunas

class Requisito(Modelo):
    descricao: str = Field(min_length=1)
    habilidade: str = Field(min_length=1)
    nivel_minimo: Optional[Nivel] = None
    obrigatorio: bool


class Vaga(Modelo):
    id_vaga: str = Field(min_length=1)
    titulo: str = Field(min_length=1)
    empresa: str = Field(min_length=1)
    cidade: str = Field(min_length=1)
    regime: Regime
    nivel: NivelVaga
    descricao: str = Field(min_length=1)
    requisitos: list[Requisito] = []
    responsabilidades: list[str] = []
    beneficios: list[str] = []


class ConjuntoVagas(Documento):
    vagas: list[Vaga] = Field(min_length=1)

    @field_validator("vagas")
    @classmethod
    def _ids_unicos(cls, vagas: list[Vaga]) -> list[Vaga]:
        ids = [v.id_vaga for v in vagas]
        if len(ids) != len(set(ids)):
            raise ValueError("id_vaga repetido no conjunto")
        return vagas


class VagaAlvo(Documento):
    """Uma única vaga, entrada dos módulos que trabalham com a vaga escolhida."""

    vaga: Vaga


class AvaliacaoVaga(Modelo):
    id_vaga: str = Field(min_length=1)
    nota: int = Field(ge=0, le=100)
    requisitos_atendidos: list[str] = []
    requisitos_parciais: list[str] = []
    requisitos_faltantes: list[str] = []
    justificativa: str = Field(min_length=1)


class RelatorioAderencia(Documento):
    vagas_estruturadas: list[Vaga] = Field(min_length=1)
    avaliacoes: list[AvaliacaoVaga] = Field(min_length=1)
    id_vaga_recomendada: str = Field(min_length=1)
    justificativa_recomendacao: str = Field(min_length=1)
    competencias_mais_pedidas: list[str] = []

    @model_validator(mode="after")
    def _coerencia(self) -> "RelatorioAderencia":
        ids_vagas = {v.id_vaga for v in self.vagas_estruturadas}
        ids_aval = [a.id_vaga for a in self.avaliacoes]
        if set(ids_aval) - ids_vagas:
            raise ValueError("avaliacao de vaga ausente em vagas_estruturadas")
        notas = [a.nota for a in self.avaliacoes]
        if notas != sorted(notas, reverse=True):
            raise ValueError("avaliacoes deve estar em ordem decrescente de nota")
        if self.id_vaga_recomendada not in ids_vagas:
            raise ValueError("id_vaga_recomendada ausente em vagas_estruturadas")
        return self


class Lacuna(Modelo):
    habilidade: str = Field(min_length=1)
    nivel_atual: NivelAtual
    nivel_necessario: Nivel
    prioridade: Prioridade
    obrigatoria: bool
    frequencia: int = Field(ge=0)
    vagas_relacionadas: list[str] = []


class Lacunas(Documento):
    id_vaga_alvo: Optional[str] = None
    itens: list[Lacuna] = []

    @field_validator("itens")
    @classmethod
    def _por_prioridade(cls, itens: list[Lacuna]) -> list[Lacuna]:
        ordem = {"alta": 0, "media": 1, "baixa": 2}
        chaves = [ordem[i.prioridade] for i in itens]
        if chaves != sorted(chaves):
            raise ValueError("itens deve estar ordenado por prioridade (alta, media, baixa)")
        return itens


# --------------------------------------------------------- estudos e integração

class TopicoEstudo(Modelo):
    ordem: int = Field(ge=1)
    habilidade: str = Field(min_length=1)
    titulo: str = Field(min_length=1)
    objetivos: list[str] = []
    prerequisitos: list[str] = []
    horas_estimadas: float = Field(gt=0)
    atividades: list[str] = []
    projeto_pratico: Optional[str] = None
    situacao: Situacao = "pendente"


class PlanoEstudos(Documento):
    horas_semanais: float = Field(gt=0)
    data_inicio: date
    data_prevista_conclusao: date
    topicos: list[TopicoEstudo] = Field(min_length=1)

    @model_validator(mode="after")
    def _coerencia(self) -> "PlanoEstudos":
        if self.data_prevista_conclusao < self.data_inicio:
            raise ValueError("data_prevista_conclusao anterior a data_inicio")
        ordens = [t.ordem for t in self.topicos]
        if ordens != list(range(1, len(ordens) + 1)):
            raise ValueError("ordem dos topicos deve ser 1, 2, 3, ... sem lacunas")
        return self


class Exercicio(Modelo):
    enunciado: str = Field(min_length=1)
    tipo: TipoExercicio
    resposta_formando: Optional[str] = None
    correto: Optional[bool] = None
    feedback: Optional[str] = None


class SessaoEstudo(Modelo):
    data: datetime
    topico: str = Field(min_length=1)
    resumo_explicacao: str = ""
    exercicios: list[Exercicio] = []
    desempenho: float = Field(ge=0, le=1)


class RegistroProgresso(Documento):
    sessoes: list[SessaoEstudo] = []
    habilidades_adquiridas: list[Habilidade] = []
    ajustes_plano: list[str] = []

    @field_validator("habilidades_adquiridas")
    @classmethod
    def _com_evidencia(cls, habs: list[Habilidade]) -> list[Habilidade]:
        for h in habs:
            if not h.evidencias:
                raise ValueError(f"habilidade adquirida sem evidencia: {h.nome}")
        return habs


class EtapaIntegracao(Modelo):
    semana: int = Field(ge=1)
    objetivos: list[str] = []
    topicos: list[str] = []
    documentos_referencia: list[str] = []
    atividades: list[str] = []
    situacao: Situacao = "pendente"


class PlanoIntegracao(Documento):
    empresa: str = Field(min_length=1)
    setor: str = Field(min_length=1)
    cargo: str = Field(min_length=1)
    lacunas_funcao: list[Lacuna] = []
    etapas: list[EtapaIntegracao] = Field(min_length=1)
    sessoes: list[SessaoEstudo] = []


# ------------------------------------------------------------------ entrevista

class PerguntaPreparo(Modelo):
    pergunta: str = Field(min_length=1)
    tipo: TipoPergunta
    competencia: str = Field(min_length=1)
    o_que_se_avalia: str = Field(min_length=1)
    resposta_formando: Optional[str] = None
    feedback: Optional[str] = None


class PlanoPreparacaoEntrevista(Documento):
    id_vaga: str = Field(min_length=1)
    perguntas: list[PerguntaPreparo] = Field(min_length=1)
    topicos_revisao: list[str] = []
    perguntas_ao_entrevistador: list[str] = []
    checklist: list[str] = []


class PerguntaAvaliada(Modelo):
    pergunta: str = Field(min_length=1)
    tipo: TipoPergunta
    competencia: str = Field(min_length=1)
    resposta: str
    nota: int = Field(ge=0, le=10)
    feedback: str = Field(min_length=1)


class NotaCompetencia(Modelo):
    competencia: str = Field(min_length=1)
    nota: float = Field(ge=0, le=10)
    comentario: str = ""


class RelatorioEntrevista(Documento):
    id_vaga: str = Field(min_length=1)
    perguntas: list[PerguntaAvaliada] = Field(min_length=1)
    notas_competencia: list[NotaCompetencia] = []
    nota_geral: float = Field(ge=0, le=10)
    pontos_fortes: list[str] = []
    pontos_melhorar: list[str] = []
    recomendacoes: list[str] = []


DOCUMENTOS: dict[str, type[Documento]] = {
    cls.__name__: cls
    for cls in (
        PerfilCarreira, Curriculo, ConjuntoVagas, VagaAlvo, RelatorioAderencia, Lacunas,
        PlanoEstudos, RegistroProgresso, PlanoIntegracao,
        PlanoPreparacaoEntrevista, RelatorioEntrevista,
    )
}
