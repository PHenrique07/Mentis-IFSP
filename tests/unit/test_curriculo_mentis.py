from copy import deepcopy

import pytest
from sqlmodel import Session, select

from backend import seeds
from backend.models import Atividade, Modulo, ProgressoUsuario, Questao, Trilha, Usuario


def test_importacao_preserva_identidades_e_progresso(banco_isolado, monkeypatch):
    seeds.semear_banco()
    with Session(banco_isolado) as session:
        assert len(session.exec(select(Modulo)).all()) == 3
        assert len(session.exec(select(Trilha)).all()) == 3
        assert len(session.exec(select(Atividade)).all()) == 6
        assert len(session.exec(select(Questao)).all()) == 24
        assert not session.exec(select(Usuario)).all()

        atividade = session.exec(select(Atividade).order_by(Atividade.id)).first()
        atividade_id = atividade.id
        questao_id = session.exec(
            select(Questao).where(Questao.atividade_id == atividade_id).order_by(Questao.id)
        ).first().id
        aluno = Usuario(nome="Exemplo", email="aluno@example.test", senha="hash-teste", tipo_usuario="aluno")
        session.add(aluno)
        session.flush()
        session.add(ProgressoUsuario(usuario_id=aluno.id, atividade_id=atividade_id))
        session.commit()

    conteudo = deepcopy(seeds.carregar_conteudo_educacional())
    atividade = conteudo[0]["atividades"][0]
    atividade["nome"] = "Representação de frações"
    atividade["questoes"][0]["curiosidade"] = "Divida a chapa em partes iguais."
    monkeypatch.setattr(seeds, "carregar_conteudo_educacional", lambda: conteudo)

    seeds.sincronizar_conteudo_educacional()
    seeds.sincronizar_conteudo_educacional()

    with Session(banco_isolado) as session:
        assert session.get(Atividade, atividade_id).nome == "Representação de frações"
        assert session.get(Questao, questao_id).conteudo["curiosidade"] == "Divida a chapa em partes iguais."
        assert session.exec(select(ProgressoUsuario)).one().atividade_id == atividade_id
        assert len(session.exec(select(Atividade)).all()) == 6
        assert len(session.exec(select(Questao)).all()) == 24


def test_conflito_reverte_todo_curriculo(banco_isolado, monkeypatch):
    seeds.semear_banco()
    with Session(banco_isolado) as session:
        atividade = session.exec(select(Atividade).order_by(Atividade.id.desc())).first()
        atividade.tipo = "minigame"
        session.commit()

    conteudo = deepcopy(seeds.carregar_conteudo_educacional())
    conteudo[0]["modulo"]["nome"] = "Alteração que deve ser revertida"
    monkeypatch.setattr(seeds, "carregar_conteudo_educacional", lambda: conteudo)

    with pytest.raises(ValueError, match="atividade de outro tipo"):
        seeds.sincronizar_conteudo_educacional()

    with Session(banco_isolado) as session:
        assert session.exec(select(Modulo).where(Modulo.ordem == 1)).one().nome == "Frações"
        assert len(session.exec(select(Questao)).all()) == 24


def test_previa_tem_gabarito_resolucao_e_nao_abre_banco(monkeypatch, capsys):
    def banco_indisponivel():
        pytest.fail("A prévia abriu o banco.")

    monkeypatch.setattr(seeds.crud, "criar_tabelas", banco_indisponivel)
    seeds.prever_conteudo()
    saida = capsys.readouterr().out
    assert "Frações" in saida
    assert "**Gabarito** — 3/8" in saida
    assert "**Resolução** — O denominador" in saida


def test_questao_precisa_de_um_gabarito():
    questao = deepcopy(seeds.carregar_conteudo_educacional()[0]["atividades"][0]["questoes"][0])
    questao["opcoes"][1]["correta"] = True
    with pytest.raises(ValueError, match="única alternativa correta"):
        seeds.validar_questao(questao)
