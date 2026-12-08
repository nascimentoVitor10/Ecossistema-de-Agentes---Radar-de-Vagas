"""Lógica do módulo: agentes do Agno e operações usadas pelas rotas do contrato e pela linha de comando."""

import json
import uuid
from typing import Optional, Union

from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from agno.models.base import Model

from carreira_contratos import Curriculo, VagaAlvo, novo_cabecalho

from .fidelidade import LIMITE_PALAVRAS, verificar
from .modelos import ApresentacaoPessoal, RascunhoApresentacao

MODULO = "exemplo_pitch"
ID_AGENTE_CONVERSA = "exemplo-pitch-conversa"

REGRAS = [
    "Escreva em português do Brasil, em primeira pessoa.",
    f"A apresentação tem no máximo {LIMITE_PALAVRAS} palavras e pode ser falada em cerca de 30 segundos.",
    "Use apenas informações do currículo fornecido; nunca acrescente experiências, habilidades, níveis ou resultados.",
    "Ligue cada afirmação ao item do currículo que a sustenta, usando como evidência o nome exato do item (curso, cargo, organização, projeto, habilidade, idioma ou certificação).",
    "Se houver uma vaga, destaque os itens do currículo mais relacionados a ela, sem afirmar que o formando atende a requisitos que o currículo não mostra.",
]


class ErroFidelidade(RuntimeError):
    def __init__(self, problemas: list[str]):
        super().__init__("; ".join(problemas))
        self.problemas = problemas


class SessaoInexistente(KeyError):
    pass


def _contexto(cv: Curriculo, vaga: Optional[VagaAlvo]) -> str:
    partes = ["Currículo do formando (JSON):", cv.model_dump_json(exclude={"cabecalho"})]
    if vaga is not None:
        partes += ["Vaga-alvo (JSON):", vaga.vaga.model_dump_json()]
    return "\n".join(partes)


class Servico:
    def __init__(self, modelo: Union[Model, str], db: SqliteDb, telemetria: bool = False, tentativas_fidelidade: int = 2):
        comum = dict(model=modelo, telemetry=telemetria, retries=3, delay_between_retries=5, exponential_backoff=True)
        self.tentativas_fidelidade = tentativas_fidelidade
        self.gerador = Agent(
            name="Gerador de apresentação", instructions=["Crie a apresentação pessoal do formando."] + REGRAS,
            output_schema=RascunhoApresentacao, **comum,
        )
        self.extrator = Agent(
            name="Extrator da apresentação final",
            instructions=["Leia a conversa e extraia a versão final da apresentação aprovada pelo formando."] + REGRAS,
            output_schema=RascunhoApresentacao, **comum,
        )
        self.conversador = Agent(
            id=ID_AGENTE_CONVERSA, name="Apresentação pessoal (exemplo)", db=db,
            description="Ajuda o formando a criar e refinar uma apresentação pessoal de 30 segundos.",
            instructions=[
                "Converse com o formando para criar e refinar a apresentação pessoal dele.",
                "O currículo e a vaga estão no estado da sessão; use-os como única fonte de informações sobre o formando.",
                "Se o formando pedir para incluir algo que não está no currículo, explique que só pode usar o que consta nele e sugira que ele atualize o currículo.",
                "Ao final de cada resposta, mostre a versão atual da apresentação.",
            ] + REGRAS,
            add_session_state_to_context=True, add_history_to_context=True, num_history_runs=10, **comum,
        )

    # ------------------------------------------------------------ processamento

    def _gerar_verificado(self, agente: Agent, prompt: str, cv: Curriculo) -> RascunhoApresentacao:
        problemas: list[str] = []
        for _ in range(self.tentativas_fidelidade):
            entrada = prompt if not problemas else prompt + "\n\nCorrija estes problemas da versão anterior:\n- " + "\n- ".join(problemas)
            rascunho = agente.run(entrada).content
            if not isinstance(rascunho, RascunhoApresentacao):
                rascunho = RascunhoApresentacao.model_validate_json(str(rascunho))
            problemas = verificar(rascunho, cv)
            if not problemas:
                return rascunho
        raise ErroFidelidade(problemas)

    def _documento(self, rascunho: RascunhoApresentacao, cv: Curriculo, vaga: Optional[VagaAlvo]) -> ApresentacaoPessoal:
        return ApresentacaoPessoal(
            cabecalho=novo_cabecalho(MODULO, cv.cabecalho.id_formando),
            id_vaga=vaga.vaga.id_vaga if vaga else None, **rascunho.model_dump(),
        )

    def executar(self, cv: Curriculo, vaga: Optional[VagaAlvo] = None) -> ApresentacaoPessoal:
        rascunho = self._gerar_verificado(self.gerador, _contexto(cv, vaga), cv)
        return self._documento(rascunho, cv, vaga)

    # ------------------------------------------------------------- conversação

    def iniciar(self, cv: Curriculo, vaga: Optional[VagaAlvo] = None) -> tuple[str, str]:
        id_sessao = str(uuid.uuid4())
        estado = {"curriculo": cv.model_dump(mode="json"), "vaga_alvo": vaga.model_dump(mode="json") if vaga else None}
        saida = self.conversador.run(
            "Apresente-se em uma frase e proponha uma primeira versão da minha apresentação pessoal.",
            session_id=id_sessao, session_state=estado,
        )
        return id_sessao, str(saida.content)

    def conversar(self, id_sessao: str, mensagem: str) -> str:
        self._estado(id_sessao)
        return str(self.conversador.run(mensagem, session_id=id_sessao).content)

    def _estado(self, id_sessao: str) -> dict:
        if self.conversador.get_session(session_id=id_sessao) is None:
            raise SessaoInexistente(id_sessao)
        estado = self.conversador.get_session_state(session_id=id_sessao) or {}
        if "curriculo" not in estado:
            raise SessaoInexistente(id_sessao)
        return estado

    def resultado(self, id_sessao: str) -> ApresentacaoPessoal:
        estado = self._estado(id_sessao)
        cv = Curriculo.model_validate(estado["curriculo"])
        vaga = VagaAlvo.model_validate(estado["vaga_alvo"]) if estado.get("vaga_alvo") else None
        conversa = [
            {"papel": m.role, "texto": m.content}
            for m in self.conversador.get_chat_history(session_id=id_sessao)
            if m.role in ("user", "assistant") and m.content
        ]
        prompt = _contexto(cv, vaga) + "\n\nConversa (JSON):\n" + json.dumps(conversa, ensure_ascii=False)
        rascunho = self._gerar_verificado(self.extrator, prompt, cv)
        return self._documento(rascunho, cv, vaga)
