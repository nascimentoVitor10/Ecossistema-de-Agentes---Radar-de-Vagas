# Revisão do Radar de vagas (módulo 3)

Vitor, este arquivo junta o que encontramos ao testar o seu código contra o enunciado, o caderno do módulo 3 e a ficha de contrato. Ele vai sendo atualizado conforme aparecem coisas novas.

Legenda:
- ⚠️ **Só você pode fazer.**
- ✅ **Já corrigido na nossa cópia.** Ainda não está no seu GitHub.
- 💡 **Proposta.** Ainda não foi feita.

Última atualização: 11/12/2026.

---

## Resumo

O módulo funciona, e a parte principal está de acordo com o caderno:
- extração dos requisitos;
- nota calculada em código;
- ranking, filtros e lacunas;
- rota `POST /contrato/executar` e comandos `executar`, `conversar` e `servir`;
- saídas que passam no verificador do kit.

Testamos com o modelo real (Groq, `openai/gpt-oss-120b`). Os problemas abaixo são, em ordem: segurança, entrega e qualidade.

---

## 1. Urgente

### ⚠️ 1.1 Chave do Groq exposta no repositório
O `.env.exemplo` tem uma chave real do Groq, e o repositório é público: qualquer pessoa pode usar a chave.

O que fazer:
1. Revogar a chave em https://console.groq.com/keys.
2. Deixar no `.env.exemplo` só `GROQ_API_KEY=` (vazio).

Apagar o arquivo não basta, porque a chave continua no histórico do git. Por isso, revogar é o que resolve. O `carreira-checar-entrega` não detecta esse problema: mostra ✅ mesmo assim.

### ⚠️ 1.2 Repositório público
O enunciado pede repositório **privado**, com o professor como colaborador.

---

## 2. Problemas encontrados e o que foi feito

### ✅ 2.1 A conversa (agente explicador) não funcionava na camada gratuita
- **O que acontecia:** o explicador recebia o resultado inteiro (30 vagas, avaliações e lacunas), cerca de 21.800 tokens por pedido. O limite gratuito do Groq para esse modelo é de 8.000 tokens por minuto. O Groq recusava todo pedido com erro 413, e o tratamento de nova tentativa não ajuda, porque o pedido é sempre grande demais.
- **Onde afeta:** `radar-vagas conversar` e o chat pelo os.agno.com ou pela Agent UI. A demonstração da conversa falharia.
- **O que foi feito:** o explicador agora recebe só um resumo, cerca de 1.300 tokens com as instruções, e busca o detalhe por três tools novas:
  - `resumo(id_formando)`: vaga recomendada, ranking (posição, ID, título, nota) e as principais lacunas.
  - `ver_vaga(id_vaga)`: requisitos com o trecho da vaga, atendidos, parciais e faltantes, nota e a regra da nota.
  - `ver_lacunas()`: lacunas com as vagas que pedem cada uma.
- **De onde vêm os resultados:** o serviço guarda cada resultado da rota do contrato e da CLI, e também lê `saidas/<id>/`. Assim, no chat, um pedido como "resuma o f01" funciona sem rodar tudo de novo.
- **As tools `analisar_*`** agora devolvem o resumo, e não o JSON inteiro.
- **Teste real:** 4 perguntas, cada uma entre 2.700 e 7.200 tokens e 2 a 5 segundos. Todas as respostas foram corretas.
- **Arquivos:** `src/radar_vagas/agno_runtime.py`, `src/radar_vagas/cli.py` e o novo `tests/test_explicador.py`.

### ✅ 2.2 O explicador inventava plano de estudos com cursos
- **O que acontecia:** à pergunta "o que devo estudar primeiro?", ele montou um cronograma de 14 semanas com nomes de cursos e canais que o sistema não tem. Isso é alucinação, e o plano de estudos é tarefa do módulo 4.
- **O que foi feito:** uma instrução nova manda listar as lacunas em ordem de prioridade com as vagas, sem cronograma e sem indicar cursos, livros ou sites. Testado de novo: a resposta ficou fiel aos dados.

