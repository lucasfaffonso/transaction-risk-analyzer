"""Resumos e estatísticas das transações."""
import model


def gerar_resumo_lojista(lojista_id):
    return model.resumo_transacoes_sql(lojista_id)


def gerar_resumo_admin(contexto):
    resumo = model.resumo_transacoes_sql()
    return {"lojistas": len(contexto.listar_lojistas()), "transacoes": resumo.pop("total"), **resumo}


def gerar_estatisticas(transacoes):
    total = len(transacoes)

    valor_total = sum(transacao["valor"] for transacao in transacoes)

    soma_scores = sum(transacao["pontuacao_risco"] for transacao in transacoes)

    return {
        "total": total,
        "aprovadas": sum(
            1 for transacao in transacoes if transacao["status"] == "APROVADA"
        ),
        "aprovadas_alerta": sum(
            1
            for transacao in transacoes
            if transacao["status"] == "APROVADA COM ALERTA"
        ),
        "em_analise": sum(
            1 for transacao in transacoes if transacao["status"] == "EM ANÁLISE"
        ),
        "bloqueadas": sum(
            1 for transacao in transacoes if transacao["status"] == "BLOQUEADA"
        ),
        "risco_baixo": sum(
            1 for transacao in transacoes if transacao["nivel_risco"] == "BAIXO"
        ),
        "risco_medio": sum(
            1 for transacao in transacoes if transacao["nivel_risco"] == "MÉDIO"
        ),
        "risco_alto": sum(
            1 for transacao in transacoes if transacao["nivel_risco"] == "ALTO"
        ),
        "risco_critico": sum(
            1 for transacao in transacoes if transacao["nivel_risco"] == "CRÍTICO"
        ),
        "revisoes": sum(1 for transacao in transacoes if transacao["revisada"]),
        "revisoes_aprovadas": sum(
            1 for transacao in transacoes if transacao["decisao_revisao"] == "APROVADA"
        ),
        "revisoes_bloqueadas": sum(
            1 for transacao in transacoes if transacao["decisao_revisao"] == "BLOQUEADA"
        ),
        "valor_total": round(
            valor_total,
            2,
        ),
        "ticket_medio": (
            round(
                valor_total / total,
                2,
            )
            if total
            else 0
        ),
        "score_medio": (
            round(
                soma_scores / total,
                1,
            )
            if total
            else 0
        ),
    }
