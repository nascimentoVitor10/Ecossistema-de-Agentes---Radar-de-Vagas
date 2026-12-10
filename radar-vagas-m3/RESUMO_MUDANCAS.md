# Resumo das mudanças

Vitor, versão curta. Os detalhes estão em `NOTAS_REVISAO.md`.

## Só você pode fazer
- **Revogar a chave do Groq** que está no `.env.exemplo` (o repositório é público) e deixar `GROQ_API_KEY=` vazio.
- **Deixar o repositório privado**, com o professor como colaborador, como pede o enunciado.
- **Me adicionar como colaborador** para eu subir a branch `correcoes-revisao`.

## O que foi corrigido
- **Chat (explicador):** dava erro 413 no Groq gratuito, porque mandava o resultado inteiro (cerca de 21.800 tokens). Agora manda um resumo e busca o detalhe por tools. Também parou de inventar plano de estudos.
- **Nomes das habilidades:** o modelo escrevia `atendimento_ao_usuario` e "Noções de SQL", que não casavam com o currículo. A normalização agora trata "_" como espaço e tira esses prefixos.
- **Extrator:** não generaliza mais ("AWS ou Azure" virava "nuvem").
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
- Atualizar as tabelas de resultado do `relatorio/relatorio.typ` e compilar o PDF.
- Corrigir o README, que diz que o Agno não foi executado.
- Preencher o checklist da entrega (6 de 40 itens).
- Gravar o vídeo da demonstração e pôr os nomes do grupo nos slides.
