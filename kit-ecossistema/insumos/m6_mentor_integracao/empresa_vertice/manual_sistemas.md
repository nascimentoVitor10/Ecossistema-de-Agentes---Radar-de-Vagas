# Manual do setor de Sistemas

Documento fictício, criado para fins didáticos.

## Missão do setor

Desenvolver e manter os sistemas internos da Vértice, principalmente o SGE e o portal de clientes, com qualidade e segurança.

## Equipe e forma de trabalho

O setor tem um coordenador, quatro desenvolvedores e um analista de testes. O time trabalha com Scrum, em ciclos de duas semanas, com reunião diária de 15 minutos às 9h30.

## Tecnologias

- O SGE e o portal de clientes são escritos em Python, com Django e Django REST Framework, e usam PostgreSQL.
- O código fica no repositório Git da empresa; toda mudança passa por pull request com revisão de pelo menos um colega.
- Os testes automatizados usam pytest; o pipeline de integração contínua roda os testes a cada pull request, e nenhuma mudança é integrada com testes falhando.
- As aplicações são executadas em contêineres Docker.

## Ambientes

Há três ambientes: desenvolvimento (máquina de cada desenvolvedor), homologação (testes com as áreas de negócio) e produção. A implantação em produção acontece às quartas-feiras, depois da validação em homologação.

## Defeitos

Defeitos são registrados no portal de chamados, na fila "Sistemas", com prioridade alta, média ou baixa. Defeitos de prioridade alta, que impedem entregas, devem ter atendimento iniciado em até duas horas.
