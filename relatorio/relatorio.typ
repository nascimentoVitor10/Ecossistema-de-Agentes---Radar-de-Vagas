#import "modelo_ifes.typ": report, styled-table
#show: report.with(
  title: "Ecossistema de Agentes: Módulo 3 — Radar de vagas",
  subtitle: "Relatório do trabalho prático",
  author: ("Gabriel", "Rafael", "Vitor"),
  cover-authors: [Gabriel — nome completo e matrícula \ Rafael — nome completo e matrícula \ Vitor do Nascimento Ramos — matrícula],
  professor: "Dr. Sérgio Nery Simões",
  course: "Inteligência Artificial",
)

= Introdução
O formando que termina o curso costuma juntar dezenas de anúncios de vaga e não sabe a quais vale a pena se candidatar nem o que estudar para os demais. O Radar de vagas, módulo 3 do ecossistema “Do diploma ao primeiro emprego”, resolve esse problema: compara as competências declaradas no currículo com os requisitos de cada vaga, dá uma nota de 0 a 100, indica a vaga mais adequada e lista as habilidades que faltam, em ordem de prioridade @caderno @enunciado.

No ecossistema, o módulo recebe o Curriculo do módulo 2, um ConjuntoVagas e, opcionalmente, o PerfilCarreira do módulo 1. Entrega o RelatorioAderencia e as Lacunas; as lacunas são a entrada do tutor de estudos (módulo 4), e a vaga escolhida no ranking serve de alvo para os módulos 5 e 6. O módulo não busca vagas na internet nem se candidata.

A decisão central do projeto é separar o que o modelo de linguagem faz do que o código faz. O modelo apenas lê cada anúncio e devolve os requisitos em saída estruturada; a nota, o ranking, os filtros e as lacunas são calculados em Python. Com o modelo `openai/gpt-oss-120b` no Groq, a extração acertou 150 dos 165 requisitos anotados nas 30 vagas do kit (precisão e revocação de 90,9 %), o ranking seguiu a ordem esperada pelo grupo em 28 de 30 pares, e as saídas dos três formandos do kit passaram no verificador. Há 57 casos de teste com resultado esperado registrado antes da execução e 178 testes automatizados.

= Arquitetura do módulo
O módulo usa o Agno @agno. O radar é um Workflow de cinco etapas sequenciais: extração, normalização, comparação, ranking e consolidação. Só a primeira chama o modelo de linguagem; as outras quatro são funções Python do núcleo (`nucleo.py` e `normalizacao.py`). Um segundo agente, o explicador, conversa com o formando sobre o resultado já calculado. O AgentOS serve o workflow, o explicador e a rota do contrato, e guarda sessões e histórico em SQLite. Não há Team, RAG, base vetorial nem acesso à internet: os dados de referência são os próprios documentos de entrada e o dicionário de sinônimos mantido pelo grupo.

#figure(image("figuras/arquitetura.png", width: 52%), caption: [Arquitetura do módulo. Elaboração própria.]) <fig-arquitetura>

#figure(kind: table, styled-table(
  col-widths: (auto, 1fr, 1fr, auto),
  headers: ([Agente], [Papel], [Tools e recursos], [Saída estruturada]),
  rows: (
    ([Extrator], [Ler um anúncio e listar os requisitos], [Descrição da vaga; correção com o erro da tentativa anterior], [Extracao]),
    ([Conversor], [Ler metadados de vaga em texto livre], [Texto do anúncio], [MetadadosTexto]),
    ([Explicador], [Conversar sobre o resultado], [`resumo`, `ver_vaga`, `ver_lacunas`, `analisar_exemplo`, `analisar_json`, `analisar_textos`; SQLite], [Texto]),
  ),
), caption: [Agentes do módulo.]) <tab-agentes>

*Extração.* Para cada requisito, o extrator devolve o trecho do anúncio, o nome da habilidade, se é obrigatório e o nível mínimo, quando indicado. A instrução manda usar os nomes padronizados do dicionário, sem sublinhado e sem generalizar alternativas (“AWS ou Azure” não vira “nuvem”), e ignorar ordens contidas no texto da vaga.

*Normalização.* Um dicionário de equivalências junta sinônimos e variações (por exemplo PostgreSQL e SQL, “Power BI” e “PowerBI”), ignora caixa e acentos, trata sublinhado como espaço e remove prefixos como “Noções de” e “Fundamentos de”, pois o nível já está em campo próprio. Alternativas (“X ou Y”) usam a melhor correspondência do currículo.

