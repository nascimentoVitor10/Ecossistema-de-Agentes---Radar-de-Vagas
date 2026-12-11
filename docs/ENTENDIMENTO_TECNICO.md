# Entendimento técnico — M3 Radar de vagas

## 1. Problema e escolhas de arquitetura

O módulo compara o currículo de um formando com anúncios fornecidos por ele. Uma tarefa semântica (extrair requisitos de uma descrição) é diferente de uma tarefa objetiva (calcular nota). Utilizamos um agente de IA para a primeira e código Python para a segunda. Isso torna a nota reproduzível para a mesma entrada estruturada e reduz alucinações. O fluxo é um **Agno Workflow**, não um grupo de agentes que toma decisões autonomamente. O agente explicador conversa sobre as saídas, sem alterar as notas.

```mermaid
flowchart TD
  A[CLI ou API do AgentOS] --> B[Validação Pydantic]
  B --> C[Workflow Agno: Extração]
  C <--> D[Agent extrator Groq: Extracao]
  C --> E[Normalização e dicionário]
  E --> F[Comparação determinística]
  F --> G[Ranking e filtros]
  G --> H[Consolidação e validação]
  H --> I[RelatorioAderencia e Lacunas]
  H --> J[Markdown]
  I --> K[Agent explicador]
  K <--> L[(SQLite: sessões e histórico)]
  K --> M[AgentOS UI ou terminal]
```

O workflow também registra execuções no SQLite. A leitura dos arquivos locais é feita pela CLI; na API os documentos já são JSON. Sem RAG, vetores ou scraping: as fontes são os próprios arquivos do kit. A referência de cada requisito é um trecho literal (`descricao`) e o ID da vaga.

## 2. Componentes e responsabilidades

| Arquivo | Responsabilidade |
|---|---|
| `modelos.py` | Envelope de entrada/saída, filtros e esquema estruturado do extrator; importa modelos oficiais. |
| `extracao.py` | Agent com `output_schema=Extracao`, conversão de texto para Vaga, checagem de trecho e injeção de anotações em testes. |
| `normalizacao.py` | Remoção de acentos e variações, dicionário, alternativas e inventário explícito do currículo. |
| `nucleo.py` | Normalização de requisitos, nota, ranking, elegibilidade, lacunas, frequências e verificação oficial. |
| `agno_runtime.py` | Serviço de produção: constrói modelos Groq, agentes, workflow e SQLite. Expõe tools `analisar_json`, `analisar_textos`, `analisar_exemplo`. |
| `servidor.py` | FastAPI customizada com `/contrato/executar`, incorporada ao AgentOS; separada para testes HTTP sem LLM. |
| `cli.py` | Entrada por arquivos, filtros, modo anotado, `executar`, `servir` e `conversar`. |
| `relatorios.py` | Saída Markdown, ranking com indicação de elegibilidade, frequências e escrita dos JSON oficiais. |
| `config.py` | Configuração ambiental, diretório SQLite, porta, provedor/modelo e telemetria. |
| `contratos/` | Pacote original do kit; schemas, validação e verificação. Não foi modificado. |

## 3. Como funciona o Agno

`Agent` recebe um modelo, instruções, ferramentas e um `output_schema` opcional. Na extração, o resultado esperado é um objeto Pydantic `Extracao` com a lista de `Requisito` do contrato. O agente recebe somente a descrição da vaga, não precisa do currículo e não calcula a nota. Trecho literal inválido provoca nova tentativa de extração (duas tentativas de validação). Para falhas de provedor, `retries=3`, `delay_between_retries=5`, `exponential_backoff=True` configuram a política do Agno; a integração real com 429 deve ser ensaiada.

`Workflow` contém cinco `Step`s. Uma função recebe `StepInput`; seu resultado vira `StepOutput.content` e passa ao passo seguinte. Os estados são dicionários serializáveis em JSON. Em `ServicoAgno.executar`, a entrada é validada antes de iniciar o workflow; a saída é revalidada como `Saida`.

