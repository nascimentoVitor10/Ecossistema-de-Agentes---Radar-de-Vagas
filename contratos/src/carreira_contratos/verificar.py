"""Verificador de conformidade das saídas de um módulo com o contrato.

Além de validar cada documento contra o seu modelo, confere a coerência entre as entradas e as saídas do módulo (identificadores, referências e fidelidade ao currículo). Não avalia a qualidade do conteúdo.

Uso:
    carreira-verificar MODULO --entrada ARQUIVO... --saida ARQUIVO... [--documentos PASTA]
"""

import argparse
import sys
from pathlib import Path

from pydantic import ValidationError

from . import identificar, ler_json
from .modelos import (
    DOCUMENTOS, ConjuntoVagas, Curriculo, Lacunas, PerfilCarreira, PlanoEstudos, PlanoIntegracao,
    PlanoPreparacaoEntrevista, RelatorioAderencia, RelatorioEntrevista, VagaAlvo,
)
from .modulos import MODULOS

NIVEIS = {"basico": 1, "intermediario": 2, "avancado": 3}


class Relatorio:
    def __init__(self):
        self.erros: list[str] = []
        self.avisos: list[str] = []

    def erro(self, msg: str):
        self.erros.append(msg)

    def aviso(self, msg: str):
        self.avisos.append(msg)


def _carregar(arquivos: list[Path], rel: Relatorio, papel: str) -> dict:
    docs = {}
    for arq in arquivos:
        try:
            dados = ler_json(arq)
        except (OSError, ValueError) as e:
            rel.erro(f"{papel} {arq}: não foi possível ler o JSON ({e})")
            continue
        tipos = identificar(dados)
        if len(tipos) != 1:
            rel.erro(f"{papel} {arq}: não corresponde a um único documento do contrato (use carreira-validar para ver os erros)")
            continue
        docs[tipos[0]] = DOCUMENTOS[tipos[0]].model_validate(dados)
    return docs


def _habilidades(cv: Curriculo) -> dict[str, str]:
    niveis = {h.nome.casefold(): h.nivel for h in cv.habilidades}
    niveis |= {i.idioma.casefold(): ("avancado" if i.nivel == "fluente" else i.nivel) for i in cv.idiomas}
    return niveis


def _checar_lacunas(itens, cv: Curriculo, rel: Relatorio, origem: str):
    niveis = _habilidades(cv)
    for l in itens:
        atual = niveis.get(l.habilidade.casefold(), "nenhum")
        if l.nivel_atual != atual:
            rel.erro(f"{origem}: lacuna {l.habilidade} com nivel_atual {l.nivel_atual}, mas o currículo indica {atual}")
        if atual != "nenhum" and NIVEIS[atual] >= NIVEIS[l.nivel_necessario]:
            rel.erro(f"{origem}: {l.habilidade} não é lacuna, pois o currículo já tem o nível necessário")


