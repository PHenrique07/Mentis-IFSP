# Diagnóstico de matemática do Mentis

## Aplicação com a turma

1. Peça que os alunos entreguem o diagnóstico inicial na página **Minhas turmas**, antes das trilhas de prática.
2. Depois da prática, abra a turma no painel docente e escolha **Liberar diagnóstico final**. A liberação encerra o inicial e abre o final para quem já entregou o inicial.
3. Abra **Raio-X** ao lado de um aluno para ver os acertos e os erros de cada tema, a classificação e as prioridades de revisão. A ficha usa o diagnóstico final como referência quando disponível e indica a falta de entrega.
4. Use **Baixar CSV do diagnóstico** para obter um arquivo por turma, com um código por participante e linhas por tema e etapa. O bloco do diagnóstico mostra a comparação apenas para alunos com as duas etapas entregues.

Cada etapa tem nove questões, três por tema. Para cada tema, 0 ou 1 acerto corresponde a nível inicial e criticidade alta, 2 acertos a nível em desenvolvimento e criticidade moderada, e 3 acertos a nível consolidado e criticidade baixa. Use os resultados observados para orientar a revisão. A amostra por tema é pequena e a diferença de pontuação entre etapas também pode refletir outros fatores.

A métrica de prática conta atividades de quiz das trilhas públicas vinculadas à turma, concluídas distintas, independentemente da data de matrícula. Uma entrega de diagnóstico fica registrada na turma e pode ser consultada pelo professor responsável. Um reenvio devolve a confirmação original.

## Conteúdo e dados

- O banco de perguntas em [avaliacoes.py](../backend/dados/avaliacoes.py) contém material fictício de demonstração. Obtenha a revisão do professor antes de aplicar. Para substituir perguntas, crie uma nova versão e mantenha a anterior. No primeiro envio ou liberação do final, a turma fixa sua versão. Finalize a revisão antes de abrir o diagnóstico para evitar divergências entre versões durante uma turma.
- O Flask só envia o enunciado, o tema e as opções ao aluno. O servidor persiste a contagem de acertos por tema e a versão utilizada. A ficha e o CSV verificam o professor proprietário da turma.
- O CSV usa uma chave exclusiva (`MENTIS_REPORT_SECRET`) para gerar códigos por turma. Conserve essa chave durante o piloto para manter os códigos estáveis entre exportações. Códigos pseudônimos e resultados individuais continuam sujeitos às regras de acesso e retenção combinadas com a instituição.
- A inicialização acrescenta as tabelas de diagnóstico ao esquema do banco. Use um banco novo para o piloto. Bases criadas antes da restrição de matrícula única precisam tratar eventuais duplicatas e aplicar a restrição antes de receber dados reais.
