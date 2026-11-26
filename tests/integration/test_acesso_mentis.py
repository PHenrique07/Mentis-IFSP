from sqlmodel import Session, select

from backend.models import Usuario


def test_cadastro_publico_reserva_papel_de_professor(cliente, banco_isolado):
    dados = {"nome": "Docente", "email": "docente@teste.com", "senha": "senha-teste"}
    rejeitado = cliente.post("/cadastro", json={**dados, "tipo_usuario": "professor"})
    assert rejeitado.status_code == 403

    cadastrado = cliente.post("/cadastro", json=dados)
    assert cadastrado.status_code == 201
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

    login = cliente.post("/login", json={"email": "emanuel@teste.com", "senha": "senha-docente"})
    assert login.status_code == 200
    assert login.json["usuario"]["tipo"] == "professor"


def test_ranking_global_nao_expoe_nomes(cliente):
    assert cliente.get("/ranking/1").status_code == 404
