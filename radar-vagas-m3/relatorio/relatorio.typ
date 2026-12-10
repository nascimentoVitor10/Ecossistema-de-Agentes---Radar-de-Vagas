#import "modelo_ifes.typ": report, styled-table
#show: report.with(
  title: "Ecossistema de Agentes: Módulo 3 — Radar de vagas",
  subtitle: "Relatório do trabalho prático — versão preliminar",
  author: ("Grupo M3",),
  cover-authors: [Grupo M3 — preencher nomes completos e matrículas],
  professor: "Dr. Sérgio Nery Simões",
  course: "Inteligência Artificial",
)

= Introdução
O Radar de vagas compara as competências declaradas no currículo de um formando com anúncios coletados manualmente. O objetivo é indicar a oportunidade com maior aderência e identificar lacunas de aprendizagem. No ecossistema, o M3 recebe o Curriculo do M2, o ConjuntoVagas e, opcionalmente, o PerfilCarreira do M1. Produz RelatorioAderencia e Lacunas, estas últimas destinadas ao M4. O módulo não realiza buscas na internet nem candidaturas automáticas, conforme o caderno @caderno e o enunciado geral @enunciado.

A implementação contém os nove requisitos do caderno, com workflow Agno, cálculo determinístico, interface AgentOS prevista, CLI e contrato HTTP. O núcleo foi testado sem modelo de linguagem: 26 testes passaram, um teste real foi desativado por falta do Agno instalado. Foram gerados seis JSON com requisitos anotados e as 30 vagas para os três formandos; os três conjuntos passaram no verificador. Os resultados do modelo de linguagem e a interface real ainda não foram confirmados.

= Arquitetura do módulo
O workflow do Agno @agno é composto por cinco etapas sequenciais: extração, normalização, comparação, ranking e consolidação. O agente extrator recebe a descrição não confiável e devolve requisitos Pydantic, com trecho literal, habilidade, nível e obrigatoriedade. A extração de texto livre usa outro agente estruturado para metadados; os cinco TXT do kit reutilizam metadados quando o conteúdo corresponde ao catálogo. O agente explicador usa tools de análise e consulta ao resultado para conversar sobre as avaliações. Não é utilizado Team, RAG, base vetorial ou scraping. Os dados de referência são os documentos de entrada; SQLite persiste sessões, histórico e execuções do workflow. O AgentOS incorpora a rota FastAPI do contrato.

#figure(image("figuras/arquitetura.png", width: 72%), caption: [Arquitetura do módulo. Elaboração própria.])

#figure(kind: table, styled-table(
  col-widths: (auto, 1fr, 1fr, auto),
  headers: ([Agente], [Papel], [Tools e recursos], [Saída]),
  rows: (
    ([Extrator], [Requisitos explícitos], [Descrição, schema, evidência literal], [Extracao]),
    ([Conversor], [Metadados do TXT], [Texto, schema], [MetadadosTexto]),
    ([Explicador], [Conversa sobre resultado], [Analisar JSON, TXT e exemplo; SQLite], [Texto]),
  ),
), caption: [Agentes do módulo.])

O código normaliza equivalências (por exemplo PostgreSQL e SQL), elimina duplicatas, considera as alternativas simples e usa apenas habilidades/idiomas com nível declarado. Níveis nenhum, básico, intermediário e avançado valem 0, 1, 2 e 3; fluente equivale a 3. Requisito sem nível recebe mínimo básico para cálculo, mas permanece nulo no documento. Para nível atual $a$ e mínimo $m$, o crédito é $c = min(a/m, 1)$. Peso $w$ é 3 para obrigatório e 1 para desejável. A nota é o arredondamento meio para cima de $100 (sum w c)/(sum w)$. Exemplo: Python atendido obrigatório e Docker faltante desejável dão 75 pontos. O modelo nunca calcula a nota.

