"""Autenticação de credenciais e vínculo das conexões web."""
from flask import request
from werkzeug.security import check_password_hash
import time


def limpar_conexao(contexto, sid):
    contexto.usuarios_conectados.pop(sid, None)
    contexto.sessoes_conectadas.pop(sid, None)


def vincular_conexao(contexto, sid, usuario_id, token):
    contexto.sessoes_conectadas[sid] = contexto._hash_token_web(token)
    contexto.usuarios_conectados[sid] = usuario_id


def usuario_conexao_valida(contexto, sid):
    usuario_id = contexto.usuarios_conectados.get(sid)
    token_hash = contexto.sessoes_conectadas.get(sid)
    if usuario_id is None or not token_hash:
        contexto.limpar_conexao(sid)
        return None
    with contexto._conexao_sessoes_web() as conn:
        sessao = conn.execute("SELECT 1 FROM sessoes_web WHERE token_hash = ? AND usuario_id = ? AND expira_em > ?",
                             (token_hash, usuario_id, time.time())).fetchone()
    usuario = contexto.buscar_usuario_por_id(usuario_id) if sessao else None
    if not usuario or usuario["status"] != "ATIVA":
        contexto.limpar_conexao(sid)
        return None
    return usuario


def buscar_usuario_logado(contexto):
    estava_logado = request.sid in contexto.usuarios_conectados
    usuario = contexto.usuario_conexao_valida(request.sid)
    if not usuario and estava_logado:
        contexto._view.emitir_evento("sessao_encerrada", {})
    return usuario


def autenticar_com_limite(
    contexto,
    email,
    senha,
):
    chave, retry_after = contexto.limitador_login.iniciar(
        request.remote_addr,
        email,
    )

    if retry_after:
        return (
            None,
            retry_after,
        )

    try:
        usuario = contexto.buscar_usuario_por_email(email)

        senha_correta = bool(
            usuario
            and check_password_hash(
                usuario["senha_hash"],
                senha,
            )
        )

    except Exception:
        contexto.limitador_login.finalizar(chave)

        raise

    contexto.limitador_login.finalizar(
        chave,
        falhou=not senha_correta,
    )

    return (
        usuario if senha_correta else None,
        0,
    )
