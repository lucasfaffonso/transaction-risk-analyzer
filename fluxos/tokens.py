"""Criação, validação e revogação de tokens web e API."""
from contextlib import closing
from contextlib import contextmanager
from flask import request
import hashlib
import model
import secrets
import time


@contextmanager
def _conexao_sessoes_web():
    with closing(model.conectar()) as conn:
        with conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS sessoes_web (
                token_hash TEXT PRIMARY KEY,
                usuario_id INTEGER NOT NULL REFERENCES usuarios(usuario_id) ON DELETE CASCADE,
                expira_em REAL NOT NULL
            )""")
            yield conn


def _hash_token_web(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def revogar_token_sessao_web(contexto, token):
    if not isinstance(token, str) or not token or len(token) > 200:
        return
    with contexto._conexao_sessoes_web() as conn:
        conn.execute("DELETE FROM sessoes_web WHERE token_hash = ?", (contexto._hash_token_web(token),))


def criar_token_sessao_web(contexto, usuario_id):
    token = secrets.token_urlsafe(32)
    agora = time.time()
    with contexto._conexao_sessoes_web() as conn:
        conn.execute("DELETE FROM sessoes_web WHERE expira_em <= ?", (agora,))
        conn.execute("INSERT INTO sessoes_web VALUES (?, ?, ?)",
                     (contexto._hash_token_web(token), usuario_id, agora + contexto.SESSAO_WEB_HORAS * 3600))
    return token


def buscar_usuario_sessao_web(contexto, token):
    if not isinstance(token, str) or not token or len(token) > 200:
        return None
    with contexto._conexao_sessoes_web() as conn:
        sessao = conn.execute("SELECT usuario_id, expira_em FROM sessoes_web WHERE token_hash = ?",
                              (contexto._hash_token_web(token),)).fetchone()
    if not sessao:
        return None
    if time.time() >= sessao["expira_em"]:
        contexto.revogar_token_sessao_web(token)
        return None
    usuario = contexto.buscar_usuario_por_id(sessao["usuario_id"])
    if not usuario or usuario["status"] != "ATIVA":
        contexto.revogar_token_sessao_web(token)
        return None
    return usuario


def criar_token_api(contexto, usuario_id):
    token = secrets.token_urlsafe(32)

    contexto.tokens_api[token] = {
        "usuario_id": usuario_id,
        "expira_em": (time.time() + contexto.TOKEN_API_HORAS * 60 * 60),
    }

    return token


def obter_token_api():
    autorizacao = request.headers.get(
        "Authorization",
        "",
    )

    if not autorizacao.startswith("Bearer "):
        return None

    return autorizacao[7:].strip()


def buscar_usuario_api(contexto):
    token = contexto.obter_token_api()

    if not token:
        return None

    sessao = contexto.tokens_api.get(token)

    if not sessao:
        return None

    if time.time() >= sessao["expira_em"]:
        contexto.tokens_api.pop(
            token,
            None,
        )

        return None

    usuario = contexto.buscar_usuario_por_id(sessao["usuario_id"])

    if not usuario:
        contexto.tokens_api.pop(
            token,
            None,
        )

        return None

    if usuario["status"] != "ATIVA":
        contexto.tokens_api.pop(
            token,
            None,
        )

        return None

    return usuario


def encerrar_sessoes_usuario(contexto, usuario_id):
    sessoes = [
        sid
        for sid, id_conectado in list(contexto.usuarios_conectados.items())
        if id_conectado == usuario_id
    ]

    for sid in sessoes:
        contexto.limpar_conexao(sid)

    tokens = []

    for token, sessao in list(contexto.tokens_api.items()):
        if sessao.get("usuario_id") == usuario_id:
            tokens.append(token)

    for token in tokens:
        contexto.tokens_api.pop(
            token,
            None,
        )

    with contexto._conexao_sessoes_web() as conn:
        conn.execute("DELETE FROM sessoes_web WHERE usuario_id = ?", (usuario_id,))
