"""Verificação determinística de fidelidade da apresentação ao currículo."""

import unicodedata

from carreira_contratos import Curriculo

from .modelos import RascunhoApresentacao

LIMITE_PALAVRAS = 90


def _normalizar(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return " ".join(sem_acento.lower().split())


def itens_do_curriculo(cv: Curriculo) -> set[str]:
    """Nomes dos itens do currículo que podem servir de evidência, normalizados."""
    itens = {f.curso for f in cv.formacao}
    itens |= {e.cargo for e in cv.experiencias} | {e.organizacao for e in cv.experiencias}
    itens |= {p.nome for p in cv.projetos}
    itens |= {h.nome for h in cv.habilidades}
    itens |= {i.idioma for i in cv.idiomas}
    itens |= {c.nome for c in cv.certificacoes}
    return {_normalizar(i) for i in itens}


def verificar(rascunho: RascunhoApresentacao, cv: Curriculo) -> list[str]:
    """Devolve a lista de problemas encontrados; lista vazia significa apresentação fiel ao currículo."""
    problemas = []
    palavras = len(rascunho.texto.split())
    if palavras > LIMITE_PALAVRAS:
        problemas.append(f"O texto tem {palavras} palavras; o limite é {LIMITE_PALAVRAS}.")
    if not rascunho.afirmacoes:
        problemas.append("Nenhuma afirmação foi ligada a um item do currículo.")
    itens = itens_do_curriculo(cv)
    for a in rascunho.afirmacoes:
        if _normalizar(a.evidencia) not in itens:
            problemas.append(f"A evidência \"{a.evidencia}\" da afirmação \"{a.texto}\" não é um item do currículo.")
    return problemas
