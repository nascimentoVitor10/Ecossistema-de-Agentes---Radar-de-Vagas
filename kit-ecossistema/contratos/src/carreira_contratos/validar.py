"""Validador por linha de comando dos documentos do ecossistema.

Uso:
    carreira-validar ARQUIVO [ARQUIVO ...] [--modelo NOME]
    carreira-validar --listar
    carreira-validar --esquema NOME
"""

import argparse
import json
import sys
from pathlib import Path

from pydantic import ValidationError

from . import VERSAO_CONTRATO, identificar
from .modelos import DOCUMENTOS


def _formatar_erros(erro: ValidationError) -> list[str]:
    linhas = []
    for e in erro.errors():
        local = ".".join(str(p) for p in e["loc"]) or "(documento)"
        linhas.append(f"    {local}: {e['msg']}")
    return linhas


def validar_arquivo(caminho: Path, modelo: str | None) -> bool:
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
    except FileNotFoundError:
        print(f"ERRO  {caminho}: arquivo não encontrado")
        return False
    except json.JSONDecodeError as e:
        print(f"ERRO  {caminho}: JSON inválido ({e.msg}, linha {e.lineno})")
        return False

    if modelo is None:
        candidatos = identificar(dados)
        if len(candidatos) == 1:
            print(f"OK    {caminho}: {candidatos[0]} (contrato {VERSAO_CONTRATO})")
            return True
        if len(candidatos) > 1:
            print(f"ERRO  {caminho}: valida contra vários modelos ({', '.join(candidatos)}); use --modelo")
            return False
        print(f"ERRO  {caminho}: não valida contra nenhum modelo; use --modelo para ver os erros")
        return False

    try:
        DOCUMENTOS[modelo].model_validate(dados)
    except ValidationError as e:
        print(f"ERRO  {caminho}: não obedece a {modelo}")
        print("\n".join(_formatar_erros(e)))
        return False
    print(f"OK    {caminho}: {modelo} (contrato {VERSAO_CONTRATO})")
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="carreira-validar", description="Valida documentos JSON do ecossistema contra os contratos.")
    parser.add_argument("arquivos", nargs="*", type=Path, help="arquivos JSON a validar")
    parser.add_argument("--modelo", choices=sorted(DOCUMENTOS), help="modelo esperado; sem ele, o modelo é identificado automaticamente")
    parser.add_argument("--listar", action="store_true", help="lista os modelos de documento")
    parser.add_argument("--esquema", choices=sorted(DOCUMENTOS), metavar="NOME", help="imprime o JSON Schema do modelo")
    args = parser.parse_args(argv)

    if args.listar:
        for nome in sorted(DOCUMENTOS):
            print(nome)
        return 0
    if args.esquema:
        print(json.dumps(DOCUMENTOS[args.esquema].model_json_schema(), indent=2, ensure_ascii=False))
        return 0
    if not args.arquivos:
        parser.error("informe ao menos um arquivo, --listar ou --esquema")

    resultados = [validar_arquivo(a, args.modelo) for a in args.arquivos]
    falhas = resultados.count(False)
    print(f"\n{len(resultados) - falhas} de {len(resultados)} arquivo(s) válido(s).")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
