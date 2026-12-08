# Ficha de contrato — Módulo 3: Radar de vagas

Identificador do módulo: `radar_vagas`. Use esse valor em `cabecalho.modulo` de todas as saídas.

Todos os documentos são arquivos JSON em UTF-8. O JSON Schema de cada documento está em `esquemas/<Documento>.schema.json`, e os modelos Pydantic, no pacote `carreira_contratos`.

## Entradas

| Documento | Obrigatória | Arquivo de exemplo |
|---|---|---|
| `Curriculo` | sim | `exemplos/f01/curriculo.json` |
| `ConjuntoVagas` | sim | `exemplos/f01/conjunto_vagas.json` |
| `PerfilCarreira` | não | `exemplos/f01/perfil_carreira.json` |

O conjunto `exemplos/f01/conjunto_vagas.json` tem três vagas e acompanha os exemplos de saída. Nas saídas da entrega, use o conjunto completo de 30 vagas, `insumos/m3_radar_vagas/conjunto_vagas.json`.

## Saídas

| Documento | Exemplo de formato |
|---|---|
| `RelatorioAderencia` | `exemplos/f01/relatorio_aderencia.json` |
| `Lacunas` | `exemplos/f01/lacunas.json` |

Os exemplos de saída mostram o formato esperado; o conteúdo deve ser produzido pelo módulo.

## Rotas do contrato

- `POST /contrato/executar`: recebe as entradas e devolve as saídas.

O corpo das rotas é um objeto JSON cujas chaves são os nomes dos documentos de entrada em minúsculas com sublinhado (por exemplo, `curriculo`, `vaga_alvo`, `conjunto_vagas`), mais `id_formando` quando nenhum documento de entrada é enviado; a resposta segue a mesma convenção quando há mais de uma saída.

## Verificação

Com os exemplos do kit, a partir da pasta do kit (confere o formato):

```bash
carreira-verificar radar_vagas --entrada exemplos/f01/curriculo.json exemplos/f01/conjunto_vagas.json --saida exemplos/f01/relatorio_aderencia.json exemplos/f01/lacunas.json
```

Com as saídas do grupo, a partir da pasta do repositório (repita para f02 e f03):

```bash
carreira-verificar radar_vagas --entrada caminho/do/kit/exemplos/f01/curriculo.json caminho/do/kit/insumos/m3_radar_vagas/conjunto_vagas.json --saida saidas/f01/relatorio_aderencia.json saidas/f01/lacunas.json
```

Cada saída também deve passar no `carreira-validar`. Antes de entregar, rode `carreira-checar-entrega radar_vagas --kit caminho/do/kit`.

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

### ConjuntoVagas

Arquivo de entrada do radar de vagas.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `cabecalho` | Cabecalho | sim | Cabeçalho do documento. |
| `vagas` | list[Vaga] | sim | Vagas a analisar. |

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

### RelatorioAderencia

Saída do radar de vagas.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `cabecalho` | Cabecalho | sim | Cabeçalho do documento. |
| `vagas_estruturadas` | list[Vaga] | sim | Vagas com os requisitos extraídos. |
| `avaliacoes` | list[AvaliacaoVaga] | sim | Avaliações ordenadas da maior para a menor nota. |
| `id_vaga_recomendada` | str | sim | Vaga mais adequada. |
| `justificativa_recomendacao` | str | sim | Motivos da recomendação. |
| `competencias_mais_pedidas` | list[str] | não | Competências mais frequentes no conjunto de vagas. |

### AvaliacaoVaga

Resultado da comparação entre o currículo e uma vaga.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `id_vaga` | str | sim | Vaga avaliada. |
| `nota` | int | sim | Aderência de 0 a 100. |
| `requisitos_atendidos` | list[str] | não | Requisitos que o formando atende. |
| `requisitos_parciais` | list[str] | não | Requisitos atendidos em nível inferior ao pedido. |
| `requisitos_faltantes` | list[str] | não | Requisitos que o formando não atende. |
| `justificativa` | str | sim | Explicação da nota. |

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