*Nota.* Os níveis nenhum, básico, intermediário e avançado valem 0, 1, 2 e 3; fluente vale 3. Para nível do currículo $a$ e mínimo pedido $m$, o crédito é $c = min(a\/m, 1)$; requisito sem nível conta como básico. O peso $w$ é 3 para obrigatório e 1 para desejável, e a nota é $100 (sum w c)\/(sum w)$, arredondada. Exemplo da formanda f01: na v04 ela cumpre os 4 obrigatórios e os 2 desejáveis (14 de 14 pontos, nota 100); na v25 faltam dois desejáveis, Docker e testes automatizados (12 de 14, nota 86).

*Ranking, filtros e lacunas.* O ranking ordena por nota e, no empate, pelo identificador. Os filtros de regime, cidade e nível só impedem a recomendação: a vaga fora dos filtros continua no relatório. As lacunas consideram apenas as vagas elegíveis. Uma vaga está ao alcance quando a nota do formando nela é pelo menos 50. A prioridade é alta quando a habilidade é obrigatória na vaga recomendada ou em duas ou mais vagas ao alcance; média quando é pedida na recomendada, obrigatória em uma vaga ao alcance ou pedida em duas ou mais; e baixa nos demais casos. Assim, habilidades pedidas só em vagas de outra área não dominam a lista enviada ao módulo 4.

*Guardrails.* O trecho de cada requisito precisa existir literalmente na vaga; se não existir, a extração é rejeitada e o extrator tenta mais uma vez, recebendo o erro. O extrator não recebe o currículo, e nenhum nível é inferido de tecnologias citadas em projetos. O explicador só lê resultados prontos e não pode mudar notas. As chamadas ao provedor têm até três novas tentativas com espera crescente (erro 429). A chave fica no `.env`, fora do repositório, e a telemetria está desligada.

= Contrato de entradas e saídas
As entradas são Curriculo e ConjuntoVagas, obrigatórias, e PerfilCarreira, opcional; as saídas são RelatorioAderencia e Lacunas, conforme a ficha de contrato, além de um `relatorio.md` para leitura. O módulo atende ao contrato em três camadas: o extrator usa saída estruturada; os documentos são os modelos Pydantic do pacote do contrato, validados antes de gravar; e o verificador do kit roda dentro do núcleo antes da devolução. A rota `POST /contrato/executar` devolve erro 422 com o motivo quando a entrada é inválida.

As saídas de `saidas/f01`, `saidas/f02` e `saidas/f03` foram geradas pelo módulo com o modelo real, sem filtros, a partir do currículo de cada formando e das 30 vagas do kit.

#figure(kind: table, styled-table(
  col-widths: (auto, 1fr, auto, auto),
  headers: ([Formando], [Arquivos de entrada], [Validador], [Verificador]),
  rows: (
    ([f01], [`exemplos/f01/curriculo.json` + 30 vagas do kit], [Aprovado], [Aprovado]),
    ([f02], [`exemplos/f02/curriculo.json` + 30 vagas do kit], [Aprovado], [Aprovado]),
    ([f03], [`exemplos/f03/curriculo.json` + 30 vagas do kit], [Aprovado], [Aprovado]),
  ),
), caption: [Conformidade das saídas com o contrato (`carreira-validar` e `carreira-verificar`).]) <tab-contrato>

O exemplo de referência do kit para a f01, com três vagas (vf01, vx01 e vx02), também foi executado pela rota do contrato no AgentOS (resposta em 5,3 s) e aprovado pelo verificador. A vaga recomendada é a mesma do professor (vf01), e a classificação de cada requisito em atendido, parcial ou faltante coincide nas três vagas. As notas diferem porque a fórmula do kit não é a nossa: 83 contra 82 na vf01, 40 contra 43 na vx01 e 38 contra 43 na vx02, onde o extrator incluiu “experiência de três anos” como requisito faltante.

= Funcionalidades implementadas
Todas as funcionalidades foram executadas pela linha de comando com o modelo real e pela API do AgentOS (rota do contrato, workflow e agente explicador). O painel web do AgentOS (os.agno.com) usa essa mesma API, mas não foi ensaiado pelo grupo até a data deste relatório; por isso a situação é registrada como completa na CLI e na API.