### ✅ 2.3 Normalização: o modelo devolvia nomes que não casavam com o currículo
- **O que acontecia:**
  - Nomes com sublinhado: `atendimento_ao_usuario`, `trabalho_em_equipe`.
  - Prefixos de nível no nome: "Noções de banco de dados", "Fundamentos de segurança da informação".
  - Plural e singular: "banco de dados relacionais" não virava SQL.
- **Consequência:** o requisito ficava como faltante, mesmo com o formando tendo a habilidade. Exemplo: numa rodada, a v04 da f01 caiu de 100 para 79.
- **O que foi feito, em `normalizacao.py`:**
  - "_" passa a valer como espaço.
  - Os prefixos "Noções de", "Fundamentos de" e "Conhecimento em" são removidos do nome. O nível já vai em `nivel_minimo`.
  - "Banco de dados relacionais" entrou como sinônimo de SQL.
- **Testes:** 7 casos novos em `tests/test_nucleo.py`.

### ✅ 2.4 O extrator generalizava nomes
- **O que acontecia:** "AWS ou Azure ou GCP" virava "nuvem", e "Apache Airflow ou outro orquestrador" virava "orquestrador". As alternativas se perdiam.
- **O que foi feito, em `extracao.py`:** a instrução agora:
  - manda usar os nomes padronizados do dicionário (`GRUPOS`), com espaços e sem sublinhado;
  - proíbe generalizar;
  - pede o trecho resumido para formação e experiência.
- **Cuidado tomado:** os exemplos da instrução **não** vêm das 30 vagas avaliadas. Se viessem, a métrica ficaria inflada.

**Efeito das correções 2.3 e 2.4** nas 30 vagas do kit (`scripts/avaliar.py --live`):

| Rodada | Precisão | Revocação |
|---|---|---|
| Sua rodada original | 0,861 | 0,867 |
| Nossa rodada, sem correção | 0,872 | 0,867 |
| Só sublinhado e instrução | 0,855 | 0,855 |
| **Com tudo (inclui os prefixos)** | **0,910** | **0,915** |

O ranking não mudou em nenhuma rodada (pares na ordem esperada pelo grupo): f01 10/10, f02 8/10, f03 10/10. As saídas de `saidas_llm/` passam no verificador.

Os erros que sobraram são quase todos de redação de experiência ou formação ("experiência de três anos" contra "Experiência profissional de 3 anos"). Eles não mudam a nota, porque nenhum currículo atende esses requisitos.

### ✅ 2.5 Lacunas priorizadas usando todas as 30 vagas
- **O que acontecia:** a f01 quer ser analista de dados, e o radar mandava ela estudar primeiro Linux, Redes e Docker, porque essas habilidades aparecem em muitas vagas de infraestrutura. Cada formando tinha cerca de 15 lacunas "alta". Isso é ruim porque essa lista é a entrada do tutor de estudos (módulo 4), e o verificador dele exige que o plano cubra **todas** as lacunas altas.
- **O que foi feito, em `nucleo.py` (`consolidar` e a nova `prioridade_lacuna`):**
  - Só contam as vagas **elegíveis** (as que passam nos filtros do perfil ou da CLI).
  - Uma vaga está **ao alcance** quando a nota do formando nela é pelo menos 50 (`NOTA_AO_ALCANCE`).
  - **Alta:** obrigatória na vaga recomendada, ou obrigatória em 2 ou mais vagas ao alcance.
  - **Média:** pedida na recomendada, obrigatória em 1 vaga ao alcance, ou pedida em 2 ou mais vagas ao alcance.
  - **Baixa:** o resto, isto é, habilidades pedidas só em vagas distantes, em geral de outra área.
  - **Ordem dentro da prioridade:** relevância (soma de peso × nota das vagas que pedem; obrigatório 3, desejável 1), depois frequência, depois nome.
  - Continua seguindo o caderno ("frequência e obrigatoriedade"), agora ponderado pela aderência.
