# Módulo de exemplo: apresentação pessoal de 30 segundos

Este módulo demonstra a arquitetura comum que todos os módulos do ecossistema seguem. Ele gera uma apresentação pessoal curta a partir do currículo do formando e, opcionalmente, de uma vaga-alvo. O tema é propositalmente simples: o que importa aqui é a estrutura, não a funcionalidade.

A saída `ApresentacaoPessoal` é um modelo próprio deste exemplo e **não faz parte do contrato do ecossistema**. Os módulos do trabalho leem e produzem apenas os documentos do pacote `carreira_contratos`.

## O que o exemplo mostra

| Elemento da arquitetura | Onde está |
|---|---|
| Agentes do Agno com saída estruturada e novas tentativas em caso de erro do provedor (inclusive HTTP 429) | `servico.py` |
| Agente conversacional com memória de sessão em SQLite e estado da sessão com as entradas | `servico.py` |
| Verificação determinística de fidelidade ao currículo, feita em código, com nova tentativa quando falha | `fidelidade.py` e `servico.py` |
| Rotas do contrato: `POST /contrato/executar`, `POST /contrato/iniciar` e `GET /contrato/resultado/{id_sessao}` | `servidor.py` |
| Servidor AgentOS com as rotas do contrato acrescentadas | `servidor.py` |
| Linha de comando com `executar`, `conversar` e `servir`, que identifica os arquivos de entrada pelo contrato | `cli.py` |
| Configuração por variáveis de ambiente | `config.py` e `.env.exemplo` |
| Testes sem acesso à rede, com um modelo de linguagem roteirizado | `tests/` |

## Instalação

Requer Python 3.10 ou superior. A partir da pasta raiz do kit:

```bash
python -m venv .venv
source .venv/bin/activate            # no Windows: .venv\Scripts\activate
pip install -e contratos
pip install -e "modulo_exemplo[groq,testes]"
```

Troque `groq` por `ollama` para usar um modelo local pelo Ollama (ou instale os dois: `[groq,ollama,testes]`).

## Configuração

Copie `.env.exemplo` para `.env` (na pasta de onde o módulo será executado) e preencha as variáveis:

| Variável | Conteúdo |
|---|---|
| `MODELO_LLM` | Provedor e modelo no formato `provedor:modelo`. Exemplos: `groq:openai/gpt-oss-120b` (Groq, requer `GROQ_API_KEY`) ou `ollama:llama3.1` (modelo local; requer o Ollama instalado e o modelo baixado com `ollama pull llama3.1`). Confira na documentação do provedor quais modelos estão disponíveis na camada gratuita. |
| `GROQ_API_KEY` | Chave da API do Groq, quando o provedor for o Groq. Outros provedores usam a variável indicada na documentação do Agno. |
| `BANCO_SQLITE` | Arquivo do banco de sessões e memória. |
| `PORTA` | Porta do servidor AgentOS. |
| `AGNO_TELEMETRY` | `false` desliga o envio de telemetria do Agno. |

O arquivo `.env` contém chaves de API e nunca deve ir para o repositório.

## Uso pela linha de comando

```bash
# Gera a apresentação a partir dos arquivos
exemplo-pitch executar --entrada exemplos/f01/curriculo.json exemplos/f01/vaga_alvo.json --saida saida.json

# Cria a apresentação conversando no terminal; /fim grava a versão final
exemplo-pitch conversar --entrada exemplos/f01/curriculo.json --saida final.json

# Inicia o servidor AgentOS
exemplo-pitch servir
```

## Uso pelo servidor e pela interface gráfica

Com o servidor em execução, a documentação interativa da API fica em `http://localhost:7777/docs`, onde é possível testar as rotas do contrato.

Para a interface gráfica, abra `os.agno.com`, entre com a sua conta, escolha conectar um AgentOS local e informe `http://localhost:7777`. O agente "Apresentação pessoal (exemplo)" aparece na lista e pode ser usado no chat. Uma sessão criada por `POST /contrato/iniciar` também aparece na lista de sessões do agente e pode ser continuada na interface; ao final, `GET /contrato/resultado/{id_sessao}` devolve o documento de saída.

## Testes

```bash
cd modulo_exemplo
pytest
```

Os testes usam `ModeloRoteirizado` (em `tests/conftest.py`), um modelo de linguagem que devolve respostas predefinidas, sem acessar a rede. Ele permite testar agentes, rotas e linha de comando de forma determinística, e pode ser copiado para os testes de cada módulo.
