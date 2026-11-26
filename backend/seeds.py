import argparse
import json

from sqlmodel import Session, select

from . import crud
from .caminhos import CAMINHO_BANCO, CAMINHO_QUESTOES
from .models import Atividade, Modulo, Questao, Trilha

DB_PATH = CAMINHO_BANCO


def exigir_texto(dados, campo):
    valor = dados.get(campo)
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError(f'O campo "{campo}" deve conter texto.')


def exigir_lista(dados, campo):
    valor = dados.get(campo)
    if not isinstance(valor, list) or not valor:
        raise ValueError(f'O campo "{campo}" deve conter uma lista não vazia.')
    return valor


def validar_ordem(dados, ordens, contexto):
    ordem = dados.get("ordem")
    if type(ordem) is not int or ordem < 1 or ordem in ordens:
        raise ValueError(f"{contexto}: ordem inválida ou repetida.")
    ordens.add(ordem)


def validar_questao(questao):
    exigir_texto(questao, "pergunta")
    exigir_texto(questao, "curiosidade")
    if questao.get("tipo") != "simples":
        raise ValueError("O currículo de prática usa questões de escolha única.")
    opcoes = exigir_lista(questao, "opcoes")
    if len(opcoes) != 4:
        raise ValueError("Uma questão precisa ter quatro alternativas.")
    for opcao in opcoes:
        exigir_texto(opcao, "texto")
        if type(opcao.get("correta")) is not bool:
            raise ValueError('O campo "correta" deve ser booleano.')
    if len({opcao["texto"].strip().casefold() for opcao in opcoes}) != len(opcoes):
        raise ValueError("Uma questão não pode ter alternativas repetidas.")
    if sum(opcao["correta"] for opcao in opcoes) != 1:
        raise ValueError("Uma questão precisa ter uma única alternativa correta.")


def carregar_conteudo_educacional():
    """Carrega e valida o currículo de prática inteiro antes de publicar."""
    with open(CAMINHO_QUESTOES, encoding="utf-8") as arquivo:
        conteudo = json.load(arquivo)

    ordens_modulos = set()
    for bloco in exigir_lista({"modulos": conteudo}, "modulos"):
        modulo = bloco["modulo"]
        exigir_texto(modulo, "nome")
        exigir_texto(modulo, "descricao")
        exigir_texto(bloco, "trilha")
        validar_ordem(modulo, ordens_modulos, modulo["nome"])

        ordens_atividades = set()
        for atividade in exigir_lista(bloco, "atividades"):
            exigir_texto(atividade, "nome")
            validar_ordem(atividade, ordens_atividades, atividade["nome"])
            if atividade.get("tipo") != "quiz":
                raise ValueError("As atividades de prática devem ser quizzes.")
            for questao in exigir_lista(atividade, "questoes"):
                try:
                    validar_questao(questao)
                except ValueError as erro:
                    raise ValueError(f'{atividade["nome"]}: {erro}') from erro
    return conteudo


def criar_questoes_db(dados_atividade, atividade_id):
    """Converte as questões do JSON para os registros do quiz."""
    questoes_db = []
    for questao in dados_atividade["questoes"]:
        conteudo = {
            campo: questao[campo]
            for campo in ("pergunta", "opcoes", "curiosidade", "imagem_url", "fonte", "fonte_url")
            if campo in questao
        }
        questoes_db.append(Questao(
            atividade_id=atividade_id,
            tipo_layout=questao["tipo"],
            conteudo=conteudo,
        ))
    return questoes_db


def sincronizar_questoes(session, atividade, dados_atividade):
    anteriores = session.exec(
        select(Questao)
        .where(Questao.atividade_id == atividade.id)
        .order_by(Questao.id)
    ).all()
    novas = criar_questoes_db(dados_atividade, atividade.id)

    for antiga, nova in zip(anteriores, novas):
        antiga.tipo_layout = nova.tipo_layout
        antiga.conteudo = nova.conteudo
    session.add_all(novas[len(anteriores):])
    for antiga in anteriores[len(novas):]:
        session.delete(antiga)


def sincronizar_conteudo_educacional():
    """Publica o currículo em uma transação, preservando usuários e progresso."""
    conteudo = carregar_conteudo_educacional()
    crud.criar_tabelas()

    with Session(crud.engine) as session, session.begin():
        for bloco in conteudo:
            dados_modulo = bloco["modulo"]
            ordem = dados_modulo["ordem"]
            modulo = session.exec(select(Modulo).where(Modulo.ordem == ordem)).one_or_none()
            if modulo is None:
                modulo = Modulo(ordem=ordem)
                session.add(modulo)
            modulo.nome = dados_modulo["nome"]
            modulo.descricao = dados_modulo["descricao"]
            modulo.imagem_capa = dados_modulo.get("imagem_capa")
            session.flush()

            trilha = session.exec(select(Trilha).where(
                Trilha.modulo_id == modulo.id, Trilha.ordem == 1, Trilha.professor_id.is_(None),
            )).one_or_none()
            if trilha is None:
                trilha = Trilha(modulo_id=modulo.id, ordem=1)
                session.add(trilha)
            trilha.nome = bloco["trilha"]
            session.flush()

            for dados_atividade in bloco["atividades"]:
                ordem = dados_atividade["ordem"]
                atividade = session.exec(select(Atividade).where(
                    Atividade.trilha_id == trilha.id, Atividade.ordem == ordem,
                )).one_or_none()
                if atividade is None:
                    atividade = Atividade(trilha_id=trilha.id, ordem=ordem, xp_recompensa=100, moedas_recompensa=25)
                    session.add(atividade)
                elif atividade.tipo != "quiz":
                    raise ValueError(f'A ordem {ordem} de "{trilha.nome}" já pertence a uma atividade de outro tipo.')
                atividade.nome = dados_atividade["nome"]
                atividade.tipo = dados_atividade["tipo"]
                session.flush()
                sincronizar_questoes(session, atividade, dados_atividade)

    print("Conteúdo de prática sincronizado.")


def semear_banco():
    sincronizar_conteudo_educacional()


def prever_conteudo():
    """Gera uma prévia legível da prática para revisão docente."""
    for bloco in carregar_conteudo_educacional():
        print(f'\n## {bloco["modulo"]["nome"]} · {bloco["trilha"]}')
        for atividade in bloco["atividades"]:
            print(f'\n### {atividade["ordem"]}. {atividade["nome"]}')
            for numero, questao in enumerate(atividade["questoes"], start=1):
                print(f'\n{numero}. {questao["pergunta"]}')
                for opcao in questao["opcoes"]:
                    print(f'   - {opcao["texto"]}')
                gabarito = next(opcao["texto"] for opcao in questao["opcoes"] if opcao["correta"])
                print(f'\n   **Gabarito** — {gabarito}')
                print(f'\n   **Resolução** — {questao["curiosidade"]}')


def executar_sementeira():
    parser = argparse.ArgumentParser(description="Publica ou apresenta o currículo de prática do Mentis.")
    acoes = parser.add_mutually_exclusive_group()
    acoes.add_argument("--atualizar-conteudo", action="store_true", help="Publica a versão atual do currículo.")
    acoes.add_argument("--prever-conteudo", action="store_true", help="Valida e exibe o currículo sem gravação.")
    argumentos = parser.parse_args()
    if argumentos.prever_conteudo:
        prever_conteudo()
    elif argumentos.atualizar_conteudo:
        sincronizar_conteudo_educacional()
    else:
        semear_banco()


if __name__ == "__main__":
    executar_sementeira()
