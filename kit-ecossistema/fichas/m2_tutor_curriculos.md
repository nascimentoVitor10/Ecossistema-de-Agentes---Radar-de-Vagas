# Ficha de contrato — Módulo 2: Tutor de currículos

Identificador do módulo: `tutor_curriculos`. Use esse valor em `cabecalho.modulo` de todas as saídas.

Todos os documentos são arquivos JSON em UTF-8. O JSON Schema de cada documento está em `esquemas/<Documento>.schema.json`, e os modelos Pydantic, no pacote `carreira_contratos`.

## Entradas

| Documento | Obrigatória | Arquivo de exemplo |
|---|---|---|
| `PerfilCarreira` | não | `exemplos/f01/perfil_carreira.json` |
| `VagaAlvo` | não | `exemplos/f01/vaga_alvo.json` |

Outras entradas: conversa com o formando; currículo antigo em texto (opcional).

## Saídas

| Documento | Exemplo de formato |
|---|---|
| `Curriculo` | `exemplos/f01/curriculo.json` |

Os exemplos de saída mostram o formato esperado; o conteúdo deve ser produzido pelo módulo.

## Rotas do contrato

- `POST /contrato/iniciar`: recebe as entradas e devolve `{"id_sessao": ..., "mensagem": ...}`.
- A conversa continua pelas rotas padrão do AgentOS ou pela interface gráfica, na mesma sessão.
- `GET /contrato/resultado/{id_sessao}`: devolve as saídas construídas a partir da sessão.
- `POST /contrato/executar`: também disponível, para importar um currículo antigo em texto e devolver o `Curriculo` sem conversa.

O corpo das rotas é um objeto JSON cujas chaves são os nomes dos documentos de entrada em minúsculas com sublinhado (por exemplo, `curriculo`, `vaga_alvo`, `conjunto_vagas`), mais `id_formando` quando nenhum documento de entrada é enviado; a resposta segue a mesma convenção quando há mais de uma saída.

## Verificação

Com os exemplos do kit, a partir da pasta do kit (confere o formato):

```bash
carreira-verificar tutor_curriculos --entrada exemplos/f01/perfil_carreira.json --saida exemplos/f01/curriculo.json
```

Com as saídas do grupo, a partir da pasta do repositório (repita para f02 e f03):

```bash
carreira-verificar tutor_curriculos --entrada caminho/do/kit/exemplos/f01/perfil_carreira.json --saida saidas/f01/curriculo.json
```

Cada saída também deve passar no `carreira-validar`. Antes de entregar, rode `carreira-checar-entrega tutor_curriculos --kit caminho/do/kit`.

O verificador confere, além do formato, a coerência entre entradas e saídas (identificadores, referências e fidelidade ao currículo). Não avalia a qualidade do conteúdo.

## Campos dos documentos deste módulo

Todo documento começa com o campo `cabecalho`:

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `versao_contrato` | str | não | Versão do contrato usada, por exemplo "1.0". |
| `modulo` | str | sim | Identificador do módulo que gerou o documento (por exemplo, "radar_vagas"); arquivos do kit usam "kit". |
| `gerado_em` | datetime | sim | Data e hora de geração, no formato ISO 8601. |
| `id_formando` | str | sim | Identificador do formando a que o documento se refere. |

### PerfilCarreira

Saída do orientador de carreira.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `cabecalho` | Cabecalho | sim | Cabeçalho do documento. |
| `nome` | str | sim | Nome do formando. |
| `interesses` | list[str] | não | Interesses declarados. |
| `disciplinas_preferidas` | list[str] | não | Disciplinas de que o formando mais gostou. |
| `experiencias_previas` | list[str] | não | Resumo das experiências e projetos relatados. |
| `preferencias_regime` | list[enum] | não | presencial, hibrido ou remoto. |
| `preferencias_cidades` | list[str] | não | Cidades de interesse. |
| `areas_recomendadas` | list[AreaRecomendada] | não | Áreas sugeridas, ordenadas por compatibilidade. |
| `area_escolhida` | str | sim | Área escolhida pelo formando. |
| `cargo_pretendido` | str | sim | Cargo pretendido (por exemplo, "Analista de dados júnior"). |
| `nivel_pretendido` | enum | sim | estagio, trainee ou junior. |

### AreaRecomendada

Área de atuação sugerida pelo orientador de carreira.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `area` | str | sim | Nome da área (por exemplo, "Ciência de dados"). |
| `compatibilidade` | float | sim | Grau de compatibilidade com o perfil, de 0 a 1. |
| `justificativa` | str | sim | Motivos da recomendação, ligados ao que o formando informou. |
| `competencias_chave` | list[str] | não | Competências mais exigidas na área. |
| `dia_a_dia` | str | não | Descrição resumida da rotina de trabalho na área. |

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
