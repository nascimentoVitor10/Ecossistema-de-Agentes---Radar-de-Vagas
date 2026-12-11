import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

@dataclass(frozen=True)
class Config:
    modelo: str
    banco: Path
    porta: int
    telemetria: bool

def carregar_config():
    load_dotenv()
    modelo=os.getenv('MODELO_LLM','groq:openai/gpt-oss-120b')
    if not modelo.startswith('groq:') or not os.getenv('GROQ_API_KEY'):
        raise ValueError('Configure MODELO_LLM=groq:<modelo> e GROQ_API_KEY no .env.')
    banco=Path(os.getenv('BANCO_SQLITE','dados/radar.db')); banco.parent.mkdir(parents=True,exist_ok=True)
    telemetria=os.getenv('AGNO_TELEMETRY','false').lower()=='true'
    os.environ['AGNO_TELEMETRY']=str(telemetria).lower()
    return Config(modelo,banco,int(os.getenv('PORTA','7777')),telemetria)
