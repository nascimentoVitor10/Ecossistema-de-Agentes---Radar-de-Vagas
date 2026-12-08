# Checklist — Módulo 6: Mentor de integração

Marque cada item com `[x]` quando ele estiver pronto e escreva o nome do responsável. O GitHub mostra as caixas de marcar e o progresso do checklist.

## Fase 1 — Preparar o terreno — meta sugerida: 20/11/2026

- [ ] **Ler o enunciado geral**  
  Pronto quando: o grupo sabe as datas de 27/11 e de 11/12 e o que vai em cada entrega.  
  Responsável: 
- [ ] **Ler o caderno do módulo 6 e a ficha de contrato**  
  Pronto quando: o grupo sabe quais documentos o módulo recebe e produz.  
  Responsável: 
- [ ] **Dividir as tarefas entre os membros**  
  Pronto quando: cada item deste checklist tem um responsável.  
  Responsável: 
- [ ] **Instalar o pacote de contratos do kit**  
  Pronto quando: o comando lista os 11 documentos.  
  Comando: `pip install -e caminho/do/kit/contratos && carreira-validar --listar`  
  Responsável: 
- [ ] **Rodar o verificador com os exemplos do kit, a partir da pasta do kit**  
  Pronto quando: o resultado é "Aprovado".  
  Comando: `carreira-verificar mentor_integracao --entrada exemplos/f01/vaga_alvo.json exemplos/f01/curriculo.json --saida exemplos/f01/plano_integracao.json --documentos insumos/m6_mentor_integracao/empresa_vertice`  
  Responsável: 
- [ ] **Criar uma conta num provedor de camada gratuita e gerar a chave (cada membro)**  
  Pronto quando: a chave está no .env de cada membro, e nunca no repositório.  
  Responsável: 
- [ ] **Executar o módulo de exemplo do kit**  
  Pronto quando: exemplo-pitch executar gera a saída e exemplo-pitch servir abre a documentação em http://localhost:7777/docs.  
  Responsável: 
- [ ] **Criar o repositório privado no GitHub e dar acesso ao professor**  
  Pronto quando: o professor aparece como colaborador do repositório.  
  Responsável: 
- [ ] **Montar a estrutura do repositório a partir do módulo de exemplo**  
  Pronto quando: o repositório tem README.md, arquivo de dependências com o Agno fixado, .env.exemplo, .gitignore com .env e este CHECKLIST.md.  
  Responsável: 
- [ ] **Fazer o agente principal responder**  
  Pronto quando: o agente tutor responde a uma pergunta citando um documento da Vértice.  
  Responsável: 

## Fase 2 — Contrato e apresentação parcial — apresentação parcial: 27/11/2026

- [ ] **Implementar o núcleo mínimo do módulo**  
  Pronto quando: o mentor indexa os documentos da empresa, faz o diagnóstico e gera o plano de integração.  
  Responsável: 
- [ ] **Implementar as rotas do contrato**  
  Pronto quando: as rotas `POST /contrato/iniciar` e `GET /contrato/resultado/{id_sessao}` funcionam na documentação em /docs.  
  Responsável: 
- [ ] **Implementar a linha de comando**  
  Pronto quando: os comandos `conversar` e `servir` funcionam.  
  Responsável: 
