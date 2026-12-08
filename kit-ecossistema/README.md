# Kit do ecossistema "Do diploma ao primeiro emprego"

Este kit contém tudo o que cada grupo precisa para desenvolver o seu módulo de forma independente: os contratos de dados, as ferramentas de validação e verificação, os arquivos fictícios de entrada, os insumos de cada módulo e um módulo de exemplo com a arquitetura comum.

## Por onde começar

1. Leia o enunciado geral e o caderno do seu módulo, que termina com o checklist (em `documentos/`) e a ficha de contrato do seu módulo (em `fichas/`). Ela diz quais documentos o módulo recebe e produz, mostra os campos de cada um e traz os comandos de verificação. Os demais documentos do contrato não precisam ser estudados.
2. Instale o pacote de contratos (abaixo) e rode o validador e o verificador com os arquivos de exemplo.
3. Estude o `modulo_exemplo/`, que tem a arquitetura que o seu módulo deve seguir.
4. Use os arquivos de `exemplos/` e de `insumos/` como entradas durante o desenvolvimento.

## Conteúdo

| Pasta | Conteúdo |
|---|---|
| `documentos/` | O enunciado geral e os cadernos dos seis módulos, em PDF; cada caderno termina com o checklist do módulo. |
| `checklists/` | O checklist de cada módulo em Markdown, para copiar para a raiz do repositório como `CHECKLIST.md`. |
| `fichas/` | Uma ficha de contrato por módulo: entradas, saídas, campos dos documentos usados, rotas e comandos de verificação. |
| `contratos/` | Pacote Python `carreira_contratos` (versão 1.0): modelos Pydantic dos documentos, validador `carreira-validar`, verificador `carreira-verificar` e exportador `carreira-esquemas`. Não deve ser alterado. |
| `esquemas/` | JSON Schema de cada documento, para validar os arquivos com qualquer ferramenta ou linguagem. |
| `exemplos/` | Documentos de três formandos fictícios (`f01`, `f02`, `f03`), usados como entrada dos módulos. Em `f01` há também um exemplo de cada documento de saída, como referência de formato. |
| `insumos/` | Arquivos de apoio de cada módulo; veja `insumos/README.md`. |
| `modulo_exemplo/` | Módulo mínimo que demonstra a arquitetura comum: AgentOS, rotas do contrato, linha de comando, configuração e testes. |
| `relatorio/` | Modelo do relatório em Typst. |
| `testes_kit/` | Testes que conferem os arquivos do kit. |

## Formato dos dados

Todos os documentos trocados entre módulos são arquivos JSON em UTF-8, com um campo `cabecalho` que identifica a versão do contrato, o módulo que gerou o documento, a data e hora de geração e o formando. Cada documento é definido por um modelo Pydantic no pacote `carreira_contratos` e pelo JSON Schema equivalente em `esquemas/`.

## Instalação

Requer Python 3.10 ou superior. A partir desta pasta:

```bash
python -m venv .venv
source .venv/bin/activate            # no Windows: .venv\Scripts\activate
pip install -e contratos
```

No projeto do grupo, o pacote de contratos é instalado da mesma forma, apontando para a pasta `contratos` deste kit.

## Validador e verificador

```bash
carreira-validar exemplos/f01/curriculo.json                # identifica o documento e valida o formato
carreira-validar saida.json --modelo Lacunas                # valida contra um documento e mostra os erros
carreira-validar --listar                                   # lista os documentos do contrato

carreira-verificar radar_vagas \
  --entrada exemplos/f01/curriculo.json exemplos/f01/conjunto_vagas.json \
  --saida exemplos/f01/relatorio_aderencia.json exemplos/f01/lacunas.json
```

O validador confere o formato de cada arquivo. O verificador confere se as saídas de um módulo, junto com as entradas usadas, obedecem ao contrato: documentos esperados, `cabecalho.modulo`, identificador do formando, referências entre documentos e fidelidade ao currículo. Os dois terminam com código 0 quando tudo está correto e 1 quando há erro, o que permite usá-los em scripts e testes. As saídas entregues pelo grupo devem passar nos dois.

## Conferência da entrega

```bash
pip install -e "contratos[entrega]"
carreira-checar-entrega radar_vagas --kit caminho/do/kit --repositorio caminho/do/repositorio
```

O conferidor mostra ✅ ou ❌ para os itens da entrega que podem ser verificados por código: README, arquivo de dependências com o Agno fixado, `.env.exemplo`, `.env` fora do repositório, `casos_teste/`, saídas dos formandos f01, f02 e f03 em `saidas/` conformes ao contrato, relatório em `relatorio/relatorio.pdf` com até 12 páginas de conteúdo e progresso do `CHECKLIST.md`. A estrutura esperada do repositório está no enunciado geral.

## Uso dos contratos em Python

```python
from carreira_contratos import Curriculo, Lacunas, carregar, salvar, novo_cabecalho

cv = carregar("exemplos/f01/curriculo.json", Curriculo)      # lê e valida
doc = Lacunas(cabecalho=novo_cabecalho("radar_vagas", cv.cabecalho.id_formando), itens=[])
salvar(doc, "lacunas.json")                                  # valida e grava
```

## Testes do kit

```bash
pip install pytest
pytest testes_kit contratos/tests
```
