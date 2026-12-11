"""Entradas e saídas de cada módulo do ecossistema."""

from dataclasses import dataclass, field

from .modelos import (
    ConjuntoVagas, Curriculo, Documento, Lacunas, PerfilCarreira, PlanoEstudos, PlanoIntegracao,
    PlanoPreparacaoEntrevista, RegistroProgresso, RelatorioAderencia, RelatorioEntrevista, VagaAlvo,
)


@dataclass(frozen=True)
class Modulo:
    numero: int
    identificador: str
    nome: str
    entradas_obrigatorias: tuple[type[Documento], ...]
    entradas_opcionais: tuple[type[Documento], ...]
    saidas: tuple[type[Documento], ...]
    outras_entradas: tuple[str, ...] = field(default_factory=tuple)


MODULOS: dict[str, Modulo] = {m.identificador: m for m in (
    Modulo(1, "orientador_carreira", "Orientador de carreira", (), (), (PerfilCarreira,),
           ("conversa com o formando", "catálogo de áreas (insumos/m1_orientador/catalogo_areas)")),
    Modulo(2, "tutor_curriculos", "Tutor de currículos", (), (PerfilCarreira, VagaAlvo), (Curriculo,),
           ("conversa com o formando", "currículo antigo em texto (opcional)")),
    Modulo(3, "radar_vagas", "Radar de vagas", (Curriculo, ConjuntoVagas), (PerfilCarreira,), (RelatorioAderencia, Lacunas)),
    Modulo(4, "tutor_estudos", "Tutor de estudos", (Lacunas, Curriculo), (), (PlanoEstudos, RegistroProgresso),
           ("conversa com o formando",)),
    Modulo(5, "preparador_entrevistas", "Preparador de entrevistas", (VagaAlvo,), (Curriculo,), (PlanoPreparacaoEntrevista, RelatorioEntrevista),
           ("conversa com o formando",)),
    Modulo(6, "mentor_integracao", "Mentor de integração", (Curriculo, VagaAlvo), (), (PlanoIntegracao,),
           ("conversa com o formando", "documentos da empresa (pasta de arquivos Markdown)")),
)}
