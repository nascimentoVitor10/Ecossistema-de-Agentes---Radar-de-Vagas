# Ficha de contrato — Módulo 6: Mentor de integração

Identificador do módulo: `mentor_integracao`. Use esse valor em `cabecalho.modulo` de todas as saídas.

Todos os documentos são arquivos JSON em UTF-8. O JSON Schema de cada documento está em `esquemas/<Documento>.schema.json`, e os modelos Pydantic, no pacote `carreira_contratos`.

## Entradas

| Documento | Obrigatória | Arquivo de exemplo |
|---|---|---|
| `Curriculo` | sim | `exemplos/f01/curriculo.json` |
| `VagaAlvo` | sim | `exemplos/f01/vaga_alvo.json` |

Outras entradas: conversa com o formando; documentos da empresa (pasta de arquivos Markdown).

Para o mentor, a VagaAlvo de cada formando é a vaga na Vértice, em `insumos/m6_mentor_integracao/vagas_alvo/fXX_vaga_vertice.json`. No formando f01, ela é igual a `exemplos/f01/vaga_alvo.json`; em f02 e f03, as vagas de `exemplos/` são de outras empresas e não servem para o mentor.

## Saídas

| Documento | Exemplo de formato |
|---|---|
| `PlanoIntegracao` | `exemplos/f01/plano_integracao.json` |

Os exemplos de saída mostram o formato esperado; o conteúdo deve ser produzido pelo módulo.

## Rotas do contrato

- `POST /contrato/iniciar`: recebe as entradas e devolve `{"id_sessao": ..., "mensagem": ...}`.
- A conversa continua pelas rotas padrão do AgentOS ou pela interface gráfica, na mesma sessão.
- `GET /contrato/resultado/{id_sessao}`: devolve as saídas construídas a partir da sessão.

O corpo das rotas é um objeto JSON cujas chaves são os nomes dos documentos de entrada em minúsculas com sublinhado (por exemplo, `curriculo`, `vaga_alvo`, `conjunto_vagas`), mais `id_formando` quando nenhum documento de entrada é enviado; a resposta segue a mesma convenção quando há mais de uma saída.

## Verificação

Com os exemplos do kit, a partir da pasta do kit (confere o formato):

```bash
carreira-verificar mentor_integracao --entrada exemplos/f01/vaga_alvo.json exemplos/f01/curriculo.json --saida exemplos/f01/plano_integracao.json --documentos insumos/m6_mentor_integracao/empresa_vertice
```

Com as saídas do grupo, a partir da pasta do repositório (repita para f02 e f03):

```bash
carreira-verificar mentor_integracao --entrada caminho/do/kit/exemplos/f01/curriculo.json caminho/do/kit/insumos/m6_mentor_integracao/vagas_alvo/f01_vaga_vertice.json --saida saidas/f01/plano_integracao.json --documentos caminho/do/kit/insumos/m6_mentor_integracao/empresa_vertice
```

Cada saída também deve passar no `carreira-validar`. Antes de entregar, rode `carreira-checar-entrega mentor_integracao --kit caminho/do/kit`.

O verificador confere, além do formato, a coerência entre entradas e saídas (identificadores, referências e fidelidade ao currículo). Não avalia a qualidade do conteúdo.

## Campos dos documentos deste módulo

Todo documento começa com o campo `cabecalho`:

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `versao_contrato` | str | não | Versão do contrato usada, por exemplo "1.0". |
| `modulo` | str | sim | Identificador do módulo que gerou o documento (por exemplo, "radar_vagas"); arquivos do kit usam "kit". |
| `gerado_em` | datetime | sim | Data e hora de geração, no formato ISO 8601. |
| `id_formando` | str | sim | Identificador do formando a que o documento se refere. |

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

### PlanoIntegracao

Saída do mentor de integração.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `cabecalho` | Cabecalho | sim | Cabeçalho do documento. |
| `empresa` | str | sim | Empresa. |
| `setor` | str | sim | Setor. |
| `cargo` | str | sim | Cargo assumido. |
| `lacunas_funcao` | list[Lacuna] | não | Lacunas entre o perfil e a função. |
| `etapas` | list[EtapaIntegracao] | sim | Etapas semanais. |
| `sessoes` | list[SessaoEstudo] | não | Sessões de tutoria realizadas. |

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

### EtapaIntegracao

Uma etapa do plano de integração.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `semana` | int | sim | Semana da etapa. |
| `objetivos` | list[str] | não | Objetivos da etapa. |
| `topicos` | list[str] | não | Conteúdos a aprender. |
| `documentos_referencia` | list[str] | não | Documentos da empresa usados como fonte. |
| `atividades` | list[str] | não | Atividades previstas. |
| `situacao` | enum | não | pendente, em_andamento ou concluido. |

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
