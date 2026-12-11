"""Exporta o JSON Schema de cada documento do contrato.

Uso:
    carreira-esquemas PASTA
"""

import json
import sys
from pathlib import Path

from .modelos import DOCUMENTOS, VERSAO_CONTRATO


def exportar(pasta: Path) -> list[Path]:
    pasta.mkdir(parents=True, exist_ok=True)
    gerados = []
    for nome, cls in sorted(DOCUMENTOS.items()):
        esquema = cls.model_json_schema()
        esquema["$schema"] = "https://json-schema.org/draft/2020-12/schema"
        esquema["$comment"] = f"Contrato do ecossistema, versão {VERSAO_CONTRATO}"
        destino = pasta / f"{nome}.schema.json"
        destino.write_text(json.dumps(esquema, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        gerados.append(destino)
    return gerados


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    pasta = Path(argv[0]) if argv else Path("esquemas")
    for arq in exportar(pasta):
        print(arq)
    return 0


if __name__ == "__main__":
    sys.exit(main())
