from sqlmodel import Session, select

from backend.models import Usuario


def test_cadastro_publico_reserva_papel_de_professor(cliente, banco_isolado):
    dados = {"nome": "Docente", "email": "docente@teste.com", "senha": "senha-teste"}
    rejeitado = cliente.post("/cadastro", json={**dados, "tipo_usuario": "professor"})
    assert rejeitado.status_code == 403

    cadastrado = cliente.post("/cadastro", json=dados)
    assert cadastrado.status_code == 201
    assert cliente.post("/login", json={**dados, "perfil": "professor"}).status_code == 403
    with Session(banco_isolado) as sessao:
        conta = sessao.exec(select(Usuario)).one()
        assert conta.tipo_usuario == "aluno"
        assert conta.data_nascimento is None


def test_provisionamento_docente_local(cliente):
    from backend.app import app

    resultado = app.test_cli_runner().invoke(
        args=["criar-professor", "--nome", "Emanuel", "--email", "emanuel@teste.com"],
        input="senha-docente\nsenha-docente\n",
    )
    assert resultado.exit_code == 0, resultado.output

    login = cliente.post("/login", json={"email": "emanuel@teste.com", "senha": "senha-docente", "perfil": "professor"})
    assert login.status_code == 200
    assert login.json["usuario"]["tipo"] == "professor"


def test_ranking_global_nao_expoe_nomes(cliente):
    assert cliente.get("/ranking/1").status_code == 404


def test_visitante_so_gera_contas_distintas_de_aluno(cliente, monkeypatch):
    from backend.app import app

    rota = "/login/visitante"
    assert cliente.get(rota).json == {"disponivel": False}
    assert cliente.post(rota).status_code == 404
    monkeypatch.setitem(app.config, "MENTIS_VISITANTE", True)
    assert cliente.get(rota).json == {"disponivel": True}

    primeiro = cliente.post(rota, json={"perfil": "professor"})
    segundo = cliente.post(rota)
    assert primeiro.status_code == 200
    assert primeiro.cache_control.no_store
    assert primeiro.json["usuario"]["tipo"] == "aluno"
    assert primeiro.json["usuario"]["id"] != segundo.json["usuario"]["id"]
    cabecalho = {"Authorization": f"Bearer {primeiro.json['token']}"}
    assert cliente.get("/api/professor/turmas", headers=cabecalho).status_code == 403
    assert cliente.get("/api/perfil", headers=cabecalho).status_code == 200
