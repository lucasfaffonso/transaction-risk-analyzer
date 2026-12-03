"""Registro de rotas e eventos: lista risco."""
from datetime import datetime
import model
import sqlite3


def registrar(app, socketio, presenter, contexto):
    """Registra os handlers deste domínio sem modificar o contrato público."""
    @socketio.on("listar_lista_risco")
    def listar_lista_risco_socket(filtros=None):
        admin = contexto.buscar_usuario_logado()

        if not admin or admin["tipo_usuario"] != "ADMIN":
            return

        filtros = filtros if isinstance(filtros, dict) else {}
        resultado = model.listar_riscos_paginados(filtros)
        resultado["itens"] = [contexto.item_risco_publico(item) for item in resultado["itens"]]
        resultado["requisicao"] = filtros.get("requisicao")
        contexto._view.emitir_evento("lista_risco_atualizada", resultado)

    @socketio.on("adicionar_lista_risco")
    def adicionar_lista_risco_socket(dados):
        admin = contexto.buscar_usuario_logado()

        if not admin:
            contexto._view.emitir_evento(
                "resultado_lista_risco",
                {
                    "sucesso": False,
                    "mensagem": "Usuário não autenticado.",
                },
            )

            return

        if admin["tipo_usuario"] != "ADMIN":
            contexto._view.emitir_evento(
                "resultado_lista_risco",
                {
                    "sucesso": False,
                    "mensagem": "Operação não permitida.",
                },
            )

            return

        limites = {
            "nome": contexto.MAX_NOME_COMPRADOR,
            "tipo_pessoa": 2,
            "documento": contexto.MAX_DOCUMENTO_COMPRADOR,
            "motivo": 500,
        }

        (
            payload_valido,
            campo_invalido,
        ) = contexto.validar_campos_texto_payload(
            dados,
            limites,
        )

        if not payload_valido:
            resposta = {
                "sucesso": False,
                "mensagem": "Dados da lista de risco inválidos " "ou muito longos.",
            }

            if campo_invalido:
                resposta["campo"] = f"risco_{campo_invalido}"

            contexto._view.emitir_evento(
                "resultado_lista_risco",
                resposta,
            )

            return

        nome = (dados.get("nome") or "").strip()

        tipo_pessoa = (dados.get("tipo_pessoa") or "").strip().upper()

        documento = (
            (dados.get("documento") or "")
            .strip()
            .replace(".", "")
            .replace("-", "")
            .replace("/", "")
        )

        motivo = (dados.get("motivo") or "").strip()

        if nome == "":
            contexto._view.emitir_evento(
                "resultado_lista_risco",
                {
                    "sucesso": False,
                    "campo": "risco_nome",
                    "mensagem": "Informe o nome.",
                },
            )

            return

        valido, resultado = contexto.validar_documento(
            documento,
            tipo_pessoa,
        )

        if not valido:
            contexto._view.emitir_evento(
                "resultado_lista_risco",
                {
                    "sucesso": False,
                    "campo": "risco_documento",
                    "mensagem": resultado,
                },
            )

            return

        documento = resultado

        if contexto.documento_na_lista_risco(documento):
            contexto._view.emitir_evento(
                "resultado_lista_risco",
                {
                    "sucesso": False,
                    "campo": "risco_documento",
                    "mensagem": "Este documento já está " "na lista de risco.",
                },
            )

            return

        if motivo == "":
            contexto._view.emitir_evento(
                "resultado_lista_risco",
                {
                    "sucesso": False,
                    "campo": "risco_motivo",
                    "mensagem": "Informe o motivo.",
                },
            )

            return

        try:
            model.adicionar_risco(
                nome=nome,
                tipo_pessoa=tipo_pessoa,
                documento=documento,
                motivo=motivo,
                data_adicao=datetime.now(contexto.FUSO_HORARIO).strftime("%d/%m/%Y %H:%M:%S"),
                admin_id=admin["usuario_id"],
            )

        except sqlite3.IntegrityError:
            contexto._view.emitir_evento(
                "resultado_lista_risco",
                {
                    "sucesso": False,
                    "campo": "risco_documento",
                    "mensagem": "Este documento já está " "na lista de risco.",
                },
            )

            return

        contexto._view.emitir_evento(
            "resultado_lista_risco",
            {
                "sucesso": True,
                "mensagem": "Documento adicionado " "à lista de risco.",
            },
        )

    @socketio.on("remover_lista_risco")
    def remover_lista_risco_socket(dados):
        admin = contexto.buscar_usuario_logado()

        if not admin:
            contexto._view.emitir_evento(
                "resultado_lista_risco",
                {
                    "sucesso": False,
                    "mensagem": "Usuário não autenticado.",
                },
            )

            return

        if admin["tipo_usuario"] != "ADMIN":
            contexto._view.emitir_evento(
                "resultado_lista_risco",
                {
                    "sucesso": False,
                    "mensagem": "Operação não permitida.",
                },
            )

            return

        risco_id = contexto.extrair_id_positivo_payload(
            dados,
            "risco_id",
        )

        if risco_id is None:
            contexto._view.emitir_evento(
                "resultado_lista_risco",
                {
                    "sucesso": False,
                    "mensagem": "Item da lista de risco inválido.",
                },
            )

            return

        if not contexto.buscar_item_risco_por_id(risco_id):
            contexto._view.emitir_evento(
                "resultado_lista_risco",
                {
                    "sucesso": False,
                    "mensagem": "Item não encontrado.",
                },
            )

            return

        if not model.remover_risco(risco_id, admin_id=admin["usuario_id"]):
            contexto._view.emitir_evento("resultado_lista_risco", {"sucesso": False, "mensagem": "Item não encontrado."})
            return

        contexto._view.emitir_evento(
            "resultado_lista_risco",
            {
                "sucesso": True,
                "mensagem": "Documento removido " "da lista de risco.",
            },
        )