O ranking ordena todas as vagas por nota decrescente e ID lexical em empate. Os filtros limitam apenas a recomendação. Sem elegíveis, devolve erro explícito, pois o contrato exige ID não vazio. As lacunas consideram só as vagas elegíveis, com o maior nível necessário e a frequência de vagas distintas em que há falta. Uma vaga está ao alcance quando a nota do formando nela é pelo menos 50: prioridade alta para lacuna obrigatória na vaga recomendada ou em duas ou mais vagas ao alcance, média para lacuna da recomendada, obrigatória em uma vaga ao alcance ou pedida em duas ou mais, e baixa nos demais casos. Assim, habilidades pedidas só em vagas de outra área não dominam a lista enviada ao tutor de estudos. Competências mais pedidas são contadas por vaga, incluindo alternativas como demanda potencial. As justificativas são geradas por código com os requisitos e IDs, e explicadas em linguagem natural pelo agente.

Guardrails: nenhum nível é inferido de tecnologias citadas; o agente extrator não recebe o currículo; trechos fora da descrição são rejeitados e a extração é tentada novamente. Configuração de três retentativas do Agno, espera inicial de cinco segundos e backoff exponencial para falhas do provedor, ainda sem ensaio de HTTP 429. Segredos no .env, telemetria desligada, servidor local e sem ferramentas de acesso a sites. Usar apenas dados fictícios.

= Contrato de entradas e saídas
As entradas são Curriculo e ConjuntoVagas (obrigatórias) e PerfilCarreira (opcional). O módulo retorna RelatorioAderencia e Lacunas em `POST /contrato/executar`; Markdown é produzido adicionalmente. Modelos oficiais são mantidos intactos, e os documentos têm cabeçalho do módulo radar_vagas e identificador do formando. A saída é validada e submetida ao verificador antes da devolução, com nova validação na gravação. Os resultados abaixo são do modo baseline com requisitos anotados, e não do modelo Agno.

#figure(kind: table, styled-table(
  col-widths: (auto, 1fr, auto, auto),
  headers: ([Formando], [Entradas], [Validador], [Verificador]),
  rows: (([f01], [Currículo + 30 vagas], [2/2 OK], [Aprovado]), ([f02], [Currículo + 30 vagas], [2/2 OK], [Aprovado]), ([f03], [Currículo + 30 vagas], [2/2 OK], [Aprovado])),
), caption: [Conformidade do baseline com o contrato.])

= Funcionalidades implementadas
A situação considera o critério completo do caderno, que inclui execução na CLI e na interface gráfica. Todas as funções de domínio possuem implementação, mas a integração com o Agno precisa de validação real. Assim, não se declara F1–F9 completas na avaliação final.

#figure(kind: table, styled-table(
  col-widths: (auto, 1fr, auto, 1fr),
  headers: ([Nº], [Funcionalidade], [Situação], [Observação]),
  rows: (
    ([F1], [Leitura JSON e TXT], [Parcial], [CLI baseline passou com cinco TXT; GUI pendente.]),
    ([F2], [Extração de requisitos], [Parcial], [Agente estruturado implementado; execução real pendente.]),
    ([F3], [Normalização], [Parcial], [Aliases e duplicatas testados; GUI pendente.]),
    ([F4], [Aderência em código], [Parcial], [Pesos e níveis testados; GUI pendente.]),
    ([F5], [Ranking e recomendação], [Parcial], [30 vagas por currículo; GUI pendente.]),
    ([F6], [Filtros], [Parcial], [Preservação de vagas e erro sem elegíveis testados; GUI pendente.]),
    ([F7], [Lacunas], [Parcial], [Prioridade e fidelidade verificadas; GUI pendente.]),
    ([F8], [Competências mais pedidas], [Parcial], [Contagem implementada e exportada; GUI pendente.]),
    ([F9], [Markdown], [Parcial], [Arquivo gerado na CLI; GUI pendente.]),
  ),
), caption: [Situação das funcionalidades.])

= Avaliação experimental
Foram escritos 26 casos de teste de código antes de executar o sistema: normalização, níveis, pesos, duplicatas, prioridade, evidências, TXT, filtros, identificadores, três contratos, API e CLI. Anotaram-se 30 vagas em casos_teste/requisitos_anotados.json antes da execução; essas anotações propostas devem ser revisadas pelo grupo. Uma hipótese qualitativa de cinco vagas ordenadas por formando também foi registrada previamente. O baseline usa essas anotações como entradas para isolar a avaliação do núcleo; não é uma avaliação da extração por LLM.

