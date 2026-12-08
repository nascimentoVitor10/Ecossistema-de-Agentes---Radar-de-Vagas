# Manual do setor de Inteligência Operacional

Documento fictício, criado para fins didáticos.

## Missão do setor

Fornecer às áreas de Operações e Comercial indicadores confiáveis e análises que apoiem decisões sobre rotas, frota, armazéns e atendimento aos clientes.

## Equipe

O setor tem uma coordenadora, dois analistas de dados plenos, um analista de dados júnior e um estagiário. Cada analista é responsável por um conjunto de painéis e atende a uma área de negócio.

## Fontes de dados

- **Banco do SGE (PostgreSQL):** pedidos, rotas, entregas e ocorrências. O acesso do setor é somente leitura, por uma réplica atualizada a cada hora.
- **Armazém de dados:** tabelas tratadas pelo setor, atualizadas diariamente às 6h por rotinas agendadas no Apache Airflow.
- **Planilhas da frota:** custos de combustível e manutenção, enviadas mensalmente pela área de Operações.

## Painéis principais

- **Nível de serviço:** OTIF, entregas no prazo e lead time por cliente, região e CD. É acompanhado diariamente pela diretoria de Operações.
- **Ocorrências:** quantidade e tipos de ocorrência por rota e por motorista.
- **Frota:** taxa de ocupação e custo por quilômetro.

Os painéis são construídos no Power BI e publicados no espaço de trabalho do setor.

## Rotina

Toda segunda-feira, às 9h, o setor faz uma reunião de 30 minutos para priorizar as demandas da semana. As demandas das áreas de negócio chegam pelo portal de chamados, na fila "Inteligência Operacional", e devem ter resposta inicial em até dois dias úteis.

## Boas práticas

- Toda consulta usada num painel fica versionada no repositório Git do setor.
- Nenhum painel é publicado sem a validação de um analista pleno.
- Dados pessoais de destinatários (nome, endereço, telefone) não podem aparecer em painéis; as análises usam apenas dados agregados.