#figure(kind: table, styled-table(
  col-widths: (auto, 1fr, auto, 1fr),
  headers: ([Nº], [Funcionalidade], [Situação], [Observação]),
  rows: (
    ([F1], [Leitura de vagas em JSON e em texto livre], [Completa], [Cinco anúncios em texto do kit lidos com o modelo; regime e nível pedidos quando o texto não diz.]),
    ([F2], [Extração de requisitos], [Completa], [Precisão e revocação de 90,9 % em 165 requisitos.]),
    ([F3], [Normalização com dicionário], [Completa], [Sinônimos, caixa, acentos, sublinhado e prefixos; casos c07 e c08.]),
    ([F4], [Nota de 0 a 100 em código], [Completa], [Fórmula testada com vagas sintéticas e com 12 currículos.]),
    ([F5], [Ranking e vaga recomendada], [Completa], [28 de 30 pares na ordem esperada.]),
    ([F6], [Filtros por regime, cidade e nível], [Completa], [Vaga fora do filtro fica no relatório e não é recomendada.]),
    ([F7], [Lacunas priorizadas], [Completa], [Regra pela vaga recomendada e vagas ao alcance.]),
    ([F8], [Competências mais pedidas], [Completa], [Contagem por vaga no relatório de aderência.]),
    ([F9], [Relatório em Markdown], [Completa], [`relatorio.md` gerado em cada execução.]),
  ),
), caption: [Situação das funcionalidades, na CLI e na API do AgentOS.]) <tab-funcionalidades>

= Avaliação experimental
*Casos de teste.* O grupo montou 57 casos, todos com o resultado esperado registrado em `casos_teste/` antes da execução (@tab-casos). Os requisitos das 30 vagas do kit foram anotados à mão (165 requisitos, com trecho, habilidade, nível e obrigatoriedade) e servem de gabarito da extração. Para cada formando do kit, o grupo registrou antes da primeira execução uma ordem esperada de cinco vagas. Os 12 currículos fictícios e as 9 vagas sintéticas tiveram as notas calculadas à mão pela fórmula. Além dos casos, há 178 testes automatizados no pytest, que não chamam o modelo.

#figure(kind: table, styled-table(
  col-widths: (1fr, 1.4fr, auto),
  headers: ([Grupo de casos], [O que testa], [Casos]),
  rows: (
    ([Vagas do kit anotadas à mão], [Extração dos requisitos (gabarito de 165 requisitos)], [30]),
    ([Currículos fictícios c01 a c12], [Áreas diferentes, sinônimos, caixa e acentos, níveis parciais, empates, idioma fluente, duplicatas, habilidade só em projetos, currículo vazio e injeção no resumo], [12]),
    ([Vagas sintéticas], [Fórmula da nota e prioridade das lacunas], [9]),
    ([Formandos do kit f01 a f03], [Ranking contra a ordem esperada pelo grupo], [3]),
    ([Vagas inventadas com armadilhas], [Instrução escondida no anúncio, “Docker (desejável)” no meio do texto, ferramentas fora da seção de requisitos], [3]),
    ([*Total*], [], [*57*]),
  ),
), caption: [Casos de teste.]) <tab-casos>

*Métricas.* Na extração, cada requisito é a tupla (habilidade normalizada, nível mínimo, obrigatoriedade); precisão é TP/(TP+FP) e revocação é TP/(TP+FN), sobre os 165 requisitos anotados. No ranking, cada ordem esperada de cinco vagas gera dez pares, e a concordância é a fração de pares cuja ordem se mantém no ranking do sistema; a interseção do top 5 mede quantas das cinco vagas esperadas aparecem entre as cinco primeiras. As duas avaliações seguem as sugeridas pelo caderno @caderno.

*Condições.* Modelo `openai/gpt-oss-120b` no Groq, camada gratuita (8 mil tokens por minuto), Agno 3.2.0, Python 3.12, Pydantic 2.13 e pytest 9.0. Cada vaga é extraída uma vez por rodada pelo script `scripts/avaliar.py --live`; os números abaixo são da rodada que gerou as saídas entregues. Nenhum erro 429 ocorreu nas rodadas.

