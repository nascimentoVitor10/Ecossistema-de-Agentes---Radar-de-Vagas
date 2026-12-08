# Insumos dos módulos

Arquivos de apoio para o desenvolvimento e a avaliação de cada módulo. Todos os dados são fictícios.

| Pasta ou arquivo | Módulo | Conteúdo |
|---|---|---|
| `comum/roteiros_formandos.json` | 1 e 2 | Respostas que cada formando fictício daria nas conversas, para simular o formando nos testes. Os currículos de `f01`, `f02` e `f03` estão em `exemplos/<id>/curriculo.json`; `f04` a `f15` servem apenas para o orientador de carreira. |
| `m1_orientador/catalogo_areas/` | 1 | Catálogo de nove áreas de atuação em TI (descrição, dia a dia, competências, cargos de entrada, disciplinas relacionadas), para a base de conhecimento do orientador. |
| `m2_tutor_curriculos/curriculos_antigos/` | 2 | Currículos desorganizados de `f01`, `f02` e `f03`, para testar a importação; o de `f01` está desatualizado e precisa ser confirmado com a formanda. |
| `m2_tutor_curriculos/modelo_curriculo.typ` | 2 | Modelo de currículo de uma página em Typst, que lê um arquivo `Curriculo` em JSON. Compilação: `typst compile modelo_curriculo.typ --input curriculo=curriculo.json`. |
| `m2_tutor_curriculos/pedidos_adversariais.json` | 2 | Vinte pedidos de formandos para testar a fidelidade do tutor; alguns devem ser recusados e outros atendidos. |
| `m3_radar_vagas/conjunto_vagas.json` | 3 | Entrada do radar: 30 vagas (`ConjuntoVagas`) com os requisitos vazios, a serem extraídos das descrições. |
| `m3_radar_vagas/vagas_texto/` | 3 | Cinco das vagas em texto livre, uma por arquivo, para testar a leitura de texto. |
| `m4_tutor_estudos/respostas_simuladas.json` | 4 | Respostas de formandos a exercícios (objetivos, discursivos e de código), para testar o avaliador. |
| `m5_preparador_entrevistas/rubrica_entrevista.md` | 5 | Rubrica de avaliação das respostas de entrevista. |
| `m5_preparador_entrevistas/respostas_candidatos.json` | 5 | Respostas de candidatos de qualidade variada para as vagas-alvo, para testar o avaliador, e pedidos de formandos para testar a fidelidade. |
| `m6_mentor_integracao/empresa_vertice/` | 6 | Documentos da empresa fictícia Vértice Logística: apresentação, glossário, manuais de três setores, procedimentos e descrições de três cargos. |
| `m6_mentor_integracao/vagas_alvo/` | 6 | Vagas-alvo na Vértice para `f01`, `f02` e `f03` (`VagaAlvo`). |
| `m6_mentor_integracao/perguntas_teste.json` | 6 | Perguntas de formandos sobre a empresa; algumas têm resposta nos documentos e outras não. |

Para a avaliação experimental, cada grupo define o resultado esperado dos seus casos de teste antes de executar o módulo, a partir destes insumos e de casos próprios.
