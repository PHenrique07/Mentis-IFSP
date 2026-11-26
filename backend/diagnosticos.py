import csv
from functools import wraps
from hmac import digest
from io import StringIO

from flask import jsonify, request, Response
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from .dados.avaliacoes import AVALIACOES, VERSAO_DIAGNOSTICO
from .models import (
    Atividade, DiagnosticoEntrega, DiagnosticoTurma, ProgressoUsuario,
    Trilha, Turma, TurmaAluno, TurmaTrilha,
)


def matriculado(sessao, turma_id, aluno_id):
    matricula = select(TurmaAluno.id).where(
        TurmaAluno.turma_id == turma_id, TurmaAluno.aluno_id == aluno_id,
    )
    return sessao.exec(matricula).first() is not None


def obter_entrega(sessao, turma_id, aluno_id, etapa):
    return sessao.exec(select(DiagnosticoEntrega).where(
        DiagnosticoEntrega.turma_id == turma_id,
        DiagnosticoEntrega.aluno_id == aluno_id,
        DiagnosticoEntrega.etapa == etapa,
    )).one_or_none()


def inicializar_diagnostico(sessao, turma_id):
    configuracao = sessao.get(DiagnosticoTurma, turma_id)
    if configuracao is None:
        configuracao = DiagnosticoTurma(turma_id=turma_id, versao=VERSAO_DIAGNOSTICO)
        sessao.add(configuracao)
        try:
            sessao.commit()
        except IntegrityError:
            sessao.rollback()
            configuracao = sessao.get(DiagnosticoTurma, turma_id)
            if configuracao is None:
                raise
    return configuracao


def corrigir(questoes, respostas):
    resultado = {}
    for (tema, _, _, correta), resposta in zip(questoes, respostas):
        item = resultado.setdefault(tema, {"acertos": 0, "total": 0})
        item["total"] += 1
        item["acertos"] += resposta == correta
    return resultado


def classificar(resultado):
    acertos, total = resultado["acertos"], resultado["total"]
    if acertos == total:
        return "Consolidado", "Baixa"
    if acertos * 2 >= total:
        return "Em desenvolvimento", "Moderada"
    return "Inicial", "Alta"


def detalhar_aluno(sessao, turma_id, aluno_id):
    pre = obter_entrega(sessao, turma_id, aluno_id, "pre")
    pos = obter_entrega(sessao, turma_id, aluno_id, "pos")
    referencia = pos or pre
    configuracao = sessao.get(DiagnosticoTurma, turma_id)
    versao = configuracao.versao if configuracao else VERSAO_DIAGNOSTICO
    aspectos = []
    for tema, nome in AVALIACOES[versao]["temas"].items():
        etapas = {}
        for etapa, entrega in (("pre", pre), ("pos", pos)):
            if entrega:
                item = entrega.resultado[tema]
                etapas[etapa] = {**item, "erros": item["total"] - item["acertos"]}
        nivel, criticidade = (
            classificar(referencia.resultado[tema]) if referencia else (None, None)
        )
        aspectos.append({
            "tema": nome, "etapas": etapas, "nivel": nivel, "criticidade": criticidade,
        })
    prioridades = [
        item["tema"] for criticidade in ("Alta", "Moderada")
        for item in aspectos if item["criticidade"] == criticidade
    ]
    return {
        "etapa_referencia": referencia.etapa if referencia else None,
        "aspectos": aspectos,
        "prioridades": prioridades,
    }


def dados_da_turma(sessao, turma_id):
    alunos = sessao.exec(select(TurmaAluno.aluno_id).where(
        TurmaAluno.turma_id == turma_id,
    ).distinct().order_by(TurmaAluno.aluno_id)).all()
    entregas = {"pre": {}, "pos": {}}
    for entrega in sessao.exec(select(DiagnosticoEntrega).where(
        DiagnosticoEntrega.turma_id == turma_id,
        DiagnosticoEntrega.aluno_id.in_(alunos),
    )):
        entregas[entrega.etapa][entrega.aluno_id] = entrega

    atividades = sessao.exec(select(Atividade.id)
        .join(Trilha, Trilha.id == Atividade.trilha_id)
        .join(TurmaTrilha, TurmaTrilha.trilha_id == Trilha.id)
        .where(TurmaTrilha.turma_id == turma_id, Trilha.professor_id.is_(None), Atividade.tipo == "quiz")
        .distinct()).all()
    praticas = dict.fromkeys(alunos, 0)
    for aluno_id, _ in sessao.exec(select(ProgressoUsuario.usuario_id, ProgressoUsuario.atividade_id)
        .where(
            ProgressoUsuario.usuario_id.in_(alunos),
            ProgressoUsuario.atividade_id.in_(atividades),
        ).distinct()):
        praticas[aluno_id] += 1
    return alunos, entregas, praticas, len(atividades)


