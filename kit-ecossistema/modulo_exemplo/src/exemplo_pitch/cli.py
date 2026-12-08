"""Linha de comando do módulo: executar, conversar e servir."""

import argparse
import sys
from pathlib import Path
from typing import Optional

from agno.db.sqlite import SqliteDb
from pydantic import ValidationError

from carreira_contratos import Curriculo, VagaAlvo, identificar, ler_json, salvar

from .config import ErroConfiguracao, carregar_configuracao
from .servico import ErroFidelidade, Servico


def ler_entradas(arquivos: list[Path]) -> tuple[Curriculo, Optional[VagaAlvo]]:
    """Identifica cada arquivo pelo contrato e devolve o currículo e a vaga-alvo."""
    cv, vaga = None, None
    for arq in arquivos:
        dados = ler_json(arq)
        tipos = identificar(dados)
        if tipos == ["Curriculo"]:
            cv = Curriculo.model_validate(dados)
        elif tipos == ["VagaAlvo"]:
            vaga = VagaAlvo.model_validate(dados)
        else:
            raise ValueError(f"{arq}: esperado Curriculo ou VagaAlvo, identificado {tipos or 'nenhum modelo'}")
    if cv is None:
        raise ValueError("informe um arquivo Curriculo em --entrada")
    return cv, vaga


def criar_servico() -> tuple[Servico, object]:
    cfg = carregar_configuracao()
    db = SqliteDb(db_file=str(cfg.banco_sqlite))
    return Servico(cfg.modelo_llm, db, telemetria=cfg.telemetria), cfg


def cmd_executar(args) -> int:
    cv, vaga = ler_entradas(args.entrada)
    servico, _ = criar_servico()
    doc = servico.executar(cv, vaga)
    salvar(doc, args.saida)
    print(doc.texto)
    print(f"\nSaída gravada em {args.saida}")
    return 0


def cmd_conversar(args, entrada=input) -> int:
    cv, vaga = ler_entradas(args.entrada)
    servico, _ = criar_servico()
    id_sessao, mensagem = servico.iniciar(cv, vaga)
    print(f"Sessão {id_sessao}. Digite /fim para gravar a versão final e sair.\n")
    print(mensagem)
    while True:
        texto = entrada("\nVocê: ").strip()
        if texto == "/fim":
            break
        if texto:
            print("\n" + servico.conversar(id_sessao, texto))
    doc = servico.resultado(id_sessao)
    salvar(doc, args.saida)
    print(f"\nVersão final gravada em {args.saida}:\n{doc.texto}")
    return 0


def cmd_servir(args) -> int:
    from .servidor import criar_agent_os

    servico, cfg = criar_servico()
    agent_os = criar_agent_os(servico, telemetria=cfg.telemetria)
    agent_os.serve(app=agent_os.get_app(), port=args.porta or cfg.porta)
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="exemplo-pitch", description="Módulo de exemplo do ecossistema: apresentação pessoal de 30 segundos.")
    sub = parser.add_subparsers(dest="comando", required=True)
    for nome, ajuda in [("executar", "gera a apresentação a partir dos arquivos"), ("conversar", "cria a apresentação conversando no terminal")]:
        p = sub.add_parser(nome, help=ajuda)
        p.add_argument("--entrada", nargs="+", type=Path, required=True, help="arquivos Curriculo e, opcionalmente, VagaAlvo")
        p.add_argument("--saida", type=Path, required=True, help="arquivo JSON de saída")
    p = sub.add_parser("servir", help="inicia o servidor AgentOS")
    p.add_argument("--porta", type=int, default=None)
    args = parser.parse_args(argv)
    comandos = {"executar": cmd_executar, "conversar": cmd_conversar, "servir": cmd_servir}
    try:
        return comandos[args.comando](args)
    except (ErroConfiguracao, ValueError, ValidationError, OSError) as e:
        print(f"Erro: {e}", file=sys.stderr)
        return 2
    except ErroFidelidade as e:
        print("Erro: a apresentação gerada não é fiel ao currículo:\n- " + "\n- ".join(e.problemas), file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
