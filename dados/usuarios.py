"""Persistência e consultas de usuários."""
from .conexao import conectar, linha_para_dict
from .auditoria import _registrar_auditoria


def buscar_usuario_por_id(usuario_id):
    with conectar() as conexao:
        linha = conexao.execute(
            """
            SELECT *
            FROM usuarios
            WHERE usuario_id = ?
            """,
            (usuario_id,),
        ).fetchone()

    return linha_para_dict(linha)


def buscar_usuario_por_email(email):
    with conectar() as conexao:
        linha = conexao.execute(
            """
            SELECT *
            FROM usuarios
            WHERE email = ?
            """,
            (email,),
        ).fetchone()

    return linha_para_dict(linha)


def buscar_usuario_por_documento(documento):
    with conectar() as conexao:
        linha = conexao.execute(
            """
            SELECT *
            FROM usuarios
            WHERE documento = ?
            """,
            (documento,),
        ).fetchone()

    return linha_para_dict(linha)


def listar_lojistas():
    with conectar() as conexao:
        linhas = conexao.execute("""
            SELECT *
            FROM usuarios
            WHERE tipo_usuario = 'LOJISTA'
            ORDER BY usuario_id
            """).fetchall()

    return [dict(linha) for linha in linhas]


def criar_usuario(
    nome,
    tipo_pessoa,
    documento,
    email,
    telefone,
    senha_hash,
    data_criacao,
    status="ATIVA",
    tipo_usuario="LOJISTA",
):
    with conectar() as conexao:
        cursor = conexao.execute(
            """
            INSERT INTO usuarios (
                nome,
                tipo_pessoa,
                documento,
                email,
                telefone,
                senha_hash,
                data_criacao,
                status,
                tipo_usuario
            )
            VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
            """,
            (
                nome,
                tipo_pessoa,
                documento,
                email,
                telefone,
                senha_hash,
                data_criacao,
                status,
                tipo_usuario,
            ),
        )

        usuario_id = cursor.lastrowid

    return buscar_usuario_por_id(usuario_id)


def atualizar_status_usuario(usuario_id, status, *, admin_id=None):
    with conectar() as conexao:
        cursor = conexao.execute(
            """
            UPDATE usuarios
            SET status = ?
            WHERE usuario_id = ?
            """,
            (
                status,
                usuario_id,
            ),
        )

        if cursor.rowcount and admin_id is not None:
            _registrar_auditoria(conexao, admin_id, "ALTEROU STATUS", "USUÁRIO", usuario_id, status)

    return cursor.rowcount > 0
