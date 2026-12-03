"""Validação, análise e persistência de uma transação."""
from datetime import datetime
import model
import sqlite3


def processar_transacao(
    contexto,
    lojista,
    dados,
    origem="WEB",
):
    dados, erro = contexto.validar_payload_transacao(dados)

    if erro:
        return erro

    comprador_nome = dados["comprador_nome"]

    comprador_tipo_pessoa = dados["comprador_tipo_pessoa"]

    comprador_documento = dados["comprador_documento"]

    comprador_email = dados["comprador_email"]

    forma_pagamento = dados["forma_pagamento"]

    pedido_id = dados["pedido_id"]

    valor = dados["valor"]

    transacao_existente = contexto.buscar_transacao_por_pedido(
        lojista["usuario_id"],
        pedido_id,
    )

    if transacao_existente:
        return {
            "sucesso": True,
            "duplicada": True,
            "mensagem": "Esta transação já foi analisada. "
            "O resultado anterior foi reutilizado.",
            "transacao": contexto.transacao_publica(transacao_existente),
        }

    if comprador_nome == "":
        return {
            "sucesso": False,
            "campo": "comprador_nome",
            "mensagem": "Informe o nome do responsável.",
        }

    valido, resultado = contexto.validar_documento(
        comprador_documento,
        comprador_tipo_pessoa,
    )

    if not valido:
        return {
            "sucesso": False,
            "campo": "comprador_documento",
            "mensagem": resultado,
        }

    comprador_documento = resultado

    valido, resultado = contexto.validar_email(comprador_email)

    if not valido:
        return {
            "sucesso": False,
            "campo": "comprador_email",
            "mensagem": resultado,
        }

    comprador_email = resultado

    if forma_pagamento not in [
        "CARTAO",
        "PIX",
        "BOLETO",
    ]:
        return {
            "sucesso": False,
            "mensagem": "Forma de pagamento inválida.",
        }

    data_hora = datetime.now(contexto.FUSO_HORARIO)

    (
        pontuacao,
        nivel,
        status,
        motivos,
    ) = contexto.analisar_risco(
        comprador_documento,
        valor,
        data_hora,
    )

    dados_transacao = {
        "lojista_id": lojista["usuario_id"],
        "pedido_id": pedido_id,
        "origem": origem,
        "comprador_nome": comprador_nome,
        "comprador_tipo_pessoa": comprador_tipo_pessoa,
        "comprador_documento": comprador_documento,
        "comprador_email": comprador_email,
        "valor": valor,
        "forma_pagamento": forma_pagamento,
        "pontuacao_risco": pontuacao,
        "nivel_risco": nivel,
        "status_automatico": status,
        "status": status,
        "motivos_risco": motivos,
        "revisada": False,
        "decisao_revisao": None,
        "data_revisao": None,
        "data_hora": data_hora.isoformat(),
    }

    try:
        nova_transacao = model.criar_transacao(dados_transacao)

    except sqlite3.IntegrityError:
        transacao_existente = contexto.buscar_transacao_por_pedido(
            lojista["usuario_id"],
            pedido_id,
        )

        if transacao_existente:
            return {
                "sucesso": True,
                "duplicada": True,
                "mensagem": "Esta transação já foi analisada. "
                "O resultado anterior foi reutilizado.",
                "transacao": contexto.transacao_publica(transacao_existente),
            }

        raise

    return {
        "sucesso": True,
        "transacao": contexto.transacao_publica(nova_transacao),
    }
