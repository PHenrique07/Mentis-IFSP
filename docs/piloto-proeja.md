# Piloto de matemática com o PROEJA

## Ensaio com Emanuel

- Confirmar uma turma, duas semanas de aplicação e os três temas. Aprovar objetivos, gabaritos, resoluções e as duas formas do diagnóstico. As atividades do repositório são fictícias e servem ao ensaio.
- Combinar datas e metas de participação e conclusão. Confirmar com o IFSP hospedagem, acesso, prazo de retenção e condições para divulgar os resultados.
- Criar a turma depois de importar o currículo. Compartilhar o convite em aula. Aplicar o diagnóstico inicial antes de disponibilizar a prática em aula. Ensaiar cadastro, entrada na turma, diagnóstico inicial, prática, liberação docente do diagnóstico final e exportação.
- Configurar um formulário institucional opcional sem nome, e-mail, código de aluno ou coleta automática de conta. Usar três perguntas sobre clareza, dificuldade e o que mudariam. Ao fim, conversar com Emanuel sobre aplicação em aula e qualidade das questões.

## Autoria e publicação

Emanuel envia material pedagógico sem dados de alunos. Um agente prepara o currículo versionado e a prévia de gabaritos e resoluções. Emanuel revisa a prévia. A equipe aprova o PR e executa uma publicação com `python seeds.py --atualizar-conteudo`. Preserve as ordens que já identificam módulos e atividades. Acrescente atividades ao final da trilha. Congele a versão dos diagnósticos durante a turma. Consulte o [fluxo de avaliação e a regra de classificação](diagnostico-mentis.md).

## Hospedagem e banco

1. Prepare um serviço WSGI persistente atrás de HTTPS. O Flask serve a API e a interface na mesma origem. O ponto de entrada é `app:app`. Para executar localmente com Waitress, use `python -m waitress --listen=127.0.0.1:5000 app:app`.
2. Crie projetos Supabase separados para teste e piloto. Desative a Data API e ative a exigência de SSL. Use conexão direta se o serviço tiver IPv6 ou Session Pooler se o serviço tiver somente IPv4. Use o hostname e o certificado CA do painel. Configure `DATABASE_URL` com `sslrootcert` conforme `.env.example`. O servidor força `sslmode=verify-full`.
3. Forneça `MENTIS_JWT_SECRET`, `MENTIS_PASSWORD_PEPPER` e `MENTIS_REPORT_SECRET` distintos por ambiente no gerenciador de segredos. Preserve o pepper e a chave de pseudônimos no backup da configuração. Configure `MENTIS_FEEDBACK_URL` se houver formulário aprovado. Mantenha a geração de trilhas do painel desativada.
4. Inicialize o banco vazio com `python seeds.py`. Use a credencial com permissão de DDL só na publicação. Configure o serviço web com uma credencial de execução que possa ler e escrever nas tabelas e usar as sequências do Mentis. Provisione o professor com `python -m flask --app app criar-professor`.
5. Ensaie com contas fictícias em teste. Verifique TLS, autorização por turma, persistência após reinício e restauração de backup em ambiente isolado antes de cadastrar a turma. Faça backup antes de atualizar conteúdo ou esquema.

[Conexão do Supabase](https://supabase.com/docs/guides/database/connecting-to-postgres) · [Proteção da Data API](https://supabase.com/docs/guides/api/securing-your-api) · [Backups do Supabase](https://supabase.com/docs/guides/platform/backups)

## Resultados

O painel individual compara o pré e o pós por tema e indica as dificuldades da etapa disponível mais recente. Use os totais de acertos e erros para interpretar o nível e a criticidade. Cada tema tem três questões por etapa, por isso o resultado é um indício para o professor orientar a revisão com o aluno.

Informe no resumo os totais de matriculados, entregas do pré e do pós e conclusão da prática. Calcule a variação pré/pós somente entre quem completou as duas etapas e informe quantos ficaram fora da comparação. Use dados agregados no material compartilhado e trate o resultado como evidência descritiva dessa aplicação. Restrinja o CSV por aluno à equipe autorizada.