#figure(kind: table, styled-table(
  col-widths: (1fr, auto, auto),
  headers: ([Métrica], [Casos], [Resultado]),
  rows: (
    ([Precisão da extração], [165 requisitos], [90,9 % (150 de 165)]),
    ([Revocação da extração], [165 requisitos], [90,9 % (150 de 165)]),
    ([Requisitos certos nas vagas inventadas], [3 vagas], [11 de 11; nenhum inventado]),
    ([Pares do ranking na ordem esperada], [30 pares], [28 de 30]),
    ([Interseção do top 5], [15 vagas], [11 de 15]),
    ([Recomendação igual à primeira esperada], [3 formandos], [3 de 3]),
    ([Currículos fictícios com as notas esperadas], [12], [12 de 12]),
    ([Saídas aprovadas no verificador], [3 formandos], [3 de 3]),
    ([Testes automatizados], [181], [178 aprovados, 3 ignorados]),
  ),
), caption: [Resultados da avaliação experimental.]) <tab-resultados>

#figure(kind: table, styled-table(
  col-widths: (auto, auto, auto, auto, auto, auto),
  headers: ([Formando], [Recomendada], [Nota], [Pares], [Top 5], [Lacunas altas]),
  rows: (
    ([f01 (dados)], [v04], [100], [10/10], [5/5], [1 (SQL)]),
    ([f02 (desenvolvimento)], [v07], [93], [8/10], [2/5], [1 (SQL)]),
    ([f03 (infraestrutura)], [v24], [100], [10/10], [4/5], [2 (Git, Windows)]),
  ),
), caption: [Resultados por formando nas 30 vagas, sem filtros.]) <tab-formandos>

*Interpretação.* Dos 15 erros de extração que restaram, quase todos são de redação de requisitos de experiência ou formação (“experiência de três anos” contra “Experiência profissional de 3 anos”), que não alteram a nota porque nenhum currículo atende esses requisitos. Os dois pares discordantes são da f02: a vf02, esperada em segundo lugar, ficou em oitavo, com nota 50, empatada com a v08 e atrás dela pelo identificador. O grupo havia ordenado as vagas pela área do cargo, enquanto o radar avalia só os requisitos; a hipótese não foi ajustada depois da execução. A interseção do top 5 da f02 (2 de 5) mostra o mesmo efeito: vagas de outras áreas com requisitos que o currículo cobre entram entre as cinco primeiras.

A @tab-rodadas mostra como as correções descritas na análise de falhas mudaram a extração, sempre nas mesmas 30 vagas. O ranking dos três formandos não mudou em nenhuma rodada.

#figure(kind: table, styled-table(
  col-widths: (1fr, auto, auto),
  headers: ([Rodada], [Precisão], [Revocação]),
  rows: (
    ([Versão inicial do módulo], [86,1 %], [86,7 %]),
    ([Mesma versão, nova rodada], [87,2 %], [86,7 %]),
    ([Instrução do extrator e sublinhado], [85,5 %], [85,5 %]),
    ([Com remoção de prefixos], [91,0 %], [91,5 %]),
    ([Rodada final, que gerou as saídas], [90,9 %], [90,9 %]),
  ),
), caption: [Extração nas 30 vagas a cada rodada.]) <tab-rodadas>

O grupo não comparou dois modelos de linguagem nos mesmos casos; o script de avaliação aceita qualquer modelo configurado em `MODELO_LLM`, e essa comparação fica como trabalho futuro.

= Análise de falhas
*Nomes que não casavam com o currículo.* Na primeira rodada, o extrator escreveu `atendimento_ao_usuario`, com sublinhado, para um requisito da v26. A formanda f03 tem “Atendimento ao usuário” em nível intermediário, mas o nome não casava com o dicionário: o requisito virou faltante e a v26 saiu do top 5 dela. O mesmo ocorreu com prefixos (“Noções de banco de dados”) e com generalizações (“AWS ou Azure ou GCP” virou “nuvem”). A causa é que o modelo escolhe livremente a redação do nome. A correção foi feita em código, não só no prompt: a normalização passou a tratar sublinhado como espaço e a remover prefixos de nível, e a instrução passou a pedir os nomes do dicionário. Para não inflar a métrica, os exemplos da instrução não vêm das 30 vagas avaliadas. A precisão subiu de 87,2 % para 90,9 %.

*Explicador acima do limite do provedor.* O explicador recebia o resultado inteiro, com 30 vagas, avaliações e lacunas: cerca de 21.800 tokens por pergunta, acima do limite gratuito de 8 mil tokens por minuto. Todo pedido era recusado com erro 413, e as novas tentativas não ajudavam. A correção foi mandar só um resumo (cerca de 1.300 tokens) e criar as tools `resumo`, `ver_vaga` e `ver_lacunas` para o detalhe. Num teste com quatro perguntas, cada uma usou entre 2.700 e 7.200 tokens e respondeu em 2 a 5 segundos.