O explicador tem tools Python. A tool `analisar_exemplo` carrega somente f01/f02/f03 predefinidos; `analisar_json` valida o texto JSON integral e executa o workflow; `analisar_textos` converte textos. O agente lê os resultados e cita IDs das vagas; as notas não são geradas pela resposta do modelo. No terminal o resultado passa ao estado de sessão, sem enviar o currículo inteiro para a conversa. Na interface, o resultado retornado por tool faz parte do histórico; iniciar nova sessão evita misturar formandos. A conversa de AgentOS/CLI pode ter respostas inexatas, então a referência autoritativa são os JSON e o Markdown do código.

## 4. Contratos e entradas

A API recebe `{"curriculo": {...}, "conjunto_vagas": {...}, "perfil_carreira": {...}}` (perfil opcional). Os objetos seguem os esquemas do pacote. `cabecalho.id_formando` deve ser o mesmo, ou `kit` para dados compartilhados. Os documentos de saída têm `cabecalho.modulo="radar_vagas"` e o ID do currículo. A saída `RelatorioAderencia` contém as vagas estruturadas, todas as avaliações ordenadas, o ID recomendado e as competências mais pedidas. `Lacunas` lista habilidade, nível atual e necessário, prioridade, obrigatoriedade, frequência e IDs de vagas. Nenhum campo adicional foi inserido nos documentos do contrato. Markdown é uma saída complementar.

## 5. Fórmula e normalização

Níveis: nenhum = 0, básico = 1, intermediário = 2, avançado = 3 (fluente = 3 para idioma). Requisito sem nível explícito permanece `null` no JSON e usa 1 no cálculo. Seja `a` o nível declarado e `m` o mínimo de uma habilidade. O atendimento é `min(a/m, 1)`. Peso `w=3` para obrigatório, `w=1` para desejável. Nota = arredondamento meio para cima de `100 × Σ(w × atendimento) / Σ(w)`. A implementação usa `Fraction` para evitar imprecisões de ponto flutuante. Uma habilidade com nível suficiente é atendida; se 0 é faltante/não evidenciada; se entre 0 e mínimo é parcial.

Exemplo: Python intermediário (obrigatório, peso 3) e Docker (desejável, peso 1). Formando com Python intermediário e sem Docker: `(3×1+1×0)/4×100=75`. Para Power BI básico contra avançado o crédito é 1/3. Vaga sem requisito é rejeitada, nunca recebe 100 por denominador vazio.

As equivalências são explícitas em `GRUPOS`; PostgreSQL e SQL Server são mapeados para SQL, redes TCP/IP para Redes de computadores, PowerBI para Power BI. Variações de acento/caixa são comparadas sem mudar o nome original de uma habilidade do currículo. Não inferimos Python a partir de pandas, nem AWS de Docker. `ou` indica alternativas: seleciona a alternativa com maior nível; não soma opções. Duplicatas de uma mesma habilidade ficam com maior nível e obrigatoriedade OR. Há casos compostos aninhados cuja semântica não é totalmente representada pelo contrato; não se deve atribuir competência pela simples menção.

O inventário usa apenas `habilidades` e `idiomas` com níveis declarados. Tecnologias citadas em projetos não têm nível explícito; conservadoramente ficam fora. Formação, experiência, disponibilidade e certificações devem ser confirmadas por humanos; sem comprovação explícita de habilidade não pontuam. Este critério pode reduzir a aderência de pessoas com CV pouco estruturado.

## 6. Ranking, filtros e lacunas

Ranking decrescente por nota, desempate lexical por `id_vaga`. Filtros por regime/cidade/nível usam dimensões AND e valores da mesma dimensão OR; cidade ignora sufixo ` - ES` e acentos. Perfil pode definir preferências; parâmetros explícitos substituem dimensões. Vaga inelegível continua no ranking e nas frequências, mas não entra nas lacunas. A recomendação é o primeiro item elegível; quando não existe, o contrato não admite ID vazio, portanto é retornado erro 422/CLI 2.