def media_diagnostico(entregas, pares):
    percentuais = []
    for aluno_id in pares:
        itens = entregas[aluno_id].resultado.values()
        percentuais.append(100 * sum(item["acertos"] for item in itens) / sum(item["total"] for item in itens))
    return sum(percentuais) / len(percentuais)


def exportar_diagnosticos(chave, turma_id, temas, alunos, entregas, praticas, total_praticas):
    arquivo = StringIO()
    csv_turma = csv.writer(arquivo, delimiter=";")
    csv_turma.writerow([
        "participante", "praticas_concluidas", "total_praticas", "etapa", "versao",
        "tema", "acertos", "erros", "total",
    ])
    for aluno_id in alunos:
        codigo = digest(chave.encode(), f"mentis:relatorio:{turma_id}:{aluno_id}".encode(), "sha256").hex()[:16]
        for etapa, registros in entregas.items():
            entrega = registros.get(aluno_id)
            for tema, nome in temas.items():
                item = entrega.resultado[tema] if entrega else None
                acertos = item["acertos"] if item else ""
                total = item["total"] if item else ""
                erros = total - acertos if item else ""
                csv_turma.writerow([
                    f"AL-{codigo}", praticas[aluno_id], total_praticas, etapa,
                    entrega.versao if entrega else "", nome, acertos, erros, total,
                ])
    return "\ufeff" + arquivo.getvalue()


