"""Conexões SQLite e conversão de registros."""
import os
import sqlite3
from zoneinfo import ZoneInfo

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANCO_PADRAO = os.path.join(BASE_DIR, "transaction_risk.db")
FUSO_HORARIO = ZoneInfo("America/Sao_Paulo")


def conectar():
    # Mantém a configuração pública model.BANCO (inclusive nos testes).
    from model import BANCO

    conexao = sqlite3.connect(BANCO, timeout=10)

    conexao.row_factory = sqlite3.Row

    conexao.execute("PRAGMA foreign_keys = ON")

    return conexao


def testar_conexao():
    try:
        with conectar() as conexao:
            conexao.execute("SELECT 1")

        return True

    except sqlite3.Error:
        return False


def linha_para_dict(linha):
    if not linha:
        return None

    return dict(linha)
