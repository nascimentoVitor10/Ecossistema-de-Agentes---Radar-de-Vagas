# Manual do setor de Infraestrutura

Documento fictício, criado para fins didáticos.

## Missão do setor

Manter disponíveis e seguros os servidores, a rede, os computadores e os serviços usados pela Vértice, e apoiar os colaboradores no uso dos recursos de TI.

## Equipe

O setor tem um coordenador, dois analistas de infraestrutura e dois estagiários. Os chamados de suporte chegam pela fila "Infraestrutura" do portal de chamados.

## Ambiente

- Os servidores usam Linux e ficam no centro de dados da sede, com réplica dos dados críticos num provedor de nuvem.
- As aplicações do setor de Sistemas são executadas em contêineres Docker.
- As configurações dos servidores são versionadas no repositório Git do setor.
- As cópias de segurança dos bancos de dados são diárias, às 2h, e são testadas por restauração uma vez por mês.

## Plantão

Os analistas fazem plantão em sistema de rodízio, fora do horário comercial. Estagiários não participam do plantão.

## Segurança

- Senhas de serviços ficam no cofre de senhas do setor e nunca em arquivos ou mensagens.
- Todo acesso administrativo aos servidores é feito por SSH com chave, sem senha.
- Incidentes de segurança devem ser comunicados imediatamente ao coordenador do setor.
