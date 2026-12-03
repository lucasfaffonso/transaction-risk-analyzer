"""Registro de rotas e eventos: cadastro."""
from datetime import datetime
from flask import request
from werkzeug.security import generate_password_hash
import model
import sqlite3


def registrar(app, socketio, presenter, contexto):
    """Registra os handlers deste domínio sem modificar o contrato público."""
    @socketio.on("verificar_campo_cadastro")
    def verificar_campo_cadastro(dados):
        if not isinstance(
            dados,
            dict,
        ):
            contexto._view.emitir_evento(
                "resultado_verificacao_cadastro",
                {
                    "campo": "",
                    "disponivel": False,
                    "mensagem": "Dados de verificação inválidos.",
                },
            )

            return

        campo = dados.get("campo")

        if not isinstance(
            campo,
            str,
        ) or campo not in {
            "documento",
            "email",
        }:
            contexto._view.emitir_evento(
                "resultado_verificacao_cadastro",
                {
                    "campo": "",
                    "disponivel": False,
                    "mensagem": "Campo de verificação inválido.",
                },
            )

            return

        valor = dados.get("valor")

        limite = (
            contexto.MAX_DOCUMENTO_COMPRADOR if campo == "documento" else contexto.MAX_EMAIL_COMPRADOR
        )

        if (
            not isinstance(
                valor,
                str,
            )
            or len(valor) > limite
        ):
            contexto._view.emitir_evento(
                "resultado_verificacao_cadastro",
                {
                    "campo": f"cadastro_{campo}",
                    "disponivel": False,
                    "mensagem": "Valor inválido ou muito longo.",
                },
            )

            return

        valor = valor.strip()

        if campo == "documento":
            valor = valor.replace(".", "").replace("-", "").replace("/", "")

            tipo_pessoa = "PF" if len(valor) <= 11 else "PJ"

            valido, mensagem = contexto.validar_documento(
                valor,
                tipo_pessoa,
            )

            if not valido:
                contexto._view.emitir_evento(
                    "resultado_verificacao_cadastro",
                    {
                        "campo": "cadastro_documento",
                        "disponivel": False,
                        "mensagem": mensagem,
                    },
                )

                return

            if contexto.buscar_usuario_por_documento(valor):
                contexto._view.emitir_evento(
                    "resultado_verificacao_cadastro",
                    {
                        "campo": "cadastro_documento",
                        "disponivel": False,
                        "mensagem": "Documento já cadastrado.",
                    },
                )

                return

        if campo == "email":
            valido, resultado = contexto.validar_email(valor)

            if not valido:
                contexto._view.emitir_evento(
                    "resultado_verificacao_cadastro",
                    {
                        "campo": "cadastro_email",
                        "disponivel": False,
                        "mensagem": resultado,
                    },
                )

                return

            valor = resultado

            if contexto.buscar_usuario_por_email(valor):
                contexto._view.emitir_evento(
                    "resultado_verificacao_cadastro",
                    {
                        "campo": "cadastro_email",
                        "disponivel": False,
                        "mensagem": "E-mail já cadastrado.",
                    },
                )

                return

        contexto._view.emitir_evento(
            "resultado_verificacao_cadastro",
            {
                "campo": "cadastro_" + campo,
                "disponivel": True,
            },
        )

    @socketio.on("cadastrar_usuario")
    def cadastrar_usuario_socket(dados):
        limites = {
            "nome": contexto.MAX_NOME_COMPRADOR,
            "tipo_pessoa": 2,
            "documento": contexto.MAX_DOCUMENTO_COMPRADOR,
            "email": contexto.MAX_EMAIL_COMPRADOR,
            "telefone": 20,
            "senha": contexto.MAX_SENHA_LOGIN,
        }

        (
            payload_valido,
            campo_invalido,
        ) = contexto.validar_campos_texto_payload(
            dados,
            limites,
        )

        if not payload_valido:
            campo_ui = f"cadastro_{campo_invalido}" if campo_invalido else None

            resposta = {
                "sucesso": False,
                "mensagem": "Dados de cadastro inválidos " "ou muito longos.",
            }

            if campo_ui:
                resposta["campo"] = campo_ui

            contexto._view.emitir_evento(
                "resultado_cadastro",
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

        email = (dados.get("email") or "").strip().lower()

        telefone = (
            (dados.get("telefone") or "")
            .strip()
            .replace("(", "")
            .replace(")", "")
            .replace("-", "")
            .replace(" ", "")
        )

        senha = dados.get("senha") or ""

        if nome == "":
            contexto._view.emitir_evento(
                "resultado_cadastro",
                {
                    "sucesso": False,
                    "campo": "cadastro_nome",
                    "mensagem": "Informe seu nome.",
                },
            )

            return

        valido, resultado = contexto.validar_documento(
            documento,
            tipo_pessoa,
        )

        if not valido:
            contexto._view.emitir_evento(
                "resultado_cadastro",
                {
                    "sucesso": False,
                    "campo": "cadastro_documento",
                    "mensagem": resultado,
                },
            )

            return

        documento = resultado

        if contexto.buscar_usuario_por_documento(documento):
            contexto._view.emitir_evento(
                "resultado_cadastro",
                {
                    "sucesso": False,
                    "campo": "cadastro_documento",
                    "mensagem": "Documento já cadastrado.",
                },
            )

            return

        valido, resultado = contexto.validar_email(email)

        if not valido:
            contexto._view.emitir_evento(
                "resultado_cadastro",
                {
                    "sucesso": False,
                    "campo": "cadastro_email",
                    "mensagem": resultado,
                },
            )

            return

        email = resultado

        if contexto.buscar_usuario_por_email(email):
            contexto._view.emitir_evento(
                "resultado_cadastro",
                {
                    "sucesso": False,
                    "campo": "cadastro_email",
                    "mensagem": "E-mail já cadastrado.",
                },
            )

            return

        valido, resultado = contexto.validar_telefone(telefone)

        if not valido:
            contexto._view.emitir_evento(
                "resultado_cadastro",
                {
                    "sucesso": False,
                    "campo": "cadastro_telefone",
                    "mensagem": resultado,
                },
            )

            return

        telefone = resultado

        if len(senha) < contexto.MIN_SENHA_CADASTRO:
            contexto._view.emitir_evento(
                "resultado_cadastro",
                {
                    "sucesso": False,
                    "campo": "cadastro_senha",
                    "mensagem": f"A senha deve ter pelo menos "
                    f"{contexto.MIN_SENHA_CADASTRO} caracteres.",
                },
            )

            return

        try:
            novo_usuario = model.criar_usuario(
                nome=nome,
                tipo_pessoa=tipo_pessoa,
                documento=documento,
                email=email,
                telefone=telefone,
                senha_hash=generate_password_hash(senha),
                data_criacao=datetime.now(contexto.FUSO_HORARIO).strftime("%d/%m/%Y"),
                status="ATIVA",
                tipo_usuario="LOJISTA",
            )

        except sqlite3.IntegrityError:
            contexto._view.emitir_evento(
                "resultado_cadastro",
                {
                    "sucesso": False,
                    "mensagem": "E-mail ou documento " "já cadastrado.",
                },
            )

            return

        token_sessao = contexto.criar_token_sessao_web(novo_usuario["usuario_id"])
        contexto.vincular_conexao(request.sid, novo_usuario["usuario_id"], token_sessao)

        contexto._view.emitir_evento(
            "resultado_cadastro",
            {
                "sucesso": True,
                "mensagem": "Conta criada com sucesso!",
                "usuario": contexto.usuario_publico(novo_usuario),
                "token_sessao": token_sessao,
            },
        )
