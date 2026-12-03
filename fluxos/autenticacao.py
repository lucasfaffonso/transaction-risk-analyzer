"""Registro de rotas e eventos: autenticacao."""
from flask import request


def registrar(app, socketio, presenter, contexto):
    """Registra os handlers deste domínio sem modificar o contrato público."""
    @socketio.on("login")
    def login_socket(dados):
        credenciais = contexto.extrair_credenciais_login(dados)

        if credenciais is None:
            contexto._view.emitir_evento(
                "resultado_login",
                {
                    "sucesso": False,
                    "mensagem": "Dados de login inválidos.",
                },
            )

            return

        email, senha = credenciais

        usuario, retry_after = contexto.autenticar_com_limite(
            email,
            senha,
        )

        if retry_after:
            contexto._view.emitir_evento(
                "resultado_login",
                {
                    "sucesso": False,
                    "mensagem": "Muitas tentativas de login. "
                    "Aguarde antes de tentar novamente.",
                    "retry_after": retry_after,
                },
            )

            return

        if not usuario:
            contexto._view.emitir_evento(
                "resultado_login",
                {
                    "sucesso": False,
                    "mensagem": "E-mail ou senha inválidos.",
                },
            )

            return

        if usuario["status"] != "ATIVA":
            contexto._view.emitir_evento(
                "resultado_login",
                {
                    "sucesso": False,
                    "mensagem": "Esta conta está inativa.",
                },
            )

            return

        token_sessao = contexto.criar_token_sessao_web(usuario["usuario_id"])
        contexto.vincular_conexao(request.sid, usuario["usuario_id"], token_sessao)

        contexto._view.emitir_evento(
            "resultado_login",
            {
                "sucesso": True,
                "usuario": contexto.usuario_publico(usuario),
                "token_sessao": token_sessao,
            },
        )

    @socketio.on("restaurar_sessao")
    def restaurar_sessao_socket(dados):
        contexto.limpar_conexao(request.sid)
        if not isinstance(
            dados,
            dict,
        ):
            contexto._view.emitir_evento(
                "resultado_restaurar_sessao",
                {
                    "sucesso": False,
                },
            )

            return

        token_sessao = dados.get("token_sessao")

        usuario = contexto.buscar_usuario_sessao_web(token_sessao)

        if not usuario:
            contexto._view.emitir_evento(
                "resultado_restaurar_sessao",
                {
                    "sucesso": False,
                },
            )

            return

        contexto.vincular_conexao(request.sid, usuario["usuario_id"], token_sessao)

        contexto._view.emitir_evento(
            "resultado_restaurar_sessao",
            {
                "sucesso": True,
                "usuario": contexto.usuario_publico(usuario),
            },
        )
