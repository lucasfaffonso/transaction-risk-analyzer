"""Agregações e indicadores do painel."""
from datetime import datetime
from .conexao import conectar, FUSO_HORARIO


def resumo_transacoes_sql(lojista_id=None):
    from contextlib import closing
    sql = "SELECT COUNT(*) AS total, COALESCE(SUM(status = 'EM ANÁLISE' AND status_automatico = 'EM ANÁLISE' AND revisada = 0),0) AS em_analise, COALESCE(SUM(status = 'BLOQUEADA'),0) AS bloqueadas FROM transacoes"
    args = ()
    if lojista_id is not None:
        sql += " WHERE lojista_id = ?"
        args = (lojista_id,)
    with closing(conectar()) as conn:
        return dict(conn.execute(sql, args).fetchone())


def estatisticas_dashboard(lojista_id=None, periodo="todos"):
    from contextlib import closing
    from datetime import timedelta
    if periodo not in ("todos", "7", "30", "90"):
        periodo = "todos"
    hoje = datetime.now(FUSO_HORARIO).date()
    dias = 30 if periodo == "todos" else int(periodo)
    inicio = hoje - timedelta(days=dias - 1)
    condicoes, args = [], []
    if lojista_id is not None:
        condicoes.append("lojista_id = ?")
        args.append(lojista_id)
    def where(extras=()):
        partes = condicoes + list(extras)
        return " WHERE " + " AND ".join(partes) if partes else ""
    limites = ("substr(data_hora,1,10) >= ?", "substr(data_hora,1,10) <= ?")
    datas = [inicio.isoformat(), hoje.isoformat()]
    campos = {
        "aprovadas": "status = 'APROVADA'",
        "aprovadas_alerta": "status = 'APROVADA COM ALERTA'",
        "em_analise": "status = 'EM ANÁLISE'",
        "bloqueadas": "status = 'BLOQUEADA'",
        "risco_baixo": "nivel_risco = 'BAIXO'",
        "risco_medio": "nivel_risco = 'MÉDIO'",
        "risco_alto": "nivel_risco = 'ALTO'",
        "risco_critico": "nivel_risco = 'CRÍTICO'",
        "revisoes": "revisada = 1",
        "revisoes_aprovadas": "decisao_revisao = 'APROVADA'",
        "revisoes_bloqueadas": "decisao_revisao = 'BLOQUEADA'",
    }
    colunas = ", ".join(f"COALESCE(SUM({expr}),0) AS {nome}" for nome, expr in campos.items())
    with closing(conectar()) as conn:
        conn.execute("BEGIN")
        filtrado = periodo != "todos"
        dados = dict(conn.execute(
            "SELECT COUNT(*) AS total, " + colunas +
            ", COALESCE(ROUND(SUM(valor),2),0) AS valor_total, COALESCE(ROUND(AVG(valor),2),0) AS ticket_medio, COALESCE(ROUND(AVG(pontuacao_risco),1),0) AS score_medio FROM transacoes" +
            where(limites if filtrado else ()), args + (datas if filtrado else [])
        ).fetchone())
        linhas = conn.execute("SELECT substr(data_hora,1,10) AS dia, COUNT(*) AS total, SUM(nivel_risco IN ('ALTO','CRÍTICO')) AS alto_critico FROM transacoes" + where(limites) + " GROUP BY dia ORDER BY dia", args + datas).fetchall()
    por_dia = {x['dia']: x for x in linhas}
    dados['evolucao'] = []
    for i in range(dias):
        dia = (inicio + timedelta(days=i)).isoformat()
        linha = por_dia.get(dia)
        dados['evolucao'].append({'dia': dia, 'total': linha['total'] if linha else 0, 'alto_critico': linha['alto_critico'] if linha else 0})
    dados['taxa_bloqueio'] = round(100 * dados['bloqueadas'] / dados['total'], 1) if dados['total'] else 0
    dados['periodo'] = periodo
    return dados
