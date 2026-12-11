"""Contratos de dados do ecossistema "Do diploma ao primeiro emprego"."""

import json
from datetime import datetime
from pathlib import Path
from typing import TypeVar

from .modelos import *  # noqa: F401,F403
from .modelos import DOCUMENTOS, VERSAO_CONTRATO, Cabecalho, Documento

__version__ = VERSAO_CONTRATO

D = TypeVar("D", bound=Documento)


def novo_cabecalho(modulo: str, id_formando: str) -> Cabecalho:
    """Cria o cabeçalho de um documento gerado agora pelo módulo indicado."""
    return Cabecalho(modulo=modulo, id_formando=id_formando, gerado_em=datetime.now().astimezone())


def carregar(caminho: str | Path, modelo: type[D]) -> D:
    """Lê um arquivo JSON e o valida contra o modelo; erros de validação geram pydantic.ValidationError."""
    texto = Path(caminho).read_text(encoding="utf-8")
    return modelo.model_validate_json(texto)


def salvar(documento: Documento, caminho: str | Path) -> None:
    """Valida o documento novamente e o grava em JSON UTF-8 indentado."""
    type(documento).model_validate(documento.model_dump())
    Path(caminho).write_text(
        documento.model_dump_json(indent=2, exclude_none=False) + "\n", encoding="utf-8"
    )


def esquema_json(nome: str) -> dict:
    """Devolve o JSON Schema do documento indicado pelo nome."""
    return DOCUMENTOS[nome].model_json_schema()


def identificar(dados: dict) -> list[str]:
    """Devolve os nomes dos documentos contra os quais os dados validam."""
    return [nome for nome, cls in DOCUMENTOS.items() if _valida(cls, dados)]


def _valida(cls: type[Documento], dados: dict) -> bool:
    try:
        cls.model_validate(dados)
        return True
    except Exception:
        return False


def ler_json(caminho: str | Path) -> dict:
    return json.loads(Path(caminho).read_text(encoding="utf-8"))
