"""Persistência da lista de risco."""
from .conexao import conectar, linha_para_dict
from .auditoria import _registrar_auditoria


def documento_na_lista_risco(documento):
    with conectar() as conexao:
        linha = conexao.execute(
            """
            SELECT risco_id
            FROM lista_risco
            WHERE documento = ?
            """,
            (documento,),
        ).fetchone()

    return linha is not None


def buscar_item_risco_por_id(risco_id):
    with conectar() as conexao:
        linha = conexao.execute(
            """
            SELECT *
            FROM lista_risco
            WHERE risco_id = ?
            """,
            (risco_id,),
        ).fetchone()

    return linha_para_dict(linha)


def listar_riscos():
    with conectar() as conexao:
        linhas = conexao.execute("""
            SELECT *
            FROM lista_risco
            ORDER BY risco_id
            """).fetchall()

    return [dict(linha) for linha in linhas]


def adicionar_risco(nome, tipo_pessoa, documento, motivo, data_adicao, *, admin_id=None):
    with conectar() as conexao:
        cursor = conexao.execute(
            """
            INSERT INTO lista_risco (
                nome,
                tipo_pessoa,
                documento,
                motivo,
                data_adicao
            )
            VALUES (
                ?, ?, ?, ?, ?
            )
            """,
            (
                nome,
                tipo_pessoa,
                documento,
                motivo,
                data_adicao,
            ),
        )

        risco_id = cursor.lastrowid
        if admin_id is not None:
            _registrar_auditoria(conexao, admin_id, "ADICIONOU", "LISTA DE RISCO", risco_id)

    return buscar_item_risco_por_id(risco_id)


def remover_risco(risco_id, *, admin_id=None):
    with conectar() as conexao:
        cursor = conexao.execute(
            """
            DELETE FROM lista_risco
            WHERE risco_id = ?
            """,
            (risco_id,),
        )

        if cursor.rowcount and admin_id is not None:
            _registrar_auditoria(conexao, admin_id, "REMOVEU", "LISTA DE RISCO", risco_id)

    return cursor.rowcount > 0
