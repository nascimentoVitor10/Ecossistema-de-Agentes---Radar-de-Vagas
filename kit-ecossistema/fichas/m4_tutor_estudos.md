# Ficha de contrato — Módulo 4: Tutor de estudos

Identificador do módulo: `tutor_estudos`. Use esse valor em `cabecalho.modulo` de todas as saídas.

Todos os documentos são arquivos JSON em UTF-8. O JSON Schema de cada documento está em `esquemas/<Documento>.schema.json`, e os modelos Pydantic, no pacote `carreira_contratos`.

## Entradas

| Documento | Obrigatória | Arquivo de exemplo |
|---|---|---|
| `Lacunas` | sim | `exemplos/f01/lacunas.json` |
| `Curriculo` | sim | `exemplos/f01/curriculo.json` |

Outras entradas: conversa com o formando.

## Saídas

| Documento | Exemplo de formato |
|---|---|
| `PlanoEstudos` | `exemplos/f01/plano_estudos.json` |
| `RegistroProgresso` | `exemplos/f01/registro_progresso.json` |

Os exemplos de saída mostram o formato esperado; o conteúdo deve ser produzido pelo módulo.

## Rotas do contrato

- `POST /contrato/iniciar`: recebe as entradas e devolve `{"id_sessao": ..., "mensagem": ...}`.
- A conversa continua pelas rotas padrão do AgentOS ou pela interface gráfica, na mesma sessão.
- `GET /contrato/resultado/{id_sessao}`: devolve as saídas construídas a partir da sessão.

O corpo das rotas é um objeto JSON cujas chaves são os nomes dos documentos de entrada em minúsculas com sublinhado (por exemplo, `curriculo`, `vaga_alvo`, `conjunto_vagas`), mais `id_formando` quando nenhum documento de entrada é enviado; a resposta segue a mesma convenção quando há mais de uma saída.

## Verificação

Com os exemplos do kit, a partir da pasta do kit (confere o formato):

```bash
carreira-verificar tutor_estudos --entrada exemplos/f01/lacunas.json exemplos/f01/curriculo.json --saida exemplos/f01/plano_estudos.json exemplos/f01/registro_progresso.json
```

Com as saídas do grupo, a partir da pasta do repositório (repita para f02 e f03):

```bash
carreira-verificar tutor_estudos --entrada caminho/do/kit/exemplos/f01/lacunas.json caminho/do/kit/exemplos/f01/curriculo.json --saida saidas/f01/plano_estudos.json saidas/f01/registro_progresso.json
```

Cada saída também deve passar no `carreira-validar`. Antes de entregar, rode `carreira-checar-entrega tutor_estudos --kit caminho/do/kit`.

O verificador confere, além do formato, a coerência entre entradas e saídas (identificadores, referências e fidelidade ao currículo). Não avalia a qualidade do conteúdo.

## Campos dos documentos deste módulo

Todo documento começa com o campo `cabecalho`:

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `versao_contrato` | str | não | Versão do contrato usada, por exemplo "1.0". |
| `modulo` | str | sim | Identificador do módulo que gerou o documento (por exemplo, "radar_vagas"); arquivos do kit usam "kit". |
| `gerado_em` | datetime | sim | Data e hora de geração, no formato ISO 8601. |
| `id_formando` | str | sim | Identificador do formando a que o documento se refere. |

### Lacunas

Saída do radar de vagas e entrada do tutor de estudos.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `cabecalho` | Cabecalho | sim | Cabeçalho do documento. |
| `id_vaga_alvo` | str ou nulo | não | Vaga que motivou a lista, quando houver uma vaga escolhida. |
| `itens` | list[Lacuna] | não | Lacunas ordenadas por prioridade. |

### Lacuna

Habilidade que falta ao formando.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `habilidade` | str | sim | Nome normalizado da habilidade. |
| `nivel_atual` | enum | sim | nenhum, basico, intermediario ou avancado. |
| `nivel_necessario` | enum | sim | basico, intermediario ou avancado. |
| `prioridade` | enum | sim | alta, media ou baixa. |
| `obrigatoria` | bool | sim | Verdadeiro se é obrigatória em pelo menos uma vaga relacionada. |
| `frequencia` | int | sim | Número de vagas que pedem a habilidade. |
| `vagas_relacionadas` | list[str] | não | Identificadores das vagas que pedem a habilidade. |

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

### PlanoEstudos

Saída do tutor de estudos.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `cabecalho` | Cabecalho | sim | Cabeçalho do documento. |
| `horas_semanais` | float | sim | Disponibilidade semanal informada pelo formando. |
| `data_inicio` | date | sim | Início do plano. |
| `data_prevista_conclusao` | date | sim | Conclusão prevista. |
| `topicos` | list[TopicoEstudo] | sim | Tópicos em ordem de estudo. |

### TopicoEstudo

Um tópico do plano de estudos.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `ordem` | int | sim | Posição no plano. |
| `habilidade` | str | sim | Habilidade trabalhada. |
| `titulo` | str | sim | Título do tópico. |
| `objetivos` | list[str] | não | Objetivos de aprendizagem. |
| `prerequisitos` | list[str] | não | Tópicos que devem vir antes. |
| `horas_estimadas` | float | sim | Tempo estimado de estudo. |
| `atividades` | list[str] | não | Atividades previstas. |
| `projeto_pratico` | str ou nulo | não | Projeto prático associado. |
| `situacao` | enum | não | pendente, em_andamento ou concluido. |

### RegistroProgresso

Saída do tutor de estudos com o histórico das sessões.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `cabecalho` | Cabecalho | sim | Cabeçalho do documento. |
| `sessoes` | list[SessaoEstudo] | não | Sessões realizadas. |
| `habilidades_adquiridas` | list[Habilidade] | não | Habilidades que o formando passou a dominar, com a evidência correspondente. |
| `ajustes_plano` | list[str] | não | Alterações feitas no plano e seus motivos. |

### SessaoEstudo

Registro de uma sessão de tutoria. Subtipo Exercicio: enunciado, tipo (objetiva, discursiva ou codigo), resposta_formando, correto e feedback.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `data` | datetime | sim | Data e hora da sessão. |
| `topico` | str | sim | Tópico trabalhado. |
| `resumo_explicacao` | str | não | Resumo do que foi explicado. |
| `exercicios` | list[Exercicio] | não | Exercícios aplicados e corrigidos. |
| `desempenho` | float | sim | Desempenho na sessão, de 0 a 1. |

### Exercicio

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `enunciado` | str | sim | Enunciado do exercício. |
| `tipo` | enum | sim | objetiva, discursiva ou codigo. |
| `resposta_formando` | str ou nulo | não | Resposta dada pelo formando. |
| `correto` | bool ou nulo | não | Resultado da correção. |
| `feedback` | str ou nulo | não | Comentário da correção. |
