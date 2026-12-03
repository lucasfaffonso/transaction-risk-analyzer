"""Registro de rotas e eventos: lojista."""
import model


def registrar(app, socketio, presenter, contexto):
    """Registra os handlers deste domínio sem modificar o contrato público."""
    @socketio.on("verificar_pedido_id")
    def verificar_pedido_id_socket(dados):
        lojista = contexto.buscar_usuario_logado()

        if not lojista or lojista["tipo_usuario"] != "LOJISTA":
            contexto._view.emitir_evento(
                "resultado_verificacao_pedido",
                {
                    "sucesso": False,
                },
            )

            return

        if not isinstance(
            dados,
            dict,
        ):
            contexto._view.emitir_evento(
                "resultado_verificacao_pedido",
                {
                    "sucesso": False,
                    "mensagem": "Dados de verificação inválidos.",
                },
            )

            return

        pedido_id = dados.get(
            "pedido_id",
            "",
        )

        if pedido_id is None:
            pedido_id = ""

        if isinstance(
            pedido_id,
            bool,
        ) or not isinstance(
            pedido_id,
            (str, int),
        ):
            contexto._view.emitir_evento(
                "resultado_verificacao_pedido",
                {
                    "sucesso": False,
                    "mensagem": "O ID da transação deve ser "
                    "texto ou número inteiro.",
                },
            )

            return

        pedido_id = str(pedido_id).strip()

        if not pedido_id:
            contexto._view.emitir_evento(
                "resultado_verificacao_pedido",
                {
                    "sucesso": True,
                    "pedido_id": pedido_id,
                    "existe": False,
                    "transacao": None,
                },
            )

            return

        if len(pedido_id) > contexto.MAX_PEDIDO_ID:
            contexto._view.emitir_evento(
                "resultado_verificacao_pedido",
                {
                    "sucesso": False,
                    "mensagem": f"O ID da transação deve ter no máximo "
                    f"{contexto.MAX_PEDIDO_ID} caracteres.",
                },
            )

            return

        transacao = contexto.buscar_transacao_por_pedido(
            lojista["usuario_id"],
            pedido_id,
        )

        contexto._view.emitir_evento(
            "resultado_verificacao_pedido",
            {
                "sucesso": True,
                "pedido_id": pedido_id,
                "existe": transacao is not None,
                "mensagem": (
                    "Esta transação já foi analisada. "
                    "O resultado anterior foi reutilizado."
                    if transacao
                    else ""
                ),
                "transacao": (contexto.transacao_publica(transacao) if transacao else None),
            },
        )

    @socketio.on("analisar_transacao")
    def analisar_transacao_socket(dados):
        lojista = contexto.buscar_usuario_logado()

        if not lojista:
            contexto._view.emitir_evento(
                "resultado_analise",
                {
                    "sucesso": False,
                    "mensagem": "Usuário não autenticado.",
                },
            )

            return

        if lojista["tipo_usuario"] != "LOJISTA":
            contexto._view.emitir_evento(
                "resultado_analise",
                {
                    "sucesso": False,
                    "mensagem": "Operação não permitida.",
                },
            )

            return

        resultado = presenter.processar(
            lojista,
            dados,
            origem="WEB",
        )

        contexto._view.emitir_evento(
            "resultado_analise",
            resultado,
        )

        if resultado["sucesso"] and not resultado.get("duplicada"):
            contexto.atualizar_web_lojista(lojista["usuario_id"])

            contexto.atualizar_web_admin()

    @socketio.on("listar_minhas_transacoes")
    def listar_minhas_transacoes_socket(filtros=None):
        usuario = contexto.buscar_usuario_logado()
        if not usuario or usuario["tipo_usuario"] != "LOJISTA":
            return
        filtros = filtros if isinstance(filtros, dict) else {}
        resultado = model.listar_transacoes_paginadas(usuario["usuario_id"], filtros)
        itens = []
        for item in resultado["itens"]:
            dados = contexto.transacao_publica(item)
            itens.append(dados)
        resultado["itens"] = itens
        resultado["requisicao"] = filtros.get("requisicao")
        contexto._view.emitir_evento("lista_minhas_transacoes", resultado)
        contexto._view.emitir_evento("resumo_lojista", contexto.gerar_resumo_lojista(usuario["usuario_id"]))

    @socketio.on("obter_estatisticas_lojista")
    def obter_estatisticas_lojista_socket(filtros=None):
        lojista = contexto.buscar_usuario_logado()

        if not lojista or lojista["tipo_usuario"] != "LOJISTA":
            return

        filtros = filtros if isinstance(filtros, dict) else {}
        dados = model.estatisticas_dashboard(lojista["usuario_id"], filtros.get("periodo"))
        dados["requisicao"] = filtros.get("requisicao")
        contexto._view.emitir_evento("estatisticas_lojista", dados)
