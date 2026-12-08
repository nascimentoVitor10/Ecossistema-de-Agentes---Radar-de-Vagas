# Ficha de contrato — Módulo 1: Orientador de carreira

Identificador do módulo: `orientador_carreira`. Use esse valor em `cabecalho.modulo` de todas as saídas.

Todos os documentos são arquivos JSON em UTF-8. O JSON Schema de cada documento está em `esquemas/<Documento>.schema.json`, e os modelos Pydantic, no pacote `carreira_contratos`.

## Entradas

| Documento | Obrigatória | Arquivo de exemplo |
|---|---|---|

Outras entradas: conversa com o formando; catálogo de áreas (insumos/m1_orientador/catalogo_areas).

## Saídas

| Documento | Exemplo de formato |
|---|---|
| `PerfilCarreira` | `exemplos/f01/perfil_carreira.json` |

Os exemplos de saída mostram o formato esperado; o conteúdo deve ser produzido pelo módulo.

## Rotas do contrato

- `POST /contrato/iniciar`: recebe `id_formando` e devolve `{"id_sessao": ..., "mensagem": ...}`.
- A conversa continua pelas rotas padrão do AgentOS ou pela interface gráfica, na mesma sessão.
- `GET /contrato/resultado/{id_sessao}`: devolve as saídas construídas a partir da sessão.

O corpo das rotas é um objeto JSON cujas chaves são os nomes dos documentos de entrada em minúsculas com sublinhado (por exemplo, `curriculo`, `vaga_alvo`, `conjunto_vagas`), mais `id_formando` quando nenhum documento de entrada é enviado; a resposta segue a mesma convenção quando há mais de uma saída.

## Verificação

Com os exemplos do kit, a partir da pasta do kit (confere o formato):

```bash
carreira-verificar orientador_carreira --saida exemplos/f01/perfil_carreira.json
```

Com as saídas do grupo, a partir da pasta do repositório (repita para f02 e f03):

```bash
carreira-verificar orientador_carreira --saida saidas/f01/perfil_carreira.json
```

Cada saída também deve passar no `carreira-validar`. Antes de entregar, rode `carreira-checar-entrega orientador_carreira --kit caminho/do/kit`.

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
