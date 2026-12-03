"""Exportação CSV das transações filtradas."""
from datetime import datetime
from .paginacao import listar_transacoes_paginadas


def exportar_transacoes_csv(lojista_id, filtros):
    import csv
    import io
    def seguro(valor):
        texto = str(valor if valor is not None else "")
        # Neutraliza fórmulas de planilha, inclusive após espaços iniciais.
        if texto.lstrip().startswith(("=", "+", "-", "@")) or texto.startswith(("\t", "\r", "\n")):
            return "'" + texto
        return texto
    dados = listar_transacoes_paginadas(lojista_id, filtros, exportar=True)
    saida = io.StringIO(newline="")
    escritor = csv.writer(saida, delimiter=";", quoting=csv.QUOTE_ALL)
    escritor.writerow(["ID", "Pedido", "Data e hora", "Lojista", "Comprador", "Valor (R$)", "Pagamento", "Origem", "Pontuação", "Risco", "Status"])
    for t in dados:
        data_hora = datetime.fromisoformat(t["data_hora"]).strftime("%d/%m/%Y %H:%M:%S")
        escritor.writerow([seguro(v) for v in (t["transacao_id"], t["pedido_id"], data_hora,
            t["lojista_nome"], t["comprador_nome"], f'{t["valor"]:.2f}'.replace(".", ","),
            t["forma_pagamento"], t["origem"] or "WEB", t["pontuacao_risco"], t["nivel_risco"], t["status"])])
    return {"csv": saida.getvalue(), "total": len(dados)}
