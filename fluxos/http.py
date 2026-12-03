"""Registro de rotas e eventos: http."""
from flask import request


def registrar(app, socketio, presenter, contexto):
    """Registra os handlers deste domínio sem modificar o contrato público."""
    @app.route("/")
    def index():
        return contexto._view.renderizar_template("index.html")

    @app.get("/api/v1/health")
    def api_health():
        dados, codigo = presenter.verificar_saude()
        return contexto._view.resposta_json(dados), codigo

    @app.post("/api/v1/login")
    def api_login():
        credenciais = contexto.extrair_credenciais_login(request.get_json(silent=True))

        if credenciais is None:
            return (
                contexto._view.resposta_json(
                    {
                        "sucesso": False,
                        "mensagem": "Dados de login inválidos.",
                    }
                ),
                400,
            )

        email, senha = credenciais

        usuario, retry_after = contexto.autenticar_com_limite(
            email,
            senha,
        )

        if retry_after:
            resposta = contexto._view.resposta_json(
                {
                    "sucesso": False,
                    "mensagem": "Muitas tentativas de login. "
                    "Aguarde antes de tentar novamente.",
                }
            )

            resposta.headers["Retry-After"] = str(retry_after)

            return (
                resposta,
                429,
            )

        if not usuario:
            return (
                contexto._view.resposta_json(
                    {
                        "sucesso": False,
                        "mensagem": "E-mail ou senha inválidos.",
                    }
                ),
                401,
            )

        if usuario["status"] != "ATIVA":
            return (
                contexto._view.resposta_json(
                    {
                        "sucesso": False,
                        "mensagem": "Esta conta está inativa.",
                    }
                ),
                403,
            )

        if usuario["tipo_usuario"] != "LOJISTA":
            return (
                contexto._view.resposta_json(
                    {
                        "sucesso": False,
                        "mensagem": "A API externa está disponível "
                        "apenas para lojistas.",
                    }
                ),
                403,
            )

        token = contexto.criar_token_api(usuario["usuario_id"])

        return contexto._view.resposta_json(
            {
                "sucesso": True,
                "token": token,
                "expira_em_horas": contexto.TOKEN_API_HORAS,
                "usuario": contexto.usuario_publico(usuario),
            }
        )

    @app.post("/api/v1/logout")
    def api_logout():
        token = contexto.obter_token_api()

        if token:
            contexto.tokens_api.pop(
                token,
                None,
            )

        return contexto._view.resposta_json(
            {
                "sucesso": True,
                "mensagem": "Logout realizado com sucesso.",
            }
        )

    @app.post("/api/v1/transacoes/analisar")
    def api_analisar_transacao():
        lojista = contexto.buscar_usuario_api()

        if not lojista:
            return (
                contexto._view.resposta_json(
                    {
                        "sucesso": False,
                        "mensagem": "Token inválido, expirado " "ou não informado.",
                    }
                ),
                401,
            )

        if lojista["tipo_usuario"] != "LOJISTA":
            return (
                contexto._view.resposta_json(
                    {
                        "sucesso": False,
                        "mensagem": "Operação não permitida.",
                    }
                ),
                403,
            )

        resultado = presenter.processar(
            lojista,
            request.get_json(silent=True),
            origem="API",
        )

        if not resultado["sucesso"]:
            return contexto._view.resposta_json(resultado), 400

        if resultado.get("duplicada"):
            return contexto._view.resposta_json(resultado), 200

        contexto.atualizar_web_lojista(lojista["usuario_id"])

        contexto.atualizar_web_admin()

        return contexto._view.resposta_json(resultado), 201

    @app.get("/api/v1/transacoes")
    def api_listar_transacoes():
        lojista = contexto.buscar_usuario_api()

        if not lojista:
            return (
                contexto._view.resposta_json(
                    {
                        "sucesso": False,
                        "mensagem": "Token inválido, expirado " "ou não informado.",
                    }
                ),
                401,
            )

        if lojista["tipo_usuario"] != "LOJISTA":
            return contexto._view.resposta_json({"sucesso": False, "mensagem": "Operação não permitida."}), 403

        return contexto._view.resposta_json(
            {
                "sucesso": True,
                "transacoes": presenter.consultar_transacoes(lojista["usuario_id"]),
            }
        )
