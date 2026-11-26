# Currículo de prática do Mentis

[questoes.json](questoes.json) é a fonte versionada dos quizzes de prática. Os módulos do piloto são Frações, Porcentagem e Proporcionalidade. Os diagnósticos usam questões próprias e permanecem fixos durante a aplicação.

## Produção e publicação

1. O professor envia material e exemplos sem dados de estudantes. O agente converte o material no formato atual, com quatro alternativas por pergunta, um gabarito e uma resolução curta.
2. Rode `python seeds.py --prever-conteudo` para validar a estrutura e apresentar enunciados, alternativas, gabaritos e resoluções sem acessar o banco. Inclua no PR a prévia das atividades alteradas. No PowerShell, para salvar a prévia, use `python -X utf8 seeds.py --prever-conteudo | Set-Content -Encoding utf8 previa.md`. A prévia fica no PR, fora do diretório público.
3. O professor confere a clareza, dificuldade, resultado e resolução antes de aprovar. Após o merge, rode `python seeds.py --atualizar-conteudo` no ambiente de teste. Confira o quiz na turma e repita o comando no banco do piloto quando a versão estiver pronta para publicar.

## Contrato de dados

- O formato continua módulo → uma trilha pública → atividade → questão. Preencha a resolução no campo `curiosidade`, exibido pelo quiz depois da resposta.
- O importador identifica módulos pela `ordem` e atividades pela `ordem` dentro da trilha. Mantenha esses números ao editar títulos e questões. Para acrescentar uma atividade, atribua a próxima ordem livre. Retirar itens do JSON mantém suas linhas no banco. Se for necessário retirar uma atividade publicada, trate a retirada como mudança explícita com análise do progresso existente.
- A execução inicial com `python seeds.py` e a atualização usam a mesma rotina transacional. Ela cria ou atualiza conteúdo sem criar usuários, turmas e minigames. Usam a mesma configuração de banco da API. Execute a publicação com uma única instância do comando.
- `GET /api/modulos/progresso` fornece IDs, nomes e ordem dos módulos. `GET /api/modulos/<id>/trilhas` traz as atividades, e `GET /api/atividades/<id>/questoes` alimenta o quiz de prática.

Confira os testes do importador com `python -m pytest tests/unit/test_curriculo_mentis.py tests/unit/test_caminhos.py`.
