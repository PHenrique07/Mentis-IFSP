import csv
from datetime import datetime
from io import StringIO

import jwt
import pytest
from sqlmodel import Session

from backend.dados.avaliacoes import AVALIACOES, VERSAO_DIAGNOSTICO
from backend.models import (
    Atividade, Modulo, ProgressoUsuario, Trilha, Turma, TurmaAluno, TurmaTrilha, Usuario,
)


@pytest.fixture
def turma_piloto(cliente, banco_isolado):
    from backend.app import SECRET_KEY

    with Session(banco_isolado) as sessao:
        perfis = ("professor", "outro_professor", "aluno", "ausente", "visitante")
        usuarios = {
            nome: Usuario(nome=nome, email=f"{nome}@teste.com", senha="hash",
                          tipo_usuario="professor" if "professor" in nome else "aluno")
            for nome in perfis
        }
        sessao.add_all(usuarios.values())
        sessao.commit()
        dono = usuarios["professor"]
        aluno = usuarios["aluno"]
        turma = Turma(nome="Nivelamento", codigo_convite="PILOTO", professor_id=dono.id)
        modulo = Modulo(nome="Matemática", descricao="Teste", ordem=1)
        sessao.add_all([turma, modulo])
        sessao.commit()
        sessao.add_all([
            TurmaAluno(turma_id=turma.id, aluno_id=aluno.id),
            TurmaAluno(turma_id=turma.id, aluno_id=usuarios["ausente"].id),
        ])
        publica = Trilha(nome="Prática", ordem=1, modulo_id=modulo.id)
        personalizada = Trilha(nome="Extra", ordem=2, modulo_id=modulo.id, professor_id=dono.id)
        sessao.add_all([publica, personalizada])
        sessao.commit()
        pratica = Atividade(nome="Frações", tipo="quiz", ordem=1, trilha_id=publica.id)
        minigame = Atividade(nome="Jogo", tipo="minigame", ordem=2, trilha_id=publica.id)
        extra = Atividade(nome="Extra", tipo="quiz", ordem=1, trilha_id=personalizada.id)
        sessao.add_all([pratica, minigame, extra])
        sessao.add_all([
            TurmaTrilha(turma_id=turma.id, trilha_id=publica.id),
            TurmaTrilha(turma_id=turma.id, trilha_id=personalizada.id),
        ])
        sessao.commit()
        sessao.add_all([
            ProgressoUsuario(usuario_id=aluno.id, atividade_id=pratica.id, data_conclusao=datetime(2020, 1, 1)),
            ProgressoUsuario(usuario_id=aluno.id, atividade_id=pratica.id, data_conclusao=datetime(2020, 1, 2)),
            ProgressoUsuario(usuario_id=aluno.id, atividade_id=extra.id),
        ])
        sessao.commit()
        tokens = {
            nome: {"Authorization": "Bearer " + jwt.encode({
                "usuario_id": usuario.id,
                "nome": usuario.nome,
                "tipo": usuario.tipo_usuario,
            }, SECRET_KEY, algorithm="HS256")}
            for nome, usuario in usuarios.items()
        }
        return turma.id, aluno.id, usuarios["visitante"].id, tokens


def respostas_da_etapa(etapa, primeiros_acertos):
    gabarito = [questao[3] for questao in AVALIACOES[VERSAO_DIAGNOSTICO][etapa]]
    respostas = [
        opcao if indice < primeiros_acertos else (opcao + 1) % 4
        for indice, opcao in enumerate(gabarito)
    ]
    return {"versao": VERSAO_DIAGNOSTICO, "respostas": respostas}


