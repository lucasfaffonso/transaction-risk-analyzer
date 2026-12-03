"""Registro de rotas e eventos: admin."""
from datetime import datetime
import model


def registrar(app, socketio, presenter, contexto):
    """Registra os handlers deste domínio sem modificar o contrato público."""
    @socketio.on("obter_resumo_admin")
    def obter_resumo_admin_socket():
        admin = contexto.buscar_usuario_logado()

        if not admin or admin["tipo_usuario"] != "ADMIN":
            return

        contexto._view.emitir_evento(
            "resumo_admin",
            contexto.gerar_resumo_admin(),
        )

    @socketio.on("obter_estatisticas_admin")
    def obter_estatisticas_admin_socket(filtros=None):
        admin = contexto.buscar_usuario_logado()

        if not admin or admin["tipo_usuario"] != "ADMIN":
            return

        filtros = filtros if isinstance(filtros, dict) else {}
        dados = model.estatisticas_dashboard(None, filtros.get("periodo"))
        dados["requisicao"] = filtros.get("requisicao")
        contexto._view.emitir_evento("estatisticas_admin", dados)

    @socketio.on("listar_transacoes_admin")
    def listar_transacoes_admin_socket(filtros=None):
        usuario = contexto.buscar_usuario_logado()
        if not usuario or usuario["tipo_usuario"] != "ADMIN":
            return
        filtros = filtros if isinstance(filtros, dict) else {}
        resultado = model.listar_transacoes_paginadas(None, filtros)
        itens = []
        for item in resultado["itens"]:
            dados = contexto.transacao_publica(item)
            dados["lojista_nome"] = item.get("lojista_nome") or "Lojista não encontrado"
            dados["lojista_email"] = item.get("lojista_email") or ""
            itens.append(dados)
        resultado["itens"] = itens
        resultado["requisicao"] = filtros.get("requisicao")
        contexto._view.emitir_evento("lista_transacoes_admin", resultado)
        contexto._view.emitir_evento("resumo_admin", contexto.gerar_resumo_admin())

    @socketio.on("exportar_transacoes_csv")
    def exportar_transacoes_csv_socket(filtros=None):
        usuario = contexto.buscar_usuario_logado()
        if not usuario or usuario["tipo_usuario"] not in ("ADMIN", "LOJISTA"):
            return {"sucesso": False, "mensagem": "Acesso não autorizado."}
        filtros = filtros if isinstance(filtros, dict) else {}
        filtros = {k: filtros.get(k) for k in ("busca", "risco", "status", "origem", "inicio", "fim", "ordem")}
        lojista_id = None if usuario["tipo_usuario"] == "ADMIN" else usuario["usuario_id"]
        try:
            return {"sucesso": True, **model.exportar_transacoes_csv(lojista_id, filtros)}
        except ValueError as erro:
            return {"sucesso": False, "mensagem": str(erro)}

    @socketio.on("listar_auditoria_admin")
    def listar_auditoria_admin_socket(filtros=None):
        admin = contexto.buscar_usuario_logado()
        if not admin or admin["tipo_usuario"] != "ADMIN":
            return
        filtros = filtros if isinstance(filtros, dict) else {}
        resultado = model.listar_auditoria_paginada(filtros)
        resultado["requisicao"] = filtros.get("requisicao")
        for item in resultado["itens"]:
            item["data_hora"] = datetime.fromisoformat(item["data_hora"]).strftime("%d/%m/%Y %H:%M:%S")
        contexto._view.emitir_evento("lista_auditoria_admin", resultado)

    @socketio.on("revisar_transacao")
    def revisar_transacao_socket(dados):
        admin = contexto.buscar_usuario_logado()

        if not admin:
            contexto._view.emitir_evento(
                "resultado_revisao",
                {
                    "sucesso": False,
                    "mensagem": "Usuário não autenticado.",
                },
            )

            return

        if admin["tipo_usuario"] != "ADMIN":
            contexto._view.emitir_evento(
                "resultado_revisao",
                {
                    "sucesso": False,
                    "mensagem": "Operação não permitida.",
                },
            )

            return

        (
            payload_valido,
            campo_invalido,
        ) = contexto.validar_campos_texto_payload(
            dados,
            {
                "decisao": 10,
                "justificativa": 500,
            },
        )

        if not payload_valido:
            resposta = {
                "sucesso": False,
                "mensagem": "Dados de revisão inválidos.",
            }

            if campo_invalido:
                resposta["campo"] = campo_invalido

            contexto._view.emitir_evento(
                "resultado_revisao",
                resposta,
            )

            return

        transacao_id = contexto.extrair_id_positivo_payload(
            dados,
            "transacao_id",
        )

        if transacao_id is None:
            contexto._view.emitir_evento(
                "resultado_revisao",
                {
                    "sucesso": False,
                    "mensagem": "Transação inválida.",
                },
            )

            return

        justificativa = (dados.get("justificativa") or "").strip()
        if len(justificativa) < 3:
            contexto._view.emitir_evento("resultado_revisao", {"sucesso": False, "mensagem": "Informe uma justificativa (3 a 500 caracteres)."})
            return

        decisao = (dados.get("decisao") or "").strip().upper()

        if decisao not in [
            "APROVAR",
            "BLOQUEAR",
        ]:
            contexto._view.emitir_evento(
                "resultado_revisao",
                {
                    "sucesso": False,
                    "mensagem": "Decisão inválida.",
                },
            )

            return

        transacao = contexto.buscar_transacao_por_id(transacao_id)

        if not transacao:
            contexto._view.emitir_evento(
                "resultado_revisao",
                {
                    "sucesso": False,
                    "mensagem": "Transação não encontrada.",
                },
            )

            return

        if transacao["status_automatico"] != "EM ANÁLISE":
            contexto._view.emitir_evento(
                "resultado_revisao",
                {
                    "sucesso": False,
                    "mensagem": "Esta transação não precisa " "de revisão manual.",
                },
            )

            return

        if decisao == "APROVAR":
            novo_status = "APROVADA"

            decisao_revisao = "APROVADA"

        else:
            novo_status = "BLOQUEADA"

            decisao_revisao = "BLOQUEADA"

        data_revisao = datetime.now(contexto.FUSO_HORARIO).strftime("%d/%m/%Y %H:%M:%S")

        revisada = model.atualizar_revisao_transacao(
            transacao_id=transacao_id,
            status=novo_status,
            decisao_revisao=decisao_revisao,
            data_revisao=data_revisao,
            admin_id=admin["usuario_id"],
            justificativa=justificativa,
        )

        if not revisada:
            contexto._view.emitir_evento(
                "resultado_revisao",
                {
                    "sucesso": False,
                    "mensagem": "Esta transação já foi revisada.",
                },
            )

            return

        contexto._view.emitir_evento(
            "resultado_revisao",
            {
                "sucesso": True,
                "mensagem": "Transação revisada com sucesso.",
            },
        )

        contexto.atualizar_web_lojista(transacao["lojista_id"])

        contexto.atualizar_web_admin()

    @socketio.on("listar_usuarios_admin")
    def listar_usuarios_admin_socket(filtros=None):
        admin = contexto.buscar_usuario_logado()

        if not admin:
            contexto._view.emitir_evento(
                "resultado_usuarios_admin",
                {
                    "sucesso": False,
                    "mensagem": "Usuário não autenticado.",
                },
            )

            return

        if admin["tipo_usuario"] != "ADMIN":
            contexto._view.emitir_evento(
                "resultado_usuarios_admin",
                {
                    "sucesso": False,
                    "mensagem": "Operação não permitida.",
                },
            )

            return

        filtros = filtros if isinstance(filtros, dict) else {}
        resultado = model.listar_lojistas_paginados(filtros)
        resultado["itens"] = [contexto.usuario_publico(item) for item in resultado["itens"]]
        resultado["requisicao"] = filtros.get("requisicao")
        contexto._view.emitir_evento("lista_usuarios_admin", resultado)

    @socketio.on("alterar_status_usuario")
    def alterar_status_usuario_socket(dados):
        admin = contexto.buscar_usuario_logado()

        if not admin:
            contexto._view.emitir_evento(
                "resultado_status_usuario",
                {
                    "sucesso": False,
                    "mensagem": "Usuário não autenticado.",
                },
            )

            return

        if admin["tipo_usuario"] != "ADMIN":
            contexto._view.emitir_evento(
                "resultado_status_usuario",
                {
                    "sucesso": False,
                    "mensagem": "Operação não permitida.",
                },
            )

            return

        payload_valido, _ = contexto.validar_campos_texto_payload(
            dados,
            {
                "status": 10,
            },
        )

        if not payload_valido:
            contexto._view.emitir_evento(
                "resultado_status_usuario",
                {
                    "sucesso": False,
                    "mensagem": "Dados para alterar o status " "são inválidos.",
                },
            )

            return

        usuario_id = contexto.extrair_id_positivo_payload(
            dados,
            "usuario_id",
        )

        if usuario_id is None:
            contexto._view.emitir_evento(
                "resultado_status_usuario",
                {
                    "sucesso": False,
                    "mensagem": "Usuário inválido.",
                },
            )

            return

        usuario = contexto.buscar_usuario_por_id(usuario_id)

        if not usuario:
            contexto._view.emitir_evento(
                "resultado_status_usuario",
                {
                    "sucesso": False,
                    "mensagem": "Usuário não encontrado.",
                },
            )

            return

        if usuario["tipo_usuario"] != "LOJISTA":
            contexto._view.emitir_evento(
                "resultado_status_usuario",
                {
                    "sucesso": False,
                    "mensagem": "Somente contas de lojistas " "podem ser alteradas.",
                },
            )

            return

        novo_status = (dados.get("status") or "").strip().upper()

        if novo_status not in [
            "ATIVA",
            "INATIVA",
        ]:
            contexto._view.emitir_evento(
                "resultado_status_usuario",
                {
                    "sucesso": False,
                    "mensagem": "Status inválido.",
                },
            )

            return

        model.atualizar_status_usuario(
            usuario_id,
            novo_status,
            admin_id=admin["usuario_id"],
        )

        if novo_status == "INATIVA":
            contexto.encerrar_sessoes_usuario(usuario_id)

            mensagem = "Conta desativada com sucesso."

        else:
            mensagem = "Conta ativada com sucesso."

        contexto._view.emitir_evento(
            "resultado_status_usuario",
            {
                "sucesso": True,
                "mensagem": mensagem,
            },
        )


        contexto._view.emitir_evento(
            "resumo_admin",
            contexto.gerar_resumo_admin(),
        )
