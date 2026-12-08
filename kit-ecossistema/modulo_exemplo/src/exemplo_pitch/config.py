"""Configuração lida de variáveis de ambiente (e do arquivo .env, se existir)."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


class ErroConfiguracao(RuntimeError):
    pass


@dataclass(frozen=True)
class Configuracao:
    modelo_llm: str
    banco_sqlite: Path
    porta: int
    telemetria: bool


def carregar_configuracao() -> Configuracao:
    load_dotenv()
    modelo = os.getenv("MODELO_LLM", "").strip()
    if not modelo:
        raise ErroConfiguracao("Defina MODELO_LLM no formato provedor:modelo, por exemplo groq:openai/gpt-oss-120b (veja .env.exemplo).")
    banco = Path(os.getenv("BANCO_SQLITE", "dados/exemplo_pitch.db"))
    banco.parent.mkdir(parents=True, exist_ok=True)
    telemetria = os.getenv("AGNO_TELEMETRY", "false").lower() == "true"
    os.environ["AGNO_TELEMETRY"] = "true" if telemetria else "false"
    return Configuracao(modelo_llm=modelo, banco_sqlite=banco, porta=int(os.getenv("PORTA", "7777")), telemetria=telemetria)