def test_diagnostico_classificacao_resultado_pareado_e_csv(cliente, turma_piloto):
    turma_id, aluno_id, _, tokens = turma_piloto
    estudante = tokens["aluno"]
    docente = tokens["professor"]
    aluno_url = f"/api/aluno/turmas/{turma_id}/diagnosticos"
    professor_url = f"/api/professor/turmas/{turma_id}/diagnosticos"
    individual = f"{professor_url}/alunos/{aluno_id}"

    assert cliente.get(individual, headers=docente).json["etapa_referencia"] is None
    assert cliente.get(f"{aluno_url}/pos", headers=estudante).status_code == 409
    questoes = cliente.get(f"{aluno_url}/pre", headers=estudante)
    assert questoes.cache_control.no_store
    assert len(questoes.json["questoes"]) == 9
    assert all(set(questao) == {"tema", "enunciado", "opcoes"} for questao in questoes.json["questoes"])

    invalidas = respostas_da_etapa("pre", 3)
    invalidas["respostas"][3] = True
    assert cliente.post(f"{aluno_url}/pre", json=invalidas, headers=estudante).status_code == 400
    assert cliente.post(f"{aluno_url}/pre", json={"versao": "outra"}, headers=estudante).status_code == 409

    entrega = cliente.post(f"{aluno_url}/pre", json=respostas_da_etapa("pre", 3), headers=estudante)
    assert entrega.status_code == 201
    assert entrega.json == {"status": "entregue"}
    assert cliente.post(f"{aluno_url}/pre", json=respostas_da_etapa("pre", 9), headers=estudante).json == entrega.json
    assert cliente.get(f"{aluno_url}/pre", headers=estudante).json == entrega.json
    assert cliente.get(f"{aluno_url}/pos", headers=estudante).status_code == 409
    detalhes = cliente.get(individual, headers=docente).json
    assert detalhes["etapa_referencia"] == "pre"
    assert detalhes["prioridades"] == ["Porcentagem", "Proporcionalidade"]

    assert cliente.post(f"{professor_url}/liberar-pos", headers=docente).json["pos_liberado"]
    assert cliente.get(aluno_url, headers=tokens["ausente"]).json["pre"] == {
        "entregue": False, "disponivel": False, "encerrado": True,
    }
    assert cliente.get(f"{aluno_url}/pre", headers=tokens["ausente"]).status_code == 409
    assert cliente.post(f"{aluno_url}/pre", json=respostas_da_etapa("pre", 9), headers=tokens["ausente"]).status_code == 409
    assert cliente.post(f"{aluno_url}/pre", json=respostas_da_etapa("pre", 9), headers=estudante).json == entrega.json
    assert cliente.get(f"{aluno_url}/pos", headers=tokens["ausente"]).status_code == 409
    assert cliente.get(aluno_url, headers=estudante).json["pos"]["disponivel"]
    assert cliente.post(f"{aluno_url}/pos", json=respostas_da_etapa("pos", 5), headers=estudante).status_code == 201

    detalhes = cliente.get(individual, headers=docente).json
    assert detalhes["etapa_referencia"] == "pos"
    assert detalhes["prioridades"] == ["Proporcionalidade", "Porcentagem"]
    assert detalhes["aspectos"][1] == {
        "tema": "Porcentagem", "nivel": "Em desenvolvimento", "criticidade": "Moderada",
        "etapas": {
            "pre": {"acertos": 0, "erros": 3, "total": 3},
            "pos": {"acertos": 2, "erros": 1, "total": 3},
        },
    }
    resumo = cliente.get(professor_url, headers=docente).json
    assert (resumo["matriculados"], resumo["entregas_pre"], resumo["entregas_pos"], resumo["pares"]) == (2, 1, 1, 1)
    assert (resumo["pratica_concluida"], resumo["total_praticas"]) == (1, 1)
    assert resumo["comparacao"] == {"pre": 33.3, "pos": 55.6, "variacao": 22.2}

    csv_resposta = cliente.get(f"{professor_url}/exportar", headers=docente)
    assert csv_resposta.mimetype == "text/csv"
    assert "aluno@teste.com" not in csv_resposta.text
    registros = list(csv.DictReader(StringIO(csv_resposta.text.lstrip("\ufeff")), delimiter=";"))
    assert len(registros) == 12
    assert len({registro["participante"] for registro in registros}) == 2
    assert sum(registro["acertos"] != "" for registro in registros) == 6
    assert registros[4]["tema"] == "Porcentagem"
    assert registros[4]["acertos"] == "2"
    assert registros[4]["praticas_concluidas"] == "1"


def test_diagnostico_isola_turma_papel_e_matricula(cliente, turma_piloto):
    turma_id, aluno_id, visitante_id, tokens = turma_piloto
    aluno_url = f"/api/aluno/turmas/{turma_id}/diagnosticos"
    professor_url = f"/api/professor/turmas/{turma_id}/diagnosticos"

    assert cliente.get(aluno_url).status_code == 401
    assert cliente.post(f"{aluno_url}/pre", headers=tokens["visitante"]).status_code == 404
    assert cliente.get(f"{aluno_url}/pre", headers=tokens["professor"]).status_code == 403
    assert cliente.get(f"{professor_url}/alunos/{aluno_id}", headers=tokens["aluno"]).status_code == 403
    assert cliente.get(f"{professor_url}/alunos/{visitante_id}", headers=tokens["professor"]).status_code == 404
    assert cliente.get(f"{professor_url}/exportar", headers=tokens["outro_professor"]).status_code == 404
    assert cliente.post(f"{professor_url}/liberar-pos", headers=tokens["outro_professor"]).status_code == 404
