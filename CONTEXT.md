# Contexto da raiz e execução

A raiz contém entradas de execução, configuração, documentação e os diretórios do produto. Consulte [AGENTS.md](AGENTS.md) para regras globais e roteamento.

## Entradas e responsabilidades

| Arquivo/área | Responsabilidade |
| --- | --- |
| [app.py](app.py) | Entrada compatível de Flask/WSGI; exporta a aplicação de `backend.app` |
| [seeds.py](seeds.py) | Entrada da sementeira e de `--atualizar-conteudo` |
| [backend/CONTEXT.md](backend/CONTEXT.md) | API, persistência, regras, geração de trilhas e Arena |
| [frontend/CONTEXT.md](frontend/CONTEXT.md) | Páginas e arquivos públicos |
| [tests/CONTEXT.md](tests/CONTEXT.md) | Testes automatizados e scripts manuais |
| [pytest.ini](pytest.ini) | Descoberta de testes automatizados e caminho de imports |
| `mentis.db`, `.env` | Banco e configuração locais, ignorados pelo Git |

## Processo

Execute `python -m backend.config` uma vez para gerar os segredos locais e `python seeds.py` para preparar o currículo. Execute a API pela raiz com `python app.py` ou `flask run`. Para servir somente a interface em outro terminal, use `python -m http.server 3000 --directory frontend`. O Flask também serve a interface na porta 5000.

Os módulos internos são importados como `backend.models`, `backend.crud` etc.; imports entre módulos do pacote são relativos. Não copie a implementação para os lançadores da raiz.

## Invariantes

- `backend/caminhos.py` resolve caminhos a partir de `__file__`, sem depender do diretório atual.
- O banco local do Mentis fica em `mentis.db`. `DATABASE_URL` permite usar PostgreSQL com certificado verificado. API e importador usam o mesmo engine.
- O carregamento de `.env` continua na raiz. O currículo está em `backend/dados/questoes.json`.
- `/home.html`, `/js/*`, `/css/*`, `/assets/*`, `/pwa/*`, `/FlapFish/*` e `/sw.js` mantêm os caminhos públicos. `frontend/` é o diretório físico, não um prefixo das URLs.
- Em implantação, use uma origem HTTPS para o Flask e a interface, com entrada WSGI `app:app`. Siga o [roteiro do piloto](docs/piloto-proeja.md).

## Saídas e validação

Ao mudar uma entrada ou caminho, confira imports, localização de dados, acesso aos arquivos públicos e testes de regressão. Veja [Validação](docs/referencias/validacao.md) e o [registro da reorganização](docs/reestruturacao.md).
