"""Conferência automática da entrega de um grupo.

Confere, na pasta do repositório do grupo, os itens da entrega que podem ser verificados por código: arquivos obrigatórios, chaves fora do repositório, versões fixadas, casos de teste, saídas dos formandos f01, f02 e f03 conformes ao contrato, relatório em PDF com até 12 páginas de conteúdo e progresso do CHECKLIST.md.

Uso:
    carreira-checar-entrega MODULO --kit PASTA_DO_KIT [--repositorio PASTA]
"""

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from .modulos import MODULOS
from .verificar import Relatorio, _carregar, verificar

FORMANDOS = ("f01", "f02", "f03")
LIMITE_PAGINAS = 12


@dataclass
class Item:
    estado: str  # "ok", "falha" ou "aviso"
    texto: str
    dica: str = ""


def nome_arquivo(documento: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "_", documento).lower() + ".json"


def entradas_do_formando(modulo: str, idf: str, kit: Path) -> list[Path]:
    """Arquivos de entrada do kit usados para gerar as saídas do formando."""
    ex = kit / "exemplos" / idf
    caminhos = {
        "orientador_carreira": [],
        "tutor_curriculos": [ex / "perfil_carreira.json"],
        "radar_vagas": [ex / "curriculo.json", kit / "insumos" / "m3_radar_vagas" / "conjunto_vagas.json"],
        "tutor_estudos": [ex / "lacunas.json", ex / "curriculo.json"],
        "preparador_entrevistas": [ex / "vaga_alvo.json", ex / "curriculo.json"],
        "mentor_integracao": [ex / "curriculo.json", kit / "insumos" / "m6_mentor_integracao" / "vagas_alvo" / f"{idf}_vaga_vertice.json"],
    }
    return caminhos[modulo]


def _git_rastreia(repo: Path, arquivo: str) -> bool | None:
    if not (repo / ".git").exists():
        return None
    try:
        r = subprocess.run(["git", "ls-files", "--error-unmatch", arquivo], cwd=repo, capture_output=True, text=True)
    except FileNotFoundError:
        return None
    return r.returncode == 0


def checar_arquivos(repo: Path) -> list[Item]:
    itens = []
    readme = repo / "README.md"
    if readme.exists() and len(readme.read_text(encoding="utf-8", errors="ignore").split()) >= 50:
        itens.append(Item("ok", "README.md presente"))
    else:
        itens.append(Item("falha", "README.md ausente ou muito curto", "Explique instalação, configuração, execução e limitações (pelo menos algumas linhas)."))

    deps = [p for p in ("pyproject.toml", "requirements.txt") if (repo / p).exists()]
    if not deps:
        itens.append(Item("falha", "Arquivo de dependências ausente", "Crie pyproject.toml ou requirements.txt."))
    else:
        texto = "\n".join((repo / p).read_text(encoding="utf-8", errors="ignore") for p in deps)
        if re.search(r"agno\s*==\s*[0-9]", texto):
            itens.append(Item("ok", f"Versão do Agno fixada em {', '.join(deps)}"))
        else:
            itens.append(Item("falha", "Versão do Agno não está fixada", "Use, por exemplo, agno==3.2.0 no arquivo de dependências."))

    if (repo / ".env.exemplo").exists():
        itens.append(Item("ok", ".env.exemplo presente"))
    else:
        itens.append(Item("falha", ".env.exemplo ausente", "Crie o arquivo com os nomes das variáveis, sem as chaves."))

    gitignore = repo / ".gitignore"
    ignora = gitignore.exists() and any(l.strip() in (".env", "/.env", "*.env") for l in gitignore.read_text(encoding="utf-8", errors="ignore").splitlines())
    rastreado = _git_rastreia(repo, ".env")
    if rastreado:
        itens.append(Item("falha", "O arquivo .env está no repositório", "Remova com git rm --cached .env, troque as chaves expostas e inclua .env no .gitignore."))
    elif not ignora:
        itens.append(Item("falha", ".env não está no .gitignore", "Acrescente a linha .env ao .gitignore."))
    else:
        itens.append(Item("ok", ".env fora do repositório"))

    casos = repo / "casos_teste"
    if casos.is_dir() and any(p.is_file() for p in casos.rglob("*")):
        itens.append(Item("ok", "casos_teste/ presente"))
    else:
        itens.append(Item("falha", "casos_teste/ ausente ou vazia", "Grave os casos de teste e os resultados esperados em casos_teste/."))
    return itens


def checar_saidas(repo: Path, modulo: str, kit: Path) -> list[Item]:
    itens = []
    m = MODULOS[modulo]
    for idf in FORMANDOS:
        pasta = repo / "saidas" / idf
        esperados = [pasta / nome_arquivo(c.__name__) for c in m.saidas]
        faltam = [p.name for p in esperados if not p.exists()]
        if faltam:
            itens.append(Item("falha", f"saidas/{idf}: faltam {', '.join(faltam)}", f"Gere as saídas do formando {idf} com as entradas do kit e grave-as em saidas/{idf}/."))
            continue
        rel = Relatorio()
        entradas = _carregar([p for p in entradas_do_formando(modulo, idf, kit) if p.exists()], rel, "entrada")
        saidas = _carregar(esperados, rel, "saída")
        if not rel.erros:
            r = verificar(modulo, entradas, saidas, kit / "insumos" / "m6_mentor_integracao" / "empresa_vertice" if modulo == "mentor_integracao" else None)
            rel.erros += r.erros
        if rel.erros:
            itens.append(Item("falha", f"saidas/{idf}: {len(rel.erros)} erro(s) de contrato", rel.erros[0] + (" (e outros; rode carreira-verificar para ver todos)" if len(rel.erros) > 1 else "")))
        else:
            itens.append(Item("ok", f"saidas/{idf}: conformes ao contrato"))
    return itens