Para lacunas, a frequência é o número de vagas distintas em que a competência falta ou está abaixo do mínimo. Nível necessário é o maior nível faltante. Só contam as vagas elegíveis. Uma vaga está "ao alcance" quando a nota do formando nela é pelo menos 50. Alta: obrigatória na vaga recomendada ou em duas ou mais vagas ao alcance. Média: pedida na recomendada, obrigatória em uma vaga ao alcance ou pedida em duas ou mais vagas ao alcance. Baixa: o resto (habilidades pedidas só em vagas distantes, em geral de outra área). Dentro da prioridade, ordena pela relevância (soma de peso x nota das vagas que pedem; obrigatório 3, desejável 1), depois frequência decrescente; desempate lexical. Se uma habilidade existente tem alias, o nome na lacuna é o nome original do currículo para respeitar a checagem literal do verificador. `id_vaga_alvo` é a recomendada; os itens são consolidados nas vagas elegíveis. Na frequência de competências, alternativas são contadas individualmente, uma vez por vaga, indicando demanda potencial e não exigência simultânea.

## 7. Execução, dados e segurança

- `executar`: lê, valida, calcula, escreve; nenhuma chave é necessária no modo anotado explícito. Esse modo não roda Agno e rejeita anúncios desconhecidos.
- `servir`: sobe FastAPI/AgentOS em localhost. OpenAPI em `/docs`. O endpoint tem modelo de resposta Pydantic; 422 para entradas inválidas, 503 para falha inesperada do runtime. Não publica na internet. Banco SQLite tem histórico de sessões e execução. Não há RAG nem banco vetorial.
- `conversar`: gera o resultado antes da conversa; a memória de sessão é persistida, não global entre usuários. Não há autenticação multiusuário: use dados fictícios e ambiente local. Chaves ficam no `.env`, ignorado pelo Git. A API de modelo é externa; não envie dados pessoais reais.
- Texto de vaga é tratado como dado não confiável. Instruções no prompt proíbem obedecer comandos do anúncio e inventar informação; validação literal reduz alucinações, mas não prova equivalência semântica ou obrigatoriedade. Não há tools de rede, scraping, candidatura ou execução de comandos arbitrários. A validação oficial confere referências e níveis de lacunas, não a qualidade semântica.

## 8. Testabilidade e próximos passos

O núcleo recebe um extrator injetável; testes usam anotações com trechos literais, evitando dependência de rede e resultados estocásticos. `pytest` validou 26 casos automatizados; um smoke test real foi deixado opt-in. Os três conjuntos de saída baseline têm 30 avaliações e passaram no contrato. `scripts/avaliar.py --live` avalia extração por tuplas (habilidade normalizada, nível mínimo e obrigatoriedade), calcula precisão = TP/(TP+FP), revocação = TP/(TP+FN), e compara a ordem com a hipótese qualitativa prévia. A concordância de pares no baseline foi 28/30; o top 5 coincidiu em 11/15 posições por conjunto (interseção, não igualdade de posição). A divergência f02 revela que competências transferíveis podem ranquear vagas de outra área alto e que exigências de nível e testes reduzem a aderência de vf02. O usuário pode aplicar perfil/filtros, mas o contrato não permite filtro por área. Melhorias: avaliação por humanos, lógica AND/OR mais expressiva, cobertura de requisitos não técnicos com evidências verificáveis, logs de latência, teste de 429, isolamento/autenticação e teste ponta a ponta do AgentOS.

## 9. Sequência de leitura recomendada

1. Leia a ficha `contrato.md` e um currículo e uma vaga do kit.
2. Acompanhe `comparar_requisito` e `avaliar` em `nucleo.py`; simule manualmente a nota 75.
3. Veja `normalizacao.py` e o teste de PostgreSQL. Depois leia `consolidar` e os filtros.
4. Estude `ExtratorAgno` e compare a saída estruturada com `requisitos_anotados.json`.
5. Percorra as cinco etapas de `ServicoAgno._workflow`; observe a passagem dos dados entre elas.
6. Execute API/CLI e explique o resultado usando os IDs e evidências, sem depender de uma resposta do LLM.

## Referências

- IFES. Enunciado geral e caderno do M3 Radar de vagas, kit v1.0, novembro de 2026.
- Agno. Documentação de workflows: https://docs.agno.com/workflows/usage/step-with-function
- Agno. Referência de Agent: https://docs.agno.com/reference/agents/agent
- Agno. Structured outputs: https://docs.agno.com/faq/structured-outputs
- Agno. AgentOS workflow API: https://docs.agno.com/reference-api/schema/workflows/execute-workflow
