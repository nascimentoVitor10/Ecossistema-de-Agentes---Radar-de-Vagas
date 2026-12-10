# Módulo 3 — Radar de vagas

Trabalho prático de Inteligência Artificial, IFES Campus Serra. Implementação independente do M3 do ecossistema “Do diploma ao primeiro emprego”. O módulo recebe `Curriculo` e `ConjuntoVagas`, opcionalmente `PerfilCarreira`, e entrega `RelatorioAderencia`, `Lacunas` e Markdown. Não coleta vagas na internet, não se candidata e não implementa os demais módulos.

## Estado desta entrega

- Código Agno **3.2.0**, workflow em cinco etapas, extrator estruturado, agente explicador, SQLite, AgentOS, API e CLI.
- 26 testes de código aprovados; 1 teste de integração real opt-in não executado. Os três pares de JSON em `saidas/` foram gerados com as 30 vagas e **anotações de referência**, sem LLM, e passaram no validador/verificador do kit. Não são evidência de qualidade do extrator Agno.
- Dependências Agno/Groq não instaladas no ambiente de construção (falha DNS no PyPI). Confirme a execução real localmente. O PDF acadêmico é uma prévia alternativa gerada com o mesmo conteúdo; a fonte Typst usa o modelo original do kit e precisa ser compilada no Typst para a versão oficial.

## 1. Instalação (Windows / PowerShell)

Extraia o ZIP, abra a pasta `radar-vagas-m3` no VS Code e execute na raiz. Recomenda-se Python 3.12 (o núcleo foi testado em 3.13.5).

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".\contratos[entrega]"
python -m pip install -e ".[testes]"
Copy-Item .env.exemplo .env
```

Em Linux/macOS, `python3 -m venv .venv`, `source .venv/bin/activate`, `pip install -e './contratos[entrega]'`, `pip install -e '.[testes]'`, `cp .env.exemplo .env`. O pacote `contratos/` é uma cópia intacta do kit. Não o edite.

No `.env`, preencha `GROQ_API_KEY` com uma chave de https://console.groq.com/keys e configure `MODELO_LLM=groq:openai/gpt-oss-120b` (modelo sugerido pelo exemplo do kit; confirme disponibilidade e limites da conta). Nunca versione a chave. O banco fica em `dados/radar.db`; por padrão a telemetria é desligada. Somente use dados fictícios.

## 2. Executar

Primeiro, faça o teste rápido com o conjunto em texto (cinco vagas do kit):

```powershell
radar-vagas executar --entrada exemplos/f01/curriculo.json insumos/m3_radar_vagas/vagas_texto/v01.txt insumos/m3_radar_vagas/vagas_texto/v02.txt insumos/m3_radar_vagas/vagas_texto/v03.txt insumos/m3_radar_vagas/vagas_texto/v04.txt insumos/m3_radar_vagas/vagas_texto/v05.txt --saida saidas_texto/f01
```

Execute com o conjunto completo (30 chamadas de extração quando nenhum requisito vem preenchido):

```powershell
radar-vagas executar --entrada exemplos/f01/curriculo.json insumos/m3_radar_vagas/conjunto_vagas.json --saida saidas_llm/f01
```

Repita para f02 e f03. O resultado terá `relatorio_aderencia.json`, `lacunas.json` e `relatorio.md`. Para uma demonstração rápida **sem LLM** use `--modo-anotado`; funciona exclusivamente para as descrições originais do kit e não substitui o modo Agno.

```powershell
radar-vagas executar --modo-anotado --entrada exemplos/f01/curriculo.json insumos/m3_radar_vagas/conjunto_vagas.json --saida saidas_demo/f01
```

Filtros: inclua `exemplos/f01/perfil_carreira.json` em `--entrada` para usar as preferências ou passe `--regime hibrido remoto --cidade Serra Vitória --nivel junior`. Cada opção explícita substitui somente a dimensão equivalente do perfil; opção presente sem valores limpa aquela dimensão. Todas as vagas permanecem no ranking; só elegíveis podem ser recomendadas. Não há recomendação possível quando todas são excluídas: o contrato exige ID não vazio, então é devolvido erro. Para TXT desconhecido sem regime ou nível, forneça `--regime-texto` e `--nivel-texto`. Para os cinco TXT originais são recuperados metadados do catálogo do kit por correspondência literal de ID, título e descrição.

## 3. API, AgentOS e conversa

```powershell
radar-vagas servir
```

Acesse `http://127.0.0.1:7777/docs`. A rota de integração é `POST /contrato/executar`. O corpo contém os três documentos (`perfil_carreira` opcional) e a resposta possui exatamente `relatorio_aderencia` e `lacunas`. Para montar um corpo de exemplo com arquivos integrais:

```powershell
python scripts/gerar_payload.py
# Copie o conteúdo do arquivo payload.json para o Try it out da rota /contrato/executar
```

Conecte o AgentOS em https://os.agno.com ou Agent UI local ao endereço do servidor; escolha **Radar de vagas — explicador**. Prompt de demonstração: “Execute o exemplo f01 com as 30 vagas do kit, sem perfil. Mostre ranking, lacunas e competências mais pedidas.” Depois: “Por que v04 ficou acima de vf01? Mostre as fontes e o relatório Markdown.” Para texto livre, forneça o currículo JSON e os textos integrais no chat, incluindo regime/nível se ausentes. A tool `analisar_textos` converte as vagas; a tool `analisar_json` recebe os documentos. Para integração rigorosa, prefira a API (não há reescrita pelo LLM). O histórico e os dados da sessão ficam no SQLite. O painel e as tools do AgentOS ainda precisam de teste real no ambiente com Agno.

No terminal, `radar-vagas conversar` usa os mesmos argumentos de `executar` (exceto `--modo-anotado`), calcula a saída, inicia sessão isolada e permite perguntas; `/fim` termina.

## 4. Testes e verificação

```powershell
pytest -q
carreira-validar saidas/f01/relatorio_aderencia.json
carreira-validar saidas/f01/lacunas.json
carreira-verificar radar_vagas --entrada exemplos/f01/curriculo.json insumos/m3_radar_vagas/conjunto_vagas.json --saida saidas/f01/relatorio_aderencia.json saidas/f01/lacunas.json
carreira-checar-entrega radar_vagas --kit .
```

O verificador também deve ser executado para f02 e f03. Os testes executáveis registram as expectativas e estão em `tests/`; `casos_teste/` guarda anotações, hipótese prévia de ranking e resultados. Para teste de integração real:

```powershell
$env:RADAR_TESTE_LLM='1'
pytest tests/test_agno_integracao.py -q
Remove-Item Env:RADAR_TESTE_LLM
python scripts/avaliar.py --live
```

O script `--live` extrai as 30 vagas uma vez, mede precisão e revocação contra as anotações e reaproveita a extração no workflow para os três currículos. Grava `saidas_llm/` e `casos_teste/resultado_llm.json`, sem sobrescrever a baseline. Revise as falhas, confira os JSON e, após validar, substitua as saídas da entrega. `python scripts/avaliar.py` reproduz somente o baseline.

## 5. Relatório e apresentação

`relatorio/relatorio.typ` usa o modelo IFES do kit. Complete nomes e matrículas no cabeçalho. Após execução real, atualize resultados e análise de falhas, e compile:

```powershell
cd relatorio
typst compile relatorio.typ relatorio.pdf
cd ..
carreira-checar-entrega radar_vagas --kit .
```

Alternativamente, importe a pasta inteira em typst.app ou abra com Tinymist no VS Code. A prévia PDF fornecida não foi compilada pelo Typst. Leia `docs/ENTENDIMENTO_TECNICO.md` para entender cada parte e `docs/APRESENTACAO.md` para um roteiro de 15 minutos. O `CHECKLIST.md` foi marcado apenas onde os critérios foram demonstrados; complete responsáveis, apresentação, GitHub e testes reais.

## 6. Limitações e decisões

A nota é aderência às habilidades/idiomas explicitamente declarados; não mede empregabilidade, não verifica formação, certificações, disponibilidade ou anos de experiência de modo automático (requisitos desse tipo são não evidenciados). Nível ausente na vaga equivale a básico apenas no cálculo, não na extração. O dicionário aproxima SQL/PostgreSQL conforme o caderno; isso não equivale a domínio de todos os SGBDs. Alternativas simples usam a melhor correspondência; conjunções aninhadas em alternativas (por exemplo Python com Django ou Node.js) são conservadoras e podem subestimar a nota. As lacunas consideram só as vagas elegíveis (que passam nos filtros) e são priorizadas pela vaga recomendada e pelas vagas ao alcance (nota >= 50); habilidades pedidas só em vagas distantes ficam com prioridade baixa. O extrator exige trechos literais, mas isso não prova que a interpretação da IA está correta; a avaliação experimental e a revisão humana são necessárias. O agente explicador não tem autorização para modificar notas ou acessar sites; sua linguagem natural ainda pode errar. Não exponha o servidor local nem o SQLite publicamente; não há autenticação multiusuário implementada e o provedor recebe dados necessários às chamadas. O modo anotado usa apenas dados fictícios e foi criado para testes, não para substituir o agente.
