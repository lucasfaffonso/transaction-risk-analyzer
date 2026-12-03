"""Registro e consulta de eventos de auditoria."""
from datetime import datetime
from .conexao import FUSO_HORARIO
from .paginacao import _listar_pagina_admin


def _registrar_auditoria(conexao, usuario_id, acao, entidade, registro_id, detalhe=""):
    conexao.execute("""INSERT INTO logs_auditoria
        (data_hora, usuario_id, acao, entidade, registro_id, detalhe)
        VALUES (?, ?, ?, ?, ?, ?)""",
        (datetime.now(FUSO_HORARIO).isoformat(timespec="seconds"), usuario_id,
         acao, entidade, registro_id, detalhe))


def listar_auditoria_paginada(filtros=None):
    return _listar_pagina_admin(filtros, " FROM (SELECT a.*, u.nome AS responsavel FROM logs_auditoria a LEFT JOIN usuarios u ON u.usuario_id = a.usuario_id)", "log_id DESC")