- **Por que não bastou filtrar:** as saídas da entrega rodam **sem perfil**, então todas as 30 vagas são elegíveis. Além disso, a vaga recomendada da f01 (v04) tem nota 100 e nenhuma lacuna. Por isso a regra usa a nota de cada vaga.
- **Resultado com os requisitos anotados:**

  | Formando | Antes: top 3 | Depois: top 3 | Lacunas altas (antes → depois) |
  |---|---|---|---|
  | f01 (dados) | Linux, Redes, Docker | SQL, Docker, Power BI | 15 → 1 |
  | f02 (dev) | SQL, Linux, Redes | SQL, pandas, Linux | 15 → 1 |
  | f03 (infra) | SQL, Git, Python | Git, Windows, Comunicação | 15 → 2 |

  Com o perfil, as vagas fora dos filtros saem da lista: a f01 cai de 59 lacunas para 19. Todas as saídas continuam passando no verificador.
- **Testes:** a regra (6 casos), o caso da f01 (Linux fica baixa), "alta só com vaga ao alcance ou recomendada" para todos os currículos, e as lacunas respeitando os filtros. O esperado das vagas sintéticas foi atualizado, com a regra antiga registrada em `esperado.json`.
- **Documentação atualizada:** README (limitações), `docs/ENTENDIMENTO_TECNICO.md`, `relatorio/relatorio.typ` e o título da seção no `relatorio.md`.
- As saídas de `saidas/` já foram geradas de novo com a regra nova (ver 2.6).

### ✅ 2.6 As saídas da entrega não foram produzidas pelo extrator
- **O que acontecia:** `saidas/f01..f03` foram geradas com os requisitos anotados à mão (`--modo-anotado`), e o caderno diz que o conteúdo deve ser produzido pelo módulo. Elas também usavam a regra antiga das lacunas.
- **O que foi feito:** rodamos `python scripts/avaliar.py --live`, que extrai as 30 vagas uma vez com o modelo e roda o workflow para f01, f02 e f03. Depois copiamos `saidas_llm/fXX/` para `saidas/fXX/`. O `relatorio.md` agora mostra a origem `groq:openai/gpt-oss-120b`.
- **Conferência:** o `carreira-verificar` e o `carreira-validar` aprovam os três formandos, e o `carreira-checar-entrega` dá ✅ nas três saídas.
- **Comparação com as antigas** (que continuam no histórico do git):

  | Formando | Recomendada | Top 5 | Lacunas altas (antes → agora) | Top 3 lacunas agora |
  |---|---|---|---|---|
  | f01 | v04 (100), igual | igual | 15 → 1 | SQL, Docker, Power BI |
  | f02 | v07 (93), igual | v12 entrou no lugar da v05 | 15 → 1 | SQL, pandas, Linux |
  | f03 | v24 (100), igual | igual | 15 → 2 | Git, Windows, Comunicação |

  A diferença no top 5 da f02 vem da extração do modelo na v12 (ver 2.9).
- **Relatório:** o `relatorio/relatorio.typ` já foi atualizado com esses resultados (ver 2.13).

### 💡 2.7 O README contradiz os resultados
O README diz que o Agno não foi executado, mas `casos_teste/resultado_llm.json` tem uma rodada real com o Groq. Atualizar o README com o estado atual.

### 💡 2.8 Sem extração sem modelo para vagas novas
Sem chave de API, o módulo só funciona com as 30 vagas do kit (modo anotado). Para qualquer vaga nova, o Groq é obrigatório. Não é erro, mas vale registrar como limitação no relatório.

