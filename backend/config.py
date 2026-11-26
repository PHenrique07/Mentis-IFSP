"""Configuração do Mentis compartilhada entre o servidor e a publicação."""

import os
import secrets
from pathlib import Path

from .caminhos import CAMINHO_ENV


def carregar_env():
    arquivo = Path(CAMINHO_ENV)
    if not arquivo.is_file():
        return

    for linha in arquivo.read_text(encoding="utf-8-sig").splitlines():
        linha = linha.strip()
        if linha and not linha.startswith("#") and "=" in linha:
            chave, valor = linha.split("=", 1)
            os.environ.setdefault(chave.strip(), valor.strip().strip('"').strip("'"))


def segredo_obrigatorio(nome):
    valor = os.environ.get(nome, "")
    if len(valor) < 32:
        raise RuntimeError(f"Defina {nome} com pelo menos 32 caracteres. Para uso local, rode python -m backend.config.")
    return valor


if __name__ == "__main__":
    try:
        with open(CAMINHO_ENV, "x", encoding="utf-8") as arquivo:
            for nome in ("MENTIS_JWT_SECRET", "MENTIS_PASSWORD_PEPPER", "MENTIS_REPORT_SECRET"):
                arquivo.write(f"{nome}={secrets.token_urlsafe(48)}\n")
    except FileExistsError:
        raise SystemExit("Já existe um .env. Confira as variáveis exigidas em .env.example.") from None
    print("Configuração local criada em .env.")
