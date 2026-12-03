"""Registro de rotas e eventos: sessoes."""
from datetime import datetime
from flask import request
import time


def registrar(app, socketio, presenter, contexto):
    """Registra os handlers deste domínio sem modificar o contrato público."""
    @socketio.on("verificar_sessao_web")
    def verificar_sessao_web_socket():
        return {"sucesso": bool(contexto.buscar_usuario_logado())}

    @socketio.on("listar_sessoes_web")
    def listar_sessoes_web_socket():
        usuario = contexto.buscar_usuario_logado()
        if not usuario:
            return {"sucesso": False}
        atual = contexto.sessoes_conectadas.get(request.sid)
        with contexto._conexao_sessoes_web() as conn:
            linhas = conn.execute("SELECT token_hash, expira_em FROM sessoes_web WHERE usuario_id = ? AND expira_em > ? ORDER BY expira_em DESC", (usuario["usuario_id"], time.time())).fetchall()
        return {"sucesso": True, "sessoes": [{"atual": l["token_hash"] == atual,
                "expira_em": datetime.fromtimestamp(l["expira_em"], contexto.FUSO_HORARIO).strftime("%d/%m/%Y %H:%M:%S")} for l in linhas]}

    @socketio.on("encerrar_outras_sessoes_web")
    def encerrar_outras_sessoes_web_socket():
        usuario = contexto.buscar_usuario_logado()
        if not usuario:
            return {"sucesso": False}
        atual = contexto.sessoes_conectadas.get(request.sid)
        with contexto._conexao_sessoes_web() as conn:
            cursor = conn.execute("DELETE FROM sessoes_web WHERE usuario_id = ? AND token_hash <> ?", (usuario["usuario_id"], atual))
            total = cursor.rowcount
        for sid, uid in list(contexto.usuarios_conectados.items()):
            if uid == usuario["usuario_id"] and contexto.sessoes_conectadas.get(sid) != atual:
                contexto.limpar_conexao(sid)
                contexto._view.emitir_para_socket(contexto._socketio, "sessao_encerrada", {}, to=sid)
        return {"sucesso": True, "total": total}

    @socketio.on("logout")
    def logout_socket(dados=None):
        # O cliente não escolhe qual token revogar: somente a sessão vinculada.
        token_hash = contexto.sessoes_conectadas.get(request.sid)
        if token_hash:
            with contexto._conexao_sessoes_web() as conn:
                conn.execute("DELETE FROM sessoes_web WHERE token_hash = ?", (token_hash,))
            for sid, hash_conectado in list(contexto.sessoes_conectadas.items()):
                if hash_conectado == token_hash:
                    contexto.limpar_conexao(sid)
                    if sid != request.sid:
                        contexto._view.emitir_para_socket(contexto._socketio, "sessao_encerrada", {}, to=sid)
        contexto.limpar_conexao(request.sid)
        contexto._view.emitir_evento("resultado_logout", {"sucesso": True})

    @socketio.on("disconnect")
    def desconectado():
        contexto.limpar_conexao(request.sid)
