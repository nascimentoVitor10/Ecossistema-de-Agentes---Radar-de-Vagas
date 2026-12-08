# Ficha de contrato — Módulo 5: Preparador de entrevistas

Identificador do módulo: `preparador_entrevistas`. Use esse valor em `cabecalho.modulo` de todas as saídas.

Todos os documentos são arquivos JSON em UTF-8. O JSON Schema de cada documento está em `esquemas/<Documento>.schema.json`, e os modelos Pydantic, no pacote `carreira_contratos`.

## Entradas

| Documento | Obrigatória | Arquivo de exemplo |
|---|---|---|
| `VagaAlvo` | sim | `exemplos/f01/vaga_alvo.json` |
| `Curriculo` | não | `exemplos/f01/curriculo.json` |

Outras entradas: conversa com o formando.

## Saídas

| Documento | Exemplo de formato |
|---|---|
| `PlanoPreparacaoEntrevista` | `exemplos/f01/plano_preparacao_entrevista.json` |
| `RelatorioEntrevista` | `exemplos/f01/relatorio_entrevista.json` |

Os exemplos de saída mostram o formato esperado; o conteúdo deve ser produzido pelo módulo.

## Rotas do contrato

- `POST /contrato/iniciar`: recebe as entradas e devolve `{"id_sessao": ..., "mensagem": ...}`.
- A conversa continua pelas rotas padrão do AgentOS ou pela interface gráfica, na mesma sessão.
- `GET /contrato/resultado/{id_sessao}`: devolve as saídas construídas a partir da sessão.

O corpo das rotas é um objeto JSON cujas chaves são os nomes dos documentos de entrada em minúsculas com sublinhado (por exemplo, `curriculo`, `vaga_alvo`, `conjunto_vagas`), mais `id_formando` quando nenhum documento de entrada é enviado; a resposta segue a mesma convenção quando há mais de uma saída.

## Verificação

Com os exemplos do kit, a partir da pasta do kit (confere o formato):

```bash
carreira-verificar preparador_entrevistas --entrada exemplos/f01/vaga_alvo.json exemplos/f01/curriculo.json --saida exemplos/f01/plano_preparacao_entrevista.json exemplos/f01/relatorio_entrevista.json
```

Com as saídas do grupo, a partir da pasta do repositório (repita para f02 e f03):

```bash
carreira-verificar preparador_entrevistas --entrada caminho/do/kit/exemplos/f01/vaga_alvo.json caminho/do/kit/exemplos/f01/curriculo.json --saida saidas/f01/plano_preparacao_entrevista.json saidas/f01/relatorio_entrevista.json
```

Cada saída também deve passar no `carreira-validar`. Antes de entregar, rode `carreira-checar-entrega preparador_entrevistas --kit caminho/do/kit`.

O verificador confere, além do formato, a coerência entre entradas e saídas (identificadores, referências e fidelidade ao currículo). Não avalia a qualidade do conteúdo.

## Campos dos documentos deste módulo

Todo documento começa com o campo `cabecalho`:

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `versao_contrato` | str | não | Versão do contrato usada, por exemplo "1.0". |
| `modulo` | str | sim | Identificador do módulo que gerou o documento (por exemplo, "radar_vagas"); arquivos do kit usam "kit". |
| `gerado_em` | datetime | sim | Data e hora de geração, no formato ISO 8601. |
| `id_formando` | str | sim | Identificador do formando a que o documento se refere. |

### VagaAlvo

Uma única vaga, entrada dos módulos que trabalham com a vaga escolhida (tutor de currículos, preparador de entrevistas e mentor de integração).

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `cabecalho` | Cabecalho | sim | Cabeçalho do documento. |
| `vaga` | Vaga | sim | A vaga escolhida. |

### Vaga

Uma vaga de emprego ou estágio.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `id_vaga` | str | sim | Identificador da vaga. |
| `titulo` | str | sim | Título da vaga. |
| `empresa` | str | sim | Nome da empresa. |
| `cidade` | str | sim | Cidade da vaga. |
| `regime` | enum | sim | presencial, hibrido ou remoto. |
| `nivel` | enum | sim | estagio, trainee, junior, pleno ou senior. |
| `descricao` | str | sim | Texto completo da vaga. |
| `requisitos` | list[Requisito] | não | Requisitos estruturados; pode vir vazia na entrada, e o radar de vagas a preenche. |
| `responsabilidades` | list[str] | não | Responsabilidades do cargo. |
| `beneficios` | list[str] | não | Benefícios oferecidos. |

### Requisito

Requisito de uma vaga.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `descricao` | str | sim | Texto do requisito como aparece na vaga. |
| `habilidade` | str | sim | Nome normalizado da habilidade correspondente. |
| `nivel_minimo` | enum ou nulo | não | basico, intermediario ou avancado, quando a vaga indicar. |
| `obrigatorio` | bool | sim | Verdadeiro para obrigatório, falso para desejável. |

### Curriculo

Saída do tutor de currículos e entrada de vários módulos. Subtipos: DadosPessoais (nome, email, telefone, cidade, links), Formacao (curso, instituicao, inicio, conclusao, situacao), Experiencia (cargo, organizacao, tipo, inicio, fim, atividades, resultados, tecnologias), Projeto (nome, descricao, tecnologias, link, resultados), Idioma (idioma, nivel) e Certificacao (nome, emissor, ano).

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `cabecalho` | Cabecalho | sim | Cabeçalho do documento. |
| `dados_pessoais` | DadosPessoais | sim | Dados de contato (fictícios nos testes). |
| `objetivo` | str | não | Objetivo profissional. |
| `resumo` | str | não | Resumo profissional. |
| `formacao` | list[Formacao] | não | Cursos; datas no formato AAAA-MM; situacao: cursando, concluido ou trancado. |
| `experiencias` | list[Experiencia] | não | Tipo: emprego, estagio, monitoria, iniciacao_cientifica, voluntariado ou freelance. |
| `projetos` | list[Projeto] | não | Projetos acadêmicos ou pessoais. |
| `habilidades` | list[Habilidade] | não | Habilidades com nível e evidências. |
| `idiomas` | list[Idioma] | não | Nível: basico, intermediario, avancado ou fluente. |
| `certificacoes` | list[Certificacao] | não | Certificações obtidas. |

