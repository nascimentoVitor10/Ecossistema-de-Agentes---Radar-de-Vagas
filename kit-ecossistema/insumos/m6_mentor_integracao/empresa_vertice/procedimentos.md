# Procedimentos da diretoria de Tecnologia

Documento fictício, criado para fins didáticos.

## Pedido de acesso a sistemas

1. Abrir um chamado no portal de chamados, na fila "Infraestrutura", com o assunto "Acesso" e o nome do sistema.
2. O gestor do colaborador aprova o pedido no próprio chamado.
3. A Infraestrutura libera o acesso em até um dia útil após a aprovação.

## Atualização de painéis da Inteligência Operacional

1. A rotina do Airflow atualiza o armazém de dados às 6h.
2. O analista responsável confere, até as 8h30, se a rotina terminou sem erros, no painel de monitoramento do Airflow.
3. Se houver erro, o analista comunica o atraso no canal do setor e abre um chamado na fila "Sistemas" quando o problema estiver na origem dos dados.
4. Com a carga concluída, os painéis do Power BI são atualizados automaticamente às 8h45.

## Implantação de mudanças no SGE

1. A mudança é aprovada em revisão de código e passa nos testes automatizados.
2. A área de negócio valida a mudança no ambiente de homologação.
3. A implantação em produção é feita às quartas-feiras, às 14h, pelo desenvolvedor responsável, com acompanhamento da Infraestrutura.

## Comunicação de incidentes

Qualquer colaborador que perceber um sistema fora do ar deve abrir um chamado de prioridade alta e avisar no canal do setor responsável.

## Proteção de dados

Dados pessoais de clientes e destinatários só podem ser usados para as finalidades do serviço de entrega. É proibido copiá-los para computadores pessoais, planilhas locais ou ferramentas externas não aprovadas.