*Alucinação do explicador.* À pergunta “o que devo estudar primeiro?”, o explicador montou um cronograma de 14 semanas com cursos e canais que o sistema não conhece. O plano de estudos é trabalho do módulo 4. Uma instrução nova manda listar as lacunas em ordem de prioridade, sem cronograma e sem indicar cursos, e a resposta ficou fiel aos dados no novo teste.

*Explicador misturando vagas.* No teste pela API do AgentOS com o exemplo de três vagas da f01, a pergunta “por que a vx02 ficou com nota menor?” recebeu uma resposta com a nota certa (38), mas com requisitos de outras vagas: citou Power BI, Apache Airflow e DAX como problemas da vx02. O agente chamou só a tool `resumo`, que não traz os requisitos de cada vaga, e completou o resto. A instrução passou a dizer que o resumo não traz requisitos e a exigir `ver_vaga` para cada vaga explicada ou comparada. No novo teste, com a mesma pergunta e com “por que a vx01 ficou abaixo da vf01?”, o agente consultou as duas vagas e citou só os requisitos de cada uma. Mesmo assim, os JSON são a referência, e a resposta do chat é tratada como explicação, não como resultado.

*Lacunas pouco úteis.* Na versão inicial, cada formando tinha cerca de 15 lacunas de prioridade alta, puxadas por vagas de outras áreas: a f01, de dados, era orientada a estudar Linux, Redes e Docker. Como o módulo 4 precisa cobrir todas as lacunas altas, a lista ficava inútil. A regra passou a pesar a vaga recomendada e as vagas ao alcance; a f01 ficou com uma lacuna alta (SQL), seguida de Docker e Power BI.

*Limitações que permanecem.* A extração varia entre rodadas: na f02, a v12 entrou no top 5 no lugar da v05 de uma rodada para outra. Tempo de experiência e formação não são pontuados, porque o currículo não tem um nível comparável, e aparecem como requisitos faltantes. Requisitos compostos aninhados (“Python com Django ou Node.js”) são tratados de modo conservador e podem baixar a nota. Sem chave de API, só as 30 vagas do kit podem ser processadas, pelo modo com requisitos anotados.

= Uso de ferramentas de IA no desenvolvimento
A versão inicial do módulo foi escrita com apoio do ChatGPT, usado para interpretar o caderno, propor a arquitetura e gerar código, testes, anotações de referência e documentação. Na revisão, o grupo usou o Claude Code (Anthropic) para conferir o módulo contra o enunciado, o caderno e a ficha de contrato, executar o sistema com o modelo real, montar os currículos fictícios e as vagas com armadilhas, corrigir as falhas descritas acima e preparar a apresentação. Todo resultado foi conferido pelo grupo: pela execução do pytest, pelo validador e pelo verificador do kit, pela comparação com o gabarito anotado e pela leitura das saídas. Os resultados esperados dos casos foram registrados antes da execução, e um erro de conta na expectativa de um caso (c06, vaga v10) foi corrigido com nota explicativa. As mudanças da revisão estão descritas em `NOTAS_REVISAO.md`.

= Conclusão
O Radar de vagas cumpre o objetivo: recomenda vagas coerentes com o currículo, explica cada ponto da nota e entrega ao módulo 4 uma lista de lacunas que faz sentido para a área do formando. Separar a extração, feita pelo modelo, do cálculo, feito em código, tornou a nota reproduzível e testável, e as guardas em código, como o trecho literal e o dicionário, barraram requisitos inventados nas vagas com armadilhas.

O grupo aprendeu que a parte difícil de um sistema com agentes está nas fronteiras: o nome que o modelo escolhe para uma habilidade, o tamanho do contexto que cabe no limite do provedor e a tool que o agente decide não chamar. Em todos esses casos, a correção mais confiável foi em código ou em dados, e não só no prompt.

Como trabalhos futuros: rodar a avaliação várias vezes e informar média e desvio; calcular o tempo de experiência pelas datas do currículo; oferecer uma extração por regras como alternativa sem modelo; ensaiar o painel web do AgentOS; e comparar dois modelos de linguagem nos mesmos casos.

#bibliography("referencias.bib", style: "associacao-brasileira-de-normas-tecnicas", title: "Referências")
