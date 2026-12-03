"""Representações públicas de usuários, transações e lista de risco."""
from datetime import datetime
import model


def usuario_publico(usuario):
    return {
        "usuario_id": usuario["usuario_id"],
        "nome": usuario["nome"],
        "tipo_pessoa": usuario["tipo_pessoa"],
        "documento": usuario["documento"],
        "email": usuario["email"],
        "telefone": usuario["telefone"],
        "data_criacao": usuario["data_criacao"],
        "status": usuario["status"],
        "tipo_usuario": usuario["tipo_usuario"],
    }


def item_risco_publico(item):
    return {
        "risco_id": item["risco_id"],
        "nome": item["nome"],
        "tipo_pessoa": item["tipo_pessoa"],
        "documento": item["documento"],
        "motivo": item["motivo"],
        "data_adicao": item["data_adicao"],
    }


def transacao_publica(transacao):
    data_hora = datetime.fromisoformat(transacao["data_hora"])

    return {
        "transacao_id": transacao["transacao_id"],
        "lojista_id": transacao["lojista_id"],
        "pedido_id": transacao.get("pedido_id"),
        "origem": transacao.get(
            "origem",
            "WEB",
        ),
        "comprador_nome": transacao["comprador_nome"],
        "comprador_tipo_pessoa": transacao["comprador_tipo_pessoa"],
        "comprador_documento": transacao["comprador_documento"],
        "comprador_email": transacao["comprador_email"],
        "valor": transacao["valor"],
        "forma_pagamento": transacao["forma_pagamento"],
        "pontuacao_risco": transacao["pontuacao_risco"],
        "nivel_risco": transacao["nivel_risco"],
        "status_automatico": transacao["status_automatico"],
        "status": transacao["status"],
        "motivos_risco": transacao["motivos_risco"],
        "revisada": transacao["revisada"],
        "decisao_revisao": transacao["decisao_revisao"],
        "data_revisao": transacao["data_revisao"],
        "data_hora": data_hora.strftime("%d/%m/%Y %H:%M:%S"),
    }


def transacoes_admin_em_lote(contexto, transacoes):
    lojistas = {u['usuario_id']: u for u in model.listar_lojistas()}
    resultado = []
    for transacao in reversed(transacoes):
        dados = contexto.transacao_publica(transacao)
        lojista = lojistas.get(transacao['lojista_id'])
        dados['lojista_nome'] = lojista['nome'] if lojista else 'Lojista não encontrado'
        dados['lojista_email'] = lojista['email'] if lojista else ''
        resultado.append(dados)
    return resultado


def transacao_admin_publica(contexto, transacao):
    dados = contexto.transacao_publica(transacao)

    lojista = contexto.buscar_usuario_por_id(transacao["lojista_id"])

    if lojista:
        dados["lojista_nome"] = lojista["nome"]

        dados["lojista_email"] = lojista["email"]

    else:
        dados["lojista_nome"] = "Lojista não encontrado"

        dados["lojista_email"] = ""

    return dados