### 💡 2.9 Variação entre rodadas do modelo
A mesma vaga (v04) foi extraída certo numa rodada e errado em outra. Também apareceram erros pontuais:
- Inglês marcado como obrigatório na v08;
- "pytest ou Automação" virou "Java ou Python" na v12;
- o nível de HTML e CSS se perdeu na v13.

Vale citar na análise de falhas do relatório. O ideal seria rodar a avaliação mais de uma vez e informar a média.

### ✅ 2.10 Estrutura do repositório
O módulo estava na subpasta `radar-vagas-m3/`, mas o enunciado pede README, `CHECKLIST.md`, `saidas/`, `casos_teste/` e `relatorio/` na raiz, e o `carreira-checar-entrega` rodado na raiz dava 11 ❌. O conteúdo foi movido para a raiz (`git mv`, o histórico se mantém). Agora o conferidor na raiz dá tudo ✅, exceto o aviso do checklist. A cópia do kit continua em `kit-ecossistema/`, só como referência: `carreira-checar-entrega radar_vagas --kit kit-ecossistema`.
- Quem já tinha o `.venv` dentro de `radar-vagas-m3/` precisa recriá-lo na raiz (passo 1 do README).
- O README foi atualizado: a seção "Estado desta entrega" ainda dizia 26 testes e saídas sem modelo.

### 💡 2.11 Pendências da entrega
- ~~`relatorio/relatorio.pdf` é uma prévia que não foi compilada pelo Typst.~~ Feito, ver 2.13.
- `CHECKLIST.md` tem 6 de 40 itens marcados e nenhum responsável.
- O código está muito compactado (várias instruções por linha). Na arguição, todos precisam explicar partes que não escreveram, então vale reformatar.

### ✅ 2.12 O explicador mistura requisitos de vagas diferentes
- **O que acontece:** testando pela API do AgentOS com o exemplo de 3 vagas da f01 (vf01, vx01, vx02), a pergunta "por que a vx02 ficou com nota menor?" teve a nota certa (38), mas citou Power BI, Apache Airflow e DAX como problemas da vx02. Esses requisitos são da vf01 e da vx01.
- **Causa:** o agente chamou só a tool `resumo`, que não traz os requisitos de cada vaga, e completou o resto por conta própria.
- **Correção:** a instrução do explicador (`src/radar_vagas/agno_runtime.py`) agora diz que o resumo não traz requisitos e exige `ver_vaga` para cada vaga explicada ou comparada; se a pergunta não diz com qual vaga comparar, usa a recomendada.
- **Teste:** "por que a vx02 ficou com nota menor?" e "por que a vx01 ficou abaixo da vf01?" pela API do AgentOS. O agente chamou `ver_vaga` nas duas vagas e os requisitos citados batem com o JSON. Cada pergunta usou cerca de 7.200 a 7.900 tokens, perto do limite de 8 mil por minuto da camada gratuita.
- Está no relatório, na análise de falhas.

### ✅ 2.13 Relatório Typst atualizado e compilado
- O `relatorio/relatorio.typ` dizia que o modelo nunca tinha sido executado, com 26 testes e precisão "não medida". O `relatorio.pdf` era uma prévia feita com ReportLab, não com o Typst.
- Reescrevemos com os resultados reais: precisão e revocação de 90,9 %, 28 de 30 pares, 57 casos de teste, 178 testes automatizados, a comparação com o exemplo do professor e as falhas encontradas (2.1, 2.2, 2.3, 2.5 e 2.12).
- Compilado com Typst 0.15.1: 11 páginas no total, sendo 9 de conteúdo (o limite é 12, sem capa, sumário e referências).
- **Falta:** nomes completos e matrículas na capa (`cover-authors`).
- O `referencias.bib` foi ajustado para o Agno aparecer com endereço e data de acesso.

---

## 3. Testes adicionados

