"""Persistência de transações, motivos e revisões."""
from .conexao import conectar
from .auditoria import _registrar_auditoria


def buscar_motivos_transacao(transacao_id):
    with conectar() as conexao:
        linhas = conexao.execute(
            """
            SELECT
                motivo,
                pontos
            FROM motivos_transacao
            WHERE transacao_id = ?
            ORDER BY motivo_id
            """,
            (transacao_id,),
        ).fetchall()

    return [dict(linha) for linha in linhas]


def preparar_transacao(linha):
    if not linha:
        return None

    transacao = dict(linha)

    transacao["revisada"] = bool(transacao["revisada"])

    transacao["motivos_risco"] = buscar_motivos_transacao(transacao["transacao_id"])

    return transacao


def buscar_transacao_por_id(transacao_id):
    with conectar() as conexao:
        linha = conexao.execute(
            """
            SELECT *
            FROM transacoes
            WHERE transacao_id = ?
            """,
            (transacao_id,),
        ).fetchone()

    return preparar_transacao(linha)


def buscar_transacao_por_pedido(lojista_id, pedido_id):
    with conectar() as conexao:
        linha = conexao.execute(
            """
            SELECT *
            FROM transacoes
            WHERE lojista_id = ?
            AND pedido_id = ?
            """,
            (
                lojista_id,
                pedido_id,
            ),
        ).fetchone()

    return preparar_transacao(linha)


def _listar_transacoes_em_lote(lojista_id=None):
    filtro = "" if lojista_id is None else " WHERE t.lojista_id = ?"
    parametros = () if lojista_id is None else (lojista_id,)
    with conectar() as conexao:
        conexao.execute("BEGIN")
        linhas = conexao.execute(
            "SELECT t.* FROM transacoes t" + filtro + " ORDER BY t.transacao_id",
            parametros,
        ).fetchall()
        motivos = conexao.execute(
            "SELECT m.transacao_id, m.motivo, m.pontos "
            "FROM motivos_transacao m JOIN transacoes t "
            "ON t.transacao_id = m.transacao_id" + filtro + " ORDER BY m.motivo_id",
            parametros,
        ).fetchall()
    por_id = {}
    for motivo in motivos:
        por_id.setdefault(motivo["transacao_id"], []).append(
            {"motivo": motivo["motivo"], "pontos": motivo["pontos"]}
        )
    resultado = []
    for linha in linhas:
        transacao = dict(linha)
        transacao["revisada"] = bool(transacao["revisada"])
        transacao["motivos_risco"] = por_id.get(transacao["transacao_id"], [])
        resultado.append(transacao)
    return resultado


def listar_transacoes():
    return _listar_transacoes_em_lote()


def buscar_transacoes_por_lojista(lojista_id):
    return _listar_transacoes_em_lote(lojista_id)


def contar_transacoes_recentes(documento, inicio, fim):
    with conectar() as conexao:
        linha = conexao.execute(
            """
            SELECT COUNT(*) AS quantidade
            FROM transacoes
            WHERE comprador_documento = ?
            AND data_hora >= ?
            AND data_hora <= ?
            """,
            (
                documento,
                inicio.isoformat(),
                fim.isoformat(),
            ),
        ).fetchone()

    return linha["quantidade"]


def criar_transacao(dados):
    with conectar() as conexao:
        cursor = conexao.execute(
            """
            INSERT INTO transacoes (
                lojista_id,
                pedido_id,
                origem,
                comprador_nome,
                comprador_tipo_pessoa,
                comprador_documento,
                comprador_email,
                valor,
                forma_pagamento,
                pontuacao_risco,
                nivel_risco,
                status_automatico,
                status,
                revisada,
                decisao_revisao,
                data_revisao,
                data_hora
            )
            VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?, ?, ?
            )
            """,
            (
                dados["lojista_id"],
                dados.get("pedido_id"),
                dados["origem"],
                dados["comprador_nome"],
                dados["comprador_tipo_pessoa"],
                dados["comprador_documento"],
                dados["comprador_email"],
                dados["valor"],
                dados["forma_pagamento"],
                dados["pontuacao_risco"],
                dados["nivel_risco"],
                dados["status_automatico"],
                dados["status"],
                (1 if dados.get("revisada", False) else 0),
                dados.get("decisao_revisao"),
                dados.get("data_revisao"),
                dados["data_hora"],
            ),
        )

        transacao_id = cursor.lastrowid

        for motivo in dados.get("motivos_risco", []):
            conexao.execute(
                """
                INSERT INTO motivos_transacao (
                    transacao_id,
                    motivo,
                    pontos
                )
                VALUES (?, ?, ?)
                """,
                (
                    transacao_id,
                    motivo["motivo"],
                    motivo["pontos"],
                ),
            )

        _registrar_auditoria(conexao, dados["lojista_id"], "ENVIOU", "TRANSAÇÃO", transacao_id, dados["origem"])

    return buscar_transacao_por_id(transacao_id)


def atualizar_revisao_transacao(transacao_id, status, decisao_revisao, data_revisao, *, admin_id=None, justificativa=""):
    """
    Faz a revisão de forma atômica.

    Apenas uma revisão pode alterar a transação.
    """

    with conectar() as conexao:
        cursor = conexao.execute(
            """
            UPDATE transacoes
            SET
                status = ?,
                revisada = 1,
                decisao_revisao = ?,
                data_revisao = ?
            WHERE transacao_id = ?
            AND revisada = 0
            AND status_automatico = 'EM ANÁLISE'
            """,
            (
                status,
                decisao_revisao,
                data_revisao,
                transacao_id,
            ),
        )

        if cursor.rowcount and admin_id is not None:
            if not isinstance(justificativa, str) or not 3 <= len(justificativa.strip()) <= 500:
                raise ValueError("Justificativa inválida.")
            _registrar_auditoria(conexao, admin_id, "APROVOU" if status == "APROVADA" else "BLOQUEOU", "TRANSAÇÃO", transacao_id, justificativa.strip())

    return cursor.rowcount == 1
