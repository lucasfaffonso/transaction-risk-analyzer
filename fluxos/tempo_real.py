"""Notificação dos painéis via Socket.IO."""



def atualizar_web_lojista(contexto, lojista_id):
    if contexto._socketio is None:
        return

    resumo = contexto.gerar_resumo_lojista(lojista_id)


    for sid, usuario_id in list(contexto.usuarios_conectados.items()):
        if usuario_id == lojista_id and contexto.usuario_conexao_valida(sid):
            contexto._view.emitir_para_socket(contexto._socketio, 
                "lista_minhas_transacoes",
                {"atualizar": True},
                to=sid,
            )

            contexto._view.emitir_para_socket(contexto._socketio, 
                "resumo_lojista",
                resumo,
                to=sid,
            )

            contexto._view.emitir_para_socket(contexto._socketio, 
                "estatisticas_lojista",
                {"atualizar": True},
                to=sid,
            )


def atualizar_web_admin(contexto):
    if contexto._socketio is None:
        return

    resumo = contexto.gerar_resumo_admin()


    for sid, usuario_id in list(contexto.usuarios_conectados.items()):
        usuario = contexto.usuario_conexao_valida(sid)

        if usuario and usuario["tipo_usuario"] == "ADMIN" and usuario["status"] == "ATIVA":
            contexto._view.emitir_para_socket(contexto._socketio, 
                "lista_transacoes_admin",
                {"atualizar": True},
                to=sid,
            )

            contexto._view.emitir_para_socket(contexto._socketio, 
                "resumo_admin",
                resumo,
                to=sid,
            )

            contexto._view.emitir_para_socket(contexto._socketio, 
                "estatisticas_admin",
                {"atualizar": True},
                to=sid,
            )