### DadosPessoais

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `nome` | str | sim | Nome do formando. |
| `email` | str | sim | E-mail (fictício nos testes). |
| `telefone` | str ou nulo | não | Telefone, opcional. |
| `cidade` | str | sim | Cidade. |
| `links` | list[str] | não | Endereços de portfólio ou perfis. |

### Formacao

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `curso` | str | sim | Nome do curso. |
| `instituicao` | str | sim | Instituição. |
| `inicio` | str | sim | Início, no formato AAAA-MM. |
| `conclusao` | str ou nulo | não | Conclusão prevista ou efetiva, no formato AAAA-MM. |
| `situacao` | enum | sim | cursando, concluido ou trancado. |

### Experiencia

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `cargo` | str | sim | Cargo ou função. |
| `organizacao` | str | sim | Organização. |
| `tipo` | enum | sim | emprego, estagio, monitoria, iniciacao_cientifica, voluntariado ou freelance. |
| `inicio` | str | sim | Início, AAAA-MM. |
| `fim` | str ou nulo | não | Fim, AAAA-MM; nulo se atual. |
| `atividades` | list[str] | não | Atividades realizadas. |
| `resultados` | list[str] | não | Resultados obtidos. |
| `tecnologias` | list[str] | não | Tecnologias usadas. |

### Projeto

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `nome` | str | sim | Nome do projeto. |
| `descricao` | str | sim | Descrição. |
| `tecnologias` | list[str] | não | Tecnologias usadas. |
| `link` | str ou nulo | não | Endereço do projeto, opcional. |
| `resultados` | list[str] | não | Resultados obtidos. |

### Habilidade

Uma competência do formando, com nível e evidências.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `nome` | str | sim | Nome normalizado da habilidade (por exemplo, "Python", "SQL", "Comunicação"). |
| `categoria` | enum | sim | tecnica, ferramenta, comportamental ou idioma. |
| `nivel` | enum | sim | basico, intermediario ou avancado. |
| `evidencias` | list[str] | não | Onde a habilidade foi demonstrada (projeto, experiência, curso). |

### Idioma

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `idioma` | str | sim | Nome do idioma. |
| `nivel` | enum | sim | basico, intermediario, avancado ou fluente. |

### Certificacao

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `nome` | str | sim | Nome da certificação. |
| `emissor` | str | sim | Instituição emissora. |
| `ano` | int | sim | Ano de obtenção. |

### PlanoPreparacaoEntrevista

Saída do modo de preparação do preparador de entrevistas. Subtipo PerguntaPreparo: pergunta, tipo (tecnica, comportamental, situacional ou sobre_empresa), competencia, o_que_se_avalia, resposta_formando e feedback.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `cabecalho` | Cabecalho | sim | Cabeçalho do documento. |
| `id_vaga` | str | sim | Vaga da entrevista. |
| `perguntas` | list[PerguntaPreparo] | sim | Perguntas prováveis com a preparação de cada uma. |
| `topicos_revisao` | list[str] | não | Tópicos técnicos a revisar. |
| `perguntas_ao_entrevistador` | list[str] | não | Perguntas sugeridas ao formando. |
| `checklist` | list[str] | não | Lista de verificação para o dia da entrevista. |

### PerguntaPreparo

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `pergunta` | str | sim | Pergunta provável. |
| `tipo` | enum | sim | tecnica, comportamental, situacional ou sobre_empresa. |
| `competencia` | str | sim | Competência avaliada. |
| `o_que_se_avalia` | str | sim | O que o entrevistador quer observar. |
| `resposta_formando` | str ou nulo | não | Resposta construída pelo formando. |
| `feedback` | str ou nulo | não | Comentário do tutor. |

### RelatorioEntrevista

Saída do modo de simulação. Subtipos PerguntaAvaliada (pergunta, tipo, competencia, resposta, nota de 0 a 10, feedback) e NotaCompetencia (competencia, nota de 0 a 10, comentario).

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `cabecalho` | Cabecalho | sim | Cabeçalho do documento. |
| `id_vaga` | str | sim | Vaga da entrevista. |
| `perguntas` | list[PerguntaAvaliada] | sim | Perguntas feitas, respostas e avaliação. |
| `notas_competencia` | list[NotaCompetencia] | não | Nota por competência. |
| `nota_geral` | float | sim | Nota geral de 0 a 10. |
| `pontos_fortes` | list[str] | não | Pontos fortes. |
| `pontos_melhorar` | list[str] | não | Pontos a melhorar. |
| `recomendacoes` | list[str] | não | Recomendações de estudo e prática. |

### PerguntaAvaliada

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `pergunta` | str | sim | Pergunta feita. |
| `tipo` | enum | sim | tecnica, comportamental, situacional ou sobre_empresa. |
| `competencia` | str | sim | Competência avaliada. |
| `resposta` | str | sim | Resposta do formando. |
| `nota` | int | sim | Nota de 0 a 10. |
| `feedback` | str | sim | Justificativa da nota. |

### NotaCompetencia

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `competencia` | str | sim | Competência. |
| `nota` | float | sim | Nota de 0 a 10. |
| `comentario` | str | não | Comentário. |