def registrar_diagnosticos(app, token_obrigatorio, obter_engine):
    def acesso(papel):
        def decorar(funcao):
            @token_obrigatorio
            @wraps(funcao)
            def executar(turma_id, **parametros):
                if request.usuario_tipo != papel:
                    return jsonify({"erro": "Esta ação não está disponível para este perfil."}), 403
                with Session(obter_engine()) as sessao:
                    turma = sessao.get(Turma, turma_id)
                    autorizado = turma and (
                        turma.professor_id == request.usuario_id if papel == "professor"
                        else matriculado(sessao, turma_id, request.usuario_id)
                    )
                    if not autorizado:
                        return jsonify({"erro": "Turma não encontrada ou sem permissão."}), 404
                    resposta = app.make_response(funcao(sessao, turma_id, **parametros))
                    resposta.cache_control.no_store = True
                    return resposta
            return executar
        return decorar

    @app.get("/api/aluno/turmas/<int:turma_id>/diagnosticos")
    @acesso("aluno")
    def resumo_diagnostico_aluno(sessao, turma_id):
        pre = obter_entrega(sessao, turma_id, request.usuario_id, "pre")
        pos = obter_entrega(sessao, turma_id, request.usuario_id, "pos")
        configuracao = sessao.get(DiagnosticoTurma, turma_id)
        pos_liberado = bool(configuracao and configuracao.pos_liberado)
        return jsonify({
            "pre": {"entregue": bool(pre), "disponivel": not pre and not pos_liberado, "encerrado": pos_liberado},
            "pos": {"entregue": bool(pos), "disponivel": bool(pre and pos_liberado and not pos)},
        })

    @app.route("/api/aluno/turmas/<int:turma_id>/diagnosticos/<etapa>", methods=["GET", "POST"])
    @acesso("aluno")
    def diagnostico_aluno(sessao, turma_id, etapa):
        if etapa not in ("pre", "pos"):
            return jsonify({"erro": "Etapa inexistente."}), 404
        aluno_id = request.usuario_id
        if obter_entrega(sessao, turma_id, aluno_id, etapa):
            return jsonify({"status": "entregue"})
        configuracao = sessao.get(DiagnosticoTurma, turma_id)
        if etapa == "pre" and configuracao and configuracao.pos_liberado:
            return jsonify({"erro": "O diagnóstico inicial foi encerrado pelo professor."}), 409
        if etapa == "pos" and not (
            configuracao and configuracao.pos_liberado and obter_entrega(sessao, turma_id, aluno_id, "pre")
        ):
            return jsonify({"erro": "O diagnóstico final depende da entrega inicial e da liberação do professor."}), 409

        versao = configuracao.versao if configuracao else VERSAO_DIAGNOSTICO
        avaliacao = AVALIACOES[versao]
        questoes = avaliacao[etapa]
        if request.method != "POST":
            return jsonify({
                "status": "disponivel",
                "versao": versao,
                "questoes": [
                    {"tema": avaliacao["temas"][tema], "enunciado": enunciado, "opcoes": opcoes}
                    for tema, enunciado, opcoes, _ in questoes
                ],
            })

        dados = request.get_json(silent=True)
        if not isinstance(dados, dict):
            return jsonify({"erro": "Envie as respostas do diagnóstico."}), 400
        if dados.get("versao") != versao:
            return jsonify({"erro": "A versão do diagnóstico mudou. Reabra a atividade."}), 409
        respostas = dados.get("respostas")
        if not isinstance(respostas, list) or len(respostas) != len(questoes) or any(
            type(opcao) is not int or not 0 <= opcao < len(questao[2])
            for questao, opcao in zip(questoes, respostas)
        ):
            return jsonify({"erro": "Marque uma opção válida em cada questão."}), 400
        inicializar_diagnostico(sessao, turma_id)
        if etapa == "pre":
            # Serializa o envio inicial com a atualização que libera a etapa final.
            configuracao = sessao.exec(
                select(DiagnosticoTurma).where(DiagnosticoTurma.turma_id == turma_id)
                .with_for_update().execution_options(populate_existing=True)
            ).one()
            if obter_entrega(sessao, turma_id, aluno_id, etapa):
                return jsonify({"status": "entregue"})
            if configuracao.pos_liberado:
                return jsonify({"erro": "O diagnóstico inicial foi encerrado pelo professor."}), 409
        if configuracao.versao != versao:
            return jsonify({"erro": "A versão do diagnóstico mudou. Reabra a atividade."}), 409
        sessao.add(DiagnosticoEntrega(
            turma_id=turma_id, aluno_id=aluno_id, etapa=etapa, versao=versao,
            resultado=corrigir(questoes, respostas),
        ))
        try:
            sessao.commit()
        except IntegrityError:
            sessao.rollback()
            if obter_entrega(sessao, turma_id, aluno_id, etapa):
                return jsonify({"status": "entregue"})
            raise
        return jsonify({"status": "entregue"}), 201

    @app.get("/api/professor/turmas/<int:turma_id>/diagnosticos")
    @acesso("professor")
    def resumo_diagnostico_professor(sessao, turma_id):
        alunos, entregas, praticas, total_praticas = dados_da_turma(sessao, turma_id)
        configuracao = sessao.get(DiagnosticoTurma, turma_id)
        pares = entregas["pre"].keys() & entregas["pos"].keys()
        comparacao = None
        if pares:
            media_pre = media_diagnostico(entregas["pre"], pares)
            media_pos = media_diagnostico(entregas["pos"], pares)
            comparacao = {
                "pre": round(media_pre, 1), "pos": round(media_pos, 1),
                "variacao": round(media_pos - media_pre, 1),
            }
        return jsonify({
            "matriculados": len(alunos),
            "entregas_pre": len(entregas["pre"]),
            "entregas_pos": len(entregas["pos"]),
            "pares": len(pares),
            "comparacao": comparacao,
            "pos_liberado": bool(configuracao and configuracao.pos_liberado),
            "pratica_concluida": sum(total_praticas > 0 and total == total_praticas for total in praticas.values()),
            "total_praticas": total_praticas,
        })

    @app.post("/api/professor/turmas/<int:turma_id>/diagnosticos/liberar-pos")
    @acesso("professor")
    def liberar_diagnostico_pos(sessao, turma_id):
        configuracao = inicializar_diagnostico(sessao, turma_id)
        configuracao.pos_liberado = True
        sessao.add(configuracao)
        sessao.commit()
        return jsonify({"pos_liberado": True})

    @app.get("/api/professor/turmas/<int:turma_id>/diagnosticos/alunos/<int:aluno_id>")
    @acesso("professor")
    def diagnostico_individual(sessao, turma_id, aluno_id):
        if not matriculado(sessao, turma_id, aluno_id):
            return jsonify({"erro": "Aluno não pertence a esta turma."}), 404
        return jsonify(detalhar_aluno(sessao, turma_id, aluno_id))

    @app.get("/api/professor/turmas/<int:turma_id>/diagnosticos/exportar")
    @acesso("professor")
    def diagnostico_csv(sessao, turma_id):
        dados = dados_da_turma(sessao, turma_id)
        configuracao = sessao.get(DiagnosticoTurma, turma_id)
        versao = configuracao.versao if configuracao else VERSAO_DIAGNOSTICO
        return Response(
            exportar_diagnosticos(app.config["MENTIS_REPORT_SECRET"], turma_id, AVALIACOES[versao]["temas"], *dados),
            content_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="diagnosticos-turma-{turma_id}.csv"'},
        )
