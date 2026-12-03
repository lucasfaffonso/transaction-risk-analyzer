"""Criação do esquema e migrações SQLite."""
from datetime import datetime
from werkzeug.security import generate_password_hash
from .conexao import conectar, FUSO_HORARIO


def _hash_senha_admin_inicial(senha):
    if not isinstance(senha, str) or len(senha) < 12:
        raise RuntimeError(
            "Configure ADMIN_INITIAL_PASSWORD "
            "com pelo menos 12 caracteres "
            "para criar ou proteger a conta administrativa."
        )

    return generate_password_hash(senha)


def inicializar_banco(senha_admin_inicial=None):
    with conectar() as conexao:

        conexao.execute("PRAGMA journal_mode = WAL")
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS logs_auditoria (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                data_hora TEXT NOT NULL,
                usuario_id INTEGER NOT NULL,
                acao TEXT NOT NULL,
                entidade TEXT NOT NULL,
                registro_id INTEGER NOT NULL,
                detalhe TEXT NOT NULL DEFAULT ''
            )
        """)

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS app_migrations (
                migration_id TEXT PRIMARY KEY,
                applied_at TEXT NOT NULL
            )
            """)

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                usuario_id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                tipo_pessoa TEXT,
                documento TEXT UNIQUE,
                email TEXT NOT NULL UNIQUE,
                telefone TEXT,
                senha_hash TEXT NOT NULL,
                data_criacao TEXT NOT NULL,
                status TEXT NOT NULL,
                tipo_usuario TEXT NOT NULL
            )
            """)

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS lista_risco (
                risco_id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                tipo_pessoa TEXT NOT NULL,
                documento TEXT NOT NULL UNIQUE,
                motivo TEXT NOT NULL,
                data_adicao TEXT NOT NULL
            )
            """)

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS transacoes (
                transacao_id INTEGER PRIMARY KEY AUTOINCREMENT,
                lojista_id INTEGER NOT NULL,
                pedido_id TEXT,
                origem TEXT NOT NULL,
                comprador_nome TEXT NOT NULL,
                comprador_tipo_pessoa TEXT NOT NULL,
                comprador_documento TEXT NOT NULL,
                comprador_email TEXT NOT NULL,
                valor REAL NOT NULL,
                forma_pagamento TEXT NOT NULL,
                pontuacao_risco INTEGER NOT NULL,
                nivel_risco TEXT NOT NULL,
                status_automatico TEXT NOT NULL,
                status TEXT NOT NULL,
                revisada INTEGER NOT NULL DEFAULT 0,
                decisao_revisao TEXT,
                data_revisao TEXT,
                data_hora TEXT NOT NULL,

                FOREIGN KEY (lojista_id)
                    REFERENCES usuarios(usuario_id)
            )
            """)

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS motivos_transacao (
                motivo_id INTEGER PRIMARY KEY AUTOINCREMENT,
                transacao_id INTEGER NOT NULL,
                motivo TEXT NOT NULL,
                pontos INTEGER NOT NULL,

                FOREIGN KEY (transacao_id)
                    REFERENCES transacoes(transacao_id)
                    ON DELETE CASCADE
            )
            """)

        # -------------------------------------------------
        # MIGRAÇÃO: pedido_id
        # -------------------------------------------------

        colunas_transacoes = {
            linha["name"]
            for linha in conexao.execute("PRAGMA table_info(transacoes)").fetchall()
        }

        if "pedido_id" not in colunas_transacoes:
            conexao.execute("""
                ALTER TABLE transacoes
                ADD COLUMN pedido_id TEXT
                """)

        # -------------------------------------------------
        # ÍNDICES
        # -------------------------------------------------

        conexao.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_transacao_pedido_lojista
            ON transacoes (
                lojista_id,
                pedido_id
            )
            WHERE pedido_id IS NOT NULL
            AND pedido_id <> ''
            """)

        conexao.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_usuario_email
            ON usuarios(email)
            """)

        conexao.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_usuario_documento
            ON usuarios(documento)
            """)

        conexao.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_transacao_lojista
            ON transacoes(lojista_id)
            """)

        conexao.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_transacao_documento
            ON transacoes(
                comprador_documento
            )
            """)

        conexao.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_transacao_data
            ON transacoes(data_hora)
            """)

        conexao.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_lista_risco_documento
            ON lista_risco(documento)
            """)

        # Índices para paginação por lojista, regras de frequência e motivos.
        conexao.execute("CREATE INDEX IF NOT EXISTS idx_transacao_lojista_data ON transacoes(lojista_id, data_hora DESC, transacao_id DESC)")
        conexao.execute("CREATE INDEX IF NOT EXISTS idx_motivos_transacao_id ON motivos_transacao(transacao_id)")
        conexao.execute("CREATE INDEX IF NOT EXISTS idx_transacao_documento_data ON transacoes(comprador_documento, data_hora)")

        # -------------------------------------------------
        # ADMINISTRADOR
        # -------------------------------------------------

        admin = conexao.execute(
            """
            SELECT usuario_id
            FROM usuarios
            WHERE email = ?
            """,
            ("admin@risk.com",),
        ).fetchone()

        migracao_admin_aplicada = conexao.execute(
            """
                SELECT 1
                FROM app_migrations
                WHERE migration_id = ?
                """,
            ("admin-initial-password-v1",),
        ).fetchone()

        if not admin or not migracao_admin_aplicada:
            senha_hash = _hash_senha_admin_inicial(senha_admin_inicial)

            if admin:
                conexao.execute(
                    """
                    UPDATE usuarios
                    SET senha_hash = ?
                    WHERE usuario_id = ?
                    """,
                    (
                        senha_hash,
                        admin["usuario_id"],
                    ),
                )

            else:
                conexao.execute(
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
                        "Administrador",
                        None,
                        None,
                        "admin@risk.com",
                        None,
                        senha_hash,
                        datetime.now(FUSO_HORARIO).strftime("%d/%m/%Y"),
                        "ATIVA",
                        "ADMIN",
                    ),
                )

            if not migracao_admin_aplicada:
                conexao.execute(
                    """
                    INSERT INTO app_migrations (
                        migration_id,
                        applied_at
                    )
                    VALUES (?, ?)
                    """,
                    (
                        "admin-initial-password-v1",
                        datetime.now(FUSO_HORARIO).isoformat(),
                    ),
                )