Precisão será TP/(TP+FP) e revocação TP/(TP+FN), com correspondência da tupla habilidade normalizada, nível e obrigatoriedade. O script de avaliação real registra contagens e erros por vaga. Para ranking, concordância é a proporção de pares da hipótese cuja ordem aparece no ranking do sistema; cada lista de cinco vagas gera dez pares. A interseção dos top 5 mede cobertura, não igualdade de posição. Lacunas são examinadas quanto à fidelidade de nível e referência de vaga; o verificador oficial não garante correção semântica.

#figure(kind: table, styled-table(
  col-widths: (1fr, auto, auto), headers: ([Métrica], [Casos], [Resultado]),
  rows: (([Testes de código], [26], [26 aprovados]), ([Integração real], [1], [Não executado]), ([Precisão e revocação LLM], [30 vagas], [Não medidas]), ([Conformidade de documentos], [6], [6 válidos]), ([Concordância de pares], [30], [28/30]), ([Interseção top 5], [15], [11/15])),
), caption: [Resultados medidos no baseline e pendências.])

#figure(kind: table, styled-table(
  col-widths: (auto, auto, auto, auto, auto), headers: ([Formando], [Recomendada], [Nota], [Pares], [Lacunas]),
  rows: (([f01], [v04], [100], [10/10], [59]), ([f02], [v07], [93], [8/10], [57]), ([f03], [v24], [100], [10/10], [58])),
), caption: [Resultados nas 30 vagas sem filtros; requisitos anotados.])

Ambiente: Python 3.13.5, Pydantic 2.13.5 e pytest 9.0.2. Agno fixado em 3.2.0, Groq configurado como provedor e openai/gpt-oss-120b como modelo sugerido, ainda sem execução real. O ambiente não resolveu DNS do PyPI, e não houve acesso ao provedor. As métricas de extração não foram fabricadas; devem ser preenchidas após o teste real.

= Análise de falhas
No f02, a hipótese colocava vf02 em segundo, mas o núcleo a classificou em sétimo. v23 ficou em segundo, e vagas de outras áreas entraram no top 5. A exigência de Django e SQL intermediários e de testes automatizados em vf02 penaliza o currículo com níveis básicos ou competência não declarada; competências transferíveis pontuam outras áreas. A hipótese qualitativa considerava a área do cargo, enquanto o algoritmo avalia apenas os requisitos. Não se ajustaram as hipóteses após a execução. O perfil e os filtros ajudam a delimitar preferências, mas filtro por área não foi solicitado.

Há outras limitações: a equivalência entre SQL e SGBDs pode ocultar diferenças de ferramentas; requisitos compostos aninhados podem subestimar a nota; formação, anos de experiência e disponibilidade exigem comprovação humana e não são pontuados automaticamente. O teste de evidência rejeitou um requisito sem trecho na vaga, mas não confirma a interpretação correta de um trecho válido. O explicador pode gerar texto incoerente, por isso os JSON são autoritativos. A falha de instalação impediu medir alucinações, chamadas de tool, rate limit e interface do Agno. A mitigação é executar o smoke test, o script de avaliação real, revisar casos divergentes e ensaiar a interface.

= Uso de ferramentas de IA no desenvolvimento
Foi usado ChatGPT para interpretar o caderno, propor a arquitetura, gerar código, sugerir anotações de referência, testes e documentação. O resultado foi conferido com execução do pytest, leitura dos insumos, validação dos modelos e verificador oficial. O grupo deve revisar as anotações independentemente e validar a implementação local do Agno. Não se utilizou IA para inventar métricas de execução nem se atribuiu ao grupo trabalho humano não realizado.

= Conclusão
O núcleo oferece avaliação reproduzível, ranking explicável e lacunas integráveis ao M4. A divisão entre extração semântica e cálculo objetivo facilita testes e reduz a dependência do modelo. Os seis documentos de baseline são conformes, mas o módulo ainda precisa de avaliação experimental real, teste da interface, simulação de HTTP 429 e revisão de resultados pelo grupo. Melhorias incluem lógica de requisitos compostos, validação semântica adicional, autenticação e refinamento do dicionário. Antes da entrega final, preencher a capa, executar Agno, atualizar resultados, compilar Typst, revisar checklist, publicar no GitHub privado e ensaiar a apresentação.

#bibliography("referencias.bib", style: "associacao-brasileira-de-normas-tecnicas", title: "Referências")