- [ ] **Gerar as saídas do formando f01 e gravá-las em saidas/f01/**  
  Pronto quando: o verificador mostra "Aprovado" para os arquivos de saidas/f01/.  
  Comando: `carreira-verificar mentor_integracao --entrada caminho/do/kit/exemplos/f01/curriculo.json caminho/do/kit/insumos/m6_mentor_integracao/vagas_alvo/f01_vaga_vertice.json --saida saidas/f01/plano_integracao.json --documentos caminho/do/kit/insumos/m6_mentor_integracao/empresa_vertice`  
  Responsável: 
- [ ] **Preparar a demonstração parcial**  
  Pronto quando: o módulo roda do início ao fim na frente de outra pessoa, sem ajustes de última hora.  
  Responsável: 
- [ ] **Apresentar no dia 27/11 e anotar as sugestões do professor**  
  Pronto quando: as sugestões estão anotadas no fim deste checklist ou como issues no GitHub.  
  Responsável: 

## Fase 3 — Funcionalidades e testes — meta sugerida: 04/12/2026

- [ ] **F1. Indexação dos documentos da empresa**  
  Pronto quando: funciona pela linha de comando e pela interface gráfica, e aparece na tabela de funcionalidades do relatório.  
  Responsável: 
- [ ] **F2. Diagnóstico entre currículo e cargo**  
  Pronto quando: funciona pela linha de comando e pela interface gráfica, e aparece na tabela de funcionalidades do relatório.  
  Responsável: 
- [ ] **F3. Plano de integração semanal**  
  Pronto quando: funciona pela linha de comando e pela interface gráfica, e aparece na tabela de funcionalidades do relatório.  
  Responsável: 
- [ ] **F4. Tutoria com citação da fonte**  
  Pronto quando: funciona pela linha de comando e pela interface gráfica, e aparece na tabela de funcionalidades do relatório.  
  Responsável: 
- [ ] **F5. Exercícios e estudos de caso**  
  Pronto quando: funciona pela linha de comando e pela interface gráfica, e aparece na tabela de funcionalidades do relatório.  
  Responsável: 
- [ ] **F6. Ajuste do plano ao desempenho**  
  Pronto quando: funciona pela linha de comando e pela interface gráfica, e aparece na tabela de funcionalidades do relatório.  
  Responsável: 
- [ ] **F7. Resposta "não encontrei" fora dos documentos**  
  Pronto quando: funciona pela linha de comando e pela interface gráfica, e aparece na tabela de funcionalidades do relatório.  
  Responsável: 
- [ ] **F8. Memória entre sessões**  
  Pronto quando: funciona pela linha de comando e pela interface gráfica, e aparece na tabela de funcionalidades do relatório.  
  Responsável: 
- [ ] **Conectar a interface gráfica do AgentOS**  
  Pronto quando: o painel os.agno.com ou a Agent UI mostra o agente e as sessões.  
  Responsável: 
- [ ] **Tratar o erro de limite de requisições (HTTP 429)**  
  Pronto quando: o módulo espera e tenta de novo, sem quebrar.  
  Responsável: 
- [ ] **Escrever testes automatizados das partes feitas em código (cálculos, conversões, validações e rotas)**  
  Pronto quando: pytest passa, com testes que não dependem do modelo de linguagem.  
  Responsável: 
- [ ] **Gerar as saídas dos formandos f02 e f03 e gravá-las em saidas/f02/ e saidas/f03/**  
  Pronto quando: o verificador mostra "Aprovado" para os três formandos.  
  Responsável: 

## Fase 4 — Avaliação, relatório e apresentação — entrega final: 11/12/2026

- [ ] **Montar pelo menos 20 casos de teste com o resultado esperado de cada um**  
  Pronto quando: os casos e os resultados esperados estão no repositório, registrados antes da execução.  
  Responsável: 
- [ ] **Executar os casos de teste e calcular as métricas do caderno**  
  Pronto quando: a tabela de resultados está preenchida no relatório.  
  Responsável: 
- [ ] **Analisar as falhas encontradas**  
  Pronto quando: a seção de análise de falhas tem exemplos concretos.  
  Responsável: 
- [ ] **Opcional, com bônus: comparar dois modelos de linguagem nos mesmos casos**  
  Pronto quando: a comparação está no relatório.  
  Responsável: 
- [ ] **Escrever o relatório a partir do modelo do kit**  
  Pronto quando: todas as seções estão preenchidas e as caixas de orientação foram apagadas.  
  Responsável: 
- [ ] **Escrever a seção sobre o uso de ferramentas de IA**  
  Pronto quando: a seção diz quais ferramentas foram usadas e como o resultado foi conferido.  
  Responsável: 
- [ ] **Compilar o relatório e gravar relatorio/relatorio.pdf no repositório**  
  Pronto quando: o PDF tem até 12 páginas, sem contar capa, sumário e referências.  
  Responsável: 
- [ ] **Preparar a apresentação de 15 minutos com demonstração**  
  Pronto quando: o grupo ensaiou e coube em 15 minutos.  
  Responsável: 
- [ ] **Garantir que todos os membros sabem explicar o código**  
  Pronto quando: cada membro explicou para o grupo uma parte que não foi ele quem escreveu.  
  Responsável: 
- [ ] **Rodar o conferidor de entrega**  
  Pronto quando: todos os itens aparecem com ✅.  
  Comando: `carreira-checar-entrega mentor_integracao --kit caminho/do/kit`  
  Responsável: 
- [ ] **Enviar o último commit para o GitHub até 11/12**  
  Pronto quando: o último commit aparece no GitHub com a data correta.  
  Responsável: 

## Sugestões recebidas na apresentação parcial

- 