def paginas_de_conteudo(pdf: Path) -> int | None:
    """Conta as páginas do relatório sem capa, sumário e referências; devolve None sem a biblioteca pypdf."""
    try:
        from pypdf import PdfReader
    except ImportError:
        return None
    textos = [(pg.extract_text() or "") for pg in PdfReader(str(pdf)).pages]
    inicio = 1
    while inicio < len(textos) and "Sumário" in textos[inicio][:400]:
        inicio += 1
    fim = len(textos)
    for i in range(len(textos) - 1, inicio - 1, -1):
        if re.search(r"^\s*Referências\s*$", textos[i], flags=re.M):
            fim = i
            linhas_antes = textos[i].split("Referências")[0].split()
            if len(linhas_antes) > 40:
                fim = i + 1
            break
    return max(fim - inicio, 0)


def checar_relatorio(repo: Path) -> list[Item]:
    pdf, fonte = repo / "relatorio" / "relatorio.pdf", repo / "relatorio" / "relatorio.typ"
    itens = []
    itens.append(Item("ok", "relatorio/relatorio.typ presente") if fonte.exists() else Item("falha", "relatorio/relatorio.typ ausente", "Use o modelo da pasta relatorio/ do kit."))
    if not pdf.exists():
        itens.append(Item("falha", "relatorio/relatorio.pdf ausente", "Compile o relatório e inclua o PDF no repositório."))
        return itens
    n = paginas_de_conteudo(pdf)
    if n is None:
        itens.append(Item("aviso", "Número de páginas do relatório não conferido", "Instale pypdf (pip install pypdf) para conferir o limite de 12 páginas."))
    elif n > LIMITE_PAGINAS:
        itens.append(Item("falha", f"Relatório com {n} páginas de conteúdo (limite: {LIMITE_PAGINAS})", "O limite não conta capa, sumário e referências."))
    else:
        itens.append(Item("ok", f"Relatório com {n} páginas de conteúdo (limite: {LIMITE_PAGINAS})"))
    return itens


def checar_checklist(repo: Path) -> list[Item]:
    arq = repo / "CHECKLIST.md"
    if not arq.exists():
        return [Item("falha", "CHECKLIST.md ausente", "Copie o checklist do seu módulo, da pasta checklists/ do kit, para a raiz do repositório.")]
    texto = arq.read_text(encoding="utf-8", errors="ignore")
    marcados = len(re.findall(r"^\s*[-*] \[[xX]\]", texto, flags=re.M))
    total = marcados + len(re.findall(r"^\s*[-*] \[ \]", texto, flags=re.M))
    if total and marcados == total:
        return [Item("ok", f"CHECKLIST.md: {marcados} de {total} itens marcados")]
    return [Item("aviso", f"CHECKLIST.md: {marcados} de {total} itens marcados", "Marque os itens à medida que forem concluídos.")]


def checar(repo: Path, modulo: str, kit: Path) -> dict[str, list[Item]]:
    return {
        "Arquivos do repositório": checar_arquivos(repo),
        "Saídas dos formandos do kit": checar_saidas(repo, modulo, kit),
        "Relatório": checar_relatorio(repo),
        "Checklist": checar_checklist(repo),
    }


SIMBOLO = {"ok": "✅", "falha": "❌", "aviso": "⚠️ "}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="carreira-checar-entrega", description="Confere automaticamente os itens da entrega do grupo.")
    parser.add_argument("modulo", choices=sorted(MODULOS))
    parser.add_argument("--kit", type=Path, required=True, help="pasta raiz do kit do trabalho")
    parser.add_argument("--repositorio", type=Path, default=Path("."), help="pasta do repositório do grupo (padrão: pasta atual)")
    args = parser.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    if not (args.kit / "exemplos").is_dir():
        print(f"Pasta do kit inválida: {args.kit} (não contém exemplos/)")
        return 2
    resultado = checar(args.repositorio, args.modulo, args.kit)
    falhas = avisos = 0
    for secao, itens in resultado.items():
        print(f"\n{secao}")
        for it in itens:
            print(f"  {SIMBOLO[it.estado]} {it.texto}")
            if it.estado != "ok" and it.dica:
                print(f"       → {it.dica}")
            falhas += it.estado == "falha"
            avisos += it.estado == "aviso"
    print()
    if falhas:
        print(f"Faltam {falhas} item(ns) para a entrega ficar completa ({avisos} aviso(s)).")
        return 1
    print(f"Tudo pronto para entregar ({avisos} aviso(s)). Lembre-se também dos itens que não são conferidos por código, no CHECKLIST.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
