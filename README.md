# Mentis By Sementis

Piloto de nivelamento em matemática para ingressantes em cursos técnicos do PROEJA. A versão demonstra frações, porcentagem e proporcionalidade, com prática gamificada e acompanhamento docente entre o diagnóstico inicial e o final.

O Mentis partiu do commit `b39f764ad5e56afeaab51855a9c0ebfae060a893` do Sementis. O remoto `upstream` identifica o projeto de origem. O Mentis tem banco, configuração e implantação próprios. Consulte o [roteiro do piloto](docs/piloto-proeja.md) e o [mapa técnico](CONTEXT.md).

## Abrir no Windows

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m backend.config
.\venv\Scripts\python.exe seeds.py
.\venv\Scripts\python.exe -m flask --app app criar-professor
.\venv\Scripts\python.exe app.py
```

Abra [http://127.0.0.1:5000](http://127.0.0.1:5000). A configuração gera três segredos locais no `.env` e só precisa ser executada uma vez. Para criar uma conta docente, informe nome, e-mail e senha no terminal. Alunos se cadastram pela interface e usam o convite enviado pelo professor.

Na demonstração com SQLite, configure MENTIS_VISITANTE=1 para habilitar **Entrar como aluno visitante** na aba **Entrar**. Cada entrada cria um perfil separado sem e-mail real, com sessão de oito horas. Use **Sou professor** para entrar no painel de turmas com uma conta provisionada pelo terminal.

## Atualizar conteúdo e cores

- Gere a prévia da prática com `python seeds.py --prever-conteudo`. Publique o conteúdo revisado com `python seeds.py --atualizar-conteudo`. Veja o [contrato de autoria](backend/dados/CONTEXT.md).
- Ajuste a paleta em [frontend/css/tema.css](frontend/css/tema.css). A opção **Aparência** permite seguir o dispositivo ou fixar claro ou escuro.

## Validar

```powershell
.\venv\Scripts\python.exe -m pip install pytest
.\venv\Scripts\python.exe -m pytest -q
```

A suíte automatizada usa SQLite isolado. Valide também o fluxo com dados fictícios no PostgreSQL de teste e no navegador em largura de celular, conforme o [roteiro](docs/piloto-proeja.md).