def verificar(modulo: str, entradas: dict, saidas: dict, documentos: Path | None = None) -> Relatorio:
    rel = Relatorio()
    m = MODULOS[modulo]

    for cls in m.entradas_obrigatorias:
        if cls.__name__ not in entradas:
            rel.erro(f"entrada obrigatória ausente: {cls.__name__}")
    for cls in m.saidas:
        if cls.__name__ not in saidas:
            rel.erro(f"saída ausente: {cls.__name__}")
    esperadas = {c.__name__ for c in m.saidas}
    for nome in saidas:
        if nome not in esperadas:
            rel.erro(f"saída {nome} não é produzida por {modulo}")

    ids = {d.cabecalho.id_formando for d in entradas.values() if d.cabecalho.id_formando != "kit"}
    for nome, doc in saidas.items():
        if doc.cabecalho.modulo != modulo:
            rel.erro(f"{nome}: cabecalho.modulo é \"{doc.cabecalho.modulo}\", deveria ser \"{modulo}\"")
        if ids and doc.cabecalho.id_formando not in ids:
            rel.erro(f"{nome}: id_formando \"{doc.cabecalho.id_formando}\" difere do das entradas ({', '.join(sorted(ids))})")

    cv = entradas.get("Curriculo")

    if modulo == "orientador_carreira" and "PerfilCarreira" in saidas:
        p: PerfilCarreira = saidas["PerfilCarreira"]
        if not 3 <= len(p.areas_recomendadas) <= 5:
            rel.erro(f"PerfilCarreira: {len(p.areas_recomendadas)} áreas recomendadas; a especificação pede de 3 a 5")
        if p.area_escolhida not in {a.area for a in p.areas_recomendadas}:
            rel.aviso("PerfilCarreira: area_escolhida não está entre as áreas recomendadas")

    if modulo == "tutor_curriculos" and "Curriculo" in saidas:
        c: Curriculo = saidas["Curriculo"]
        for h in c.habilidades:
            if not h.evidencias:
                rel.aviso(f"Curriculo: habilidade {h.nome} sem evidências")

    if modulo == "radar_vagas" and {"RelatorioAderencia", "ConjuntoVagas"} <= saidas.keys() | entradas.keys():
        conjunto: ConjuntoVagas = entradas["ConjuntoVagas"]
        ids_vagas = {v.id_vaga for v in conjunto.vagas}
        r: RelatorioAderencia = saidas["RelatorioAderencia"]
        if {v.id_vaga for v in r.vagas_estruturadas} != ids_vagas:
            rel.erro("RelatorioAderencia: vagas_estruturadas não correspondem às vagas do ConjuntoVagas")
        if {a.id_vaga for a in r.avaliacoes} != ids_vagas:
            rel.erro("RelatorioAderencia: deve haver exatamente uma avaliação para cada vaga do ConjuntoVagas")
        if len(r.avaliacoes) != len({a.id_vaga for a in r.avaliacoes}):
            rel.erro("RelatorioAderencia: há vagas avaliadas mais de uma vez")
        for v in r.vagas_estruturadas:
            if not v.requisitos:
                rel.erro(f"RelatorioAderencia: vaga {v.id_vaga} sem requisitos extraídos")
        if "Lacunas" in saidas:
            lac: Lacunas = saidas["Lacunas"]
            for l in lac.itens:
                fora = set(l.vagas_relacionadas) - ids_vagas
                if fora:
                    rel.erro(f"Lacunas: {l.habilidade} cita vagas inexistentes: {', '.join(sorted(fora))}")
            if lac.id_vaga_alvo is not None and lac.id_vaga_alvo not in ids_vagas:
                rel.erro("Lacunas: id_vaga_alvo não pertence ao ConjuntoVagas")
            if cv is not None:
                _checar_lacunas(lac.itens, cv, rel, "Lacunas")

    if modulo == "tutor_estudos" and "PlanoEstudos" in saidas and "Lacunas" in entradas:
        plano: PlanoEstudos = saidas["PlanoEstudos"]
        cobertas = {t.habilidade.casefold() for t in plano.topicos}
        for l in entradas["Lacunas"].itens:
            if l.prioridade == "alta" and l.habilidade.casefold() not in cobertas:
                rel.erro(f"PlanoEstudos: a lacuna de prioridade alta {l.habilidade} não tem tópico no plano")

    if modulo == "preparador_entrevistas" and "VagaAlvo" in entradas:
        id_vaga = entradas["VagaAlvo"].vaga.id_vaga
        for nome in ("PlanoPreparacaoEntrevista", "RelatorioEntrevista"):
            if nome in saidas and saidas[nome].id_vaga != id_vaga:
                rel.erro(f"{nome}: id_vaga \"{saidas[nome].id_vaga}\" difere da VagaAlvo (\"{id_vaga}\")")
        if "RelatorioEntrevista" in saidas:
            r: RelatorioEntrevista = saidas["RelatorioEntrevista"]
            competencias = {p.competencia for p in r.perguntas}
            for n in r.notas_competencia:
                if n.competencia not in competencias:
                    rel.aviso(f"RelatorioEntrevista: competência {n.competencia} sem pergunta avaliada")

    if modulo == "mentor_integracao" and "PlanoIntegracao" in saidas:
        plano: PlanoIntegracao = saidas["PlanoIntegracao"]
        if "VagaAlvo" in entradas and plano.empresa != entradas["VagaAlvo"].vaga.empresa:
            rel.erro("PlanoIntegracao: empresa difere da empresa da VagaAlvo")
        semanas = [e.semana for e in plano.etapas]
        if semanas != sorted(semanas):
            rel.erro("PlanoIntegracao: etapas fora de ordem de semana")
        if documentos is not None:
            for e in plano.etapas:
                for ref in e.documentos_referencia:
                    if not (documentos / ref).exists():
                        rel.erro(f"PlanoIntegracao: documento de referência inexistente: {ref}")
        else:
            rel.aviso("PlanoIntegracao: use --documentos para conferir os documentos de referência")
        if cv is not None:
            _checar_lacunas(plano.lacunas_funcao, cv, rel, "PlanoIntegracao")

    return rel


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="carreira-verificar", description="Verifica se as saídas de um módulo obedecem ao contrato e são coerentes com as entradas.")
    parser.add_argument("modulo", choices=sorted(MODULOS))
    parser.add_argument("--entrada", nargs="*", type=Path, default=[], help="arquivos de entrada usados na execução")
    parser.add_argument("--saida", nargs="+", type=Path, required=True, help="arquivos de saída gerados pelo módulo")
    parser.add_argument("--documentos", type=Path, help="pasta de documentos da empresa (mentor de integração)")
    args = parser.parse_args(argv)

    rel = Relatorio()
    entradas = _carregar(args.entrada, rel, "entrada")
    saidas = _carregar(args.saida, rel, "saída")
    if not rel.erros:
        r = verificar(args.modulo, entradas, saidas, args.documentos)
        rel.erros += r.erros
        rel.avisos += r.avisos
    for e in rel.erros:
        print(f"ERRO   {e}")
    for a in rel.avisos:
        print(f"AVISO  {a}")
    if rel.erros:
        print(f"\nReprovado: {len(rel.erros)} erro(s) e {len(rel.avisos)} aviso(s).")
        return 1
    print(f"Aprovado: saídas de {args.modulo} conformes ao contrato ({len(rel.avisos)} aviso(s)).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