| Arquivo | O que testa |
|---|---|
| `casos_teste/curriculos_falsos/` | 12 currículos fictícios (c01 a c12) e um perfil; os resultados esperados ficam em `esperado.json`, calculados à mão antes de rodar |
| `tests/test_bateria_curriculos.py` | Os casos acima, mais vagas sintéticas e propriedades gerais (detalhes abaixo) |
| `casos_teste/vagas_inventadas/` | 3 vagas que não estão nas anotações, com armadilhas; resultado com o modelo real: 11/11 requisitos certos |
| `tests/test_explicador.py` | As tools do explicador: conteúdo e tamanho abaixo do limite, sem chamar o modelo |
| `tests/test_nucleo.py` | Mais 7 casos de normalização |

**Os 12 currículos cobrem:**
- perfis de área: front-end, infraestrutura e dados;
- sinônimos e acentos;
- níveis parciais e empates desfeitos pelo ID;
- tecnologia citada só em projetos, que não pode contar;
- injeção no texto do currículo;
- filtros, perfil de outro formando e filtro impossível (422 na API).

**As propriedades valem para todos os currículos:**
- nada é atendido sem estar no currículo;
- as lacunas batem com os níveis do currículo;
- o resultado é sempre o mesmo;
- ganhar uma habilidade nunca baixa uma nota.

**As 3 vagas inventadas testam:**
- injeção na descrição da vaga;
- responsabilidades e ferramentas citadas fora dos requisitos;
- "(desejável)" dentro da lista de requisitos;
- "noções" valendo básico.

**Resultado:** 178 testes passam. Os 3 pulados são o teste opcional com o modelo real e dois casos de currículo sem habilidades.

Uma observação honesta: na bateria, um valor esperado meu estava errado (v10 do c06: o certo é 5, não 0). Corrigi e registrei a correção em `esperado.json`. O módulo estava certo.

---

## 4. Arquivos alterados (nada commitado ainda)

- `src/radar_vagas/agno_runtime.py`: explicador com resumo e tools novas (itens 2.1 e 2.2).
- `src/radar_vagas/cli.py`: `conversar` passa só o resumo (2.1).
- `src/radar_vagas/normalizacao.py`: sublinhado, prefixos e sinônimo (2.3).
- `src/radar_vagas/extracao.py`: instrução do extrator (2.4).
- `src/radar_vagas/nucleo.py`: regra de prioridade das lacunas (2.5).
- `src/radar_vagas/relatorios.py`: título da seção de lacunas no `relatorio.md` (2.5).
- `README.md`, `docs/ENTENDIMENTO_TECNICO.md` e `relatorio/relatorio.typ`: texto da regra das lacunas (2.5).
- `tests/test_nucleo.py`: testes de normalização.
- Novos: `tests/test_bateria_curriculos.py`, `tests/test_explicador.py`, `casos_teste/curriculos_falsos/` e `casos_teste/vagas_inventadas/`.
- `casos_teste/resultado_llm.json`: sobrescrito com a última rodada, a que gerou as saídas (precisão 0,909 / revocação 0,909).
- `saidas/f01`, `saidas/f02` e `saidas/f03`: geradas de novo com o modelo e a regra nova das lacunas (2.6).
- Novo: `apresentacao/apresentacao_radar_vagas.pptx`, a apresentação final em 16 slides, na ordem do modelo do professor, com animações e um slide reservado para o vídeo da demonstração. O gerador está em `apresentacao/gerador/` (`gerar.js` com pptxgenjs e `animar.py` para as animações). Faltam os nomes e e-mails dos integrantes 2 e 3 e o vídeo.
- `relatorio/relatorio.typ`, `relatorio/relatorio.pdf` e `relatorio/referencias.bib`: relatório com os resultados reais (2.13).
- Novo: `apresentacao/roteiro/index.html`, o guia de estudo da apresentação, com o roteiro de fala de cada slide e as perguntas prováveis. Ordem de fala: Gabriel (slides 1 a 5), Vitor (6 a 10) e Rafael (11 a 15).
