# Resumo das mudanças

## Só você pode fazer
- **Revogar a chave do Groq** que está no `.env.exemplo` (o repositório é público) e deixar `GROQ_API_KEY=` vazio.
- **Deixar o repositório privado**, com o professor como colaborador, como pede o enunciado.
- **Me adicionar como colaborador** para eu subir a branch `correcoes-revisao`.

## O que foi corrigido
- **Chat (explicador):** dava erro 413 no Groq gratuito, porque mandava o resultado inteiro (cerca de 21.800 tokens). Agora manda um resumo e busca o detalhe por tools. Também parou de inventar plano de estudos.
- **Nomes das habilidades:** o modelo escrevia `atendimento_ao_usuario` e "Noções de SQL", que não casavam com o currículo. A normalização agora trata "_" como espaço e tira esses prefixos.
- **Extrator:** não generaliza mais ("AWS ou Azure" virava "nuvem").
	- O modelo transformava alternativas em uma palavra genérica: "AWS, Azure ou GCP" virava "nuvem", e "Apache Airflow ou outro orquestrador" virava "orquestrador". Mudei a instrução por três motivos:
	1. **O formando perdia pontos que tinha.** O código já trata alternativas e usa a melhor correspondência. Se a vaga pede "AWS ou Azure" e o currículo tem AWS, o requisito conta como atendido. Mas nenhum currículo tem "nuvem", então o requisito ficava como faltante.
	2. **A avaliação contava como erro.** O gabarito das 30 vagas anota `AWS ou Azure ou GCP`. Cada generalização contava como um requisito errado e um faltando.
	3. **Agrupar sinônimos é papel do dicionário.** O caderno (F3) pede que as variações sejam mapeadas por "um dicionário de equivalências mantido pelo grupo". Quando o modelo generaliza, ele faz isso fora do dicionário, sem regra fixa e de um jeito diferente a cada rodada.
- **Lacunas:** cada formando tinha cerca de 15 lacunas "alta", puxadas por vagas de outra área. Agora a prioridade vem da vaga recomendada e das vagas com nota de pelo menos 50. A f01 passou a ter 1 lacuna alta (SQL), não 15.
- **Saídas de `saidas/`:** geradas de novo com o modelo real, não com o modo anotado. Passam no verificador.

## Resultado
- Extração nas 30 vagas: precisão de 0,86 para 0,91 e revocação de 0,87 para 0,91.
- Ranking: 28 de 30 pares na ordem esperada; recomendadas iguais (v04, v07, v24).
- Testes: de 26 para 178, todos passando.

## O que foi adicionado
- 12 currículos fictícios e 3 vagas com armadilhas, com o resultado esperado (`casos_teste/`).
- A apresentação final em pptx e o roteiro de estudo (`apresentacao/`).

## Ainda falta
- Pôr nomes completos e matrículas na capa do relatório (o relatório já está atualizado e compilado, com 11 páginas).
- Corrigir o README, que diz que o Agno não foi executado.
- Preencher o checklist da entrega (6 de 40 itens).
- Gravar o vídeo da demonstração e pôr os nomes do grupo nos slides.

## Mudanças de 11/12
- O módulo saiu de `radar-vagas-m3/` e foi para a raiz do repositório, como pede o enunciado. Agora o `carreira-checar-entrega` dá ✅ rodando na raiz. Recriem o `.venv` na raiz.
- O explicador misturava requisitos de vagas diferentes ao explicar uma vaga. A instrução agora exige consultar cada vaga antes (`ver_vaga`), e o teste passou.
- O README estava desatualizado (26 testes, saídas sem modelo) e foi corrigido.
