import csv
import io
import model
from test_database import banco_teste, criar_lojista, dados_transacao


def test_filtros_ordenacao_exportacao(banco_teste):
    a = criar_lojista()
    b = criar_lojista(nome="Outra loja", documento="12345678902", email="outra@example.invalid")
    for i in range(12):
        d = dados_transacao(a["usuario_id"], pedido_id=f"P{i}")
        d.update(valor=100+i, data_hora=f"2026-11-{i+1:02d}T23:59:59-03:00", comprador_nome="=2+2")
        model.criar_transacao(d)
    d = dados_transacao(b["usuario_id"], pedido_id="OUTRO")
    d.update(data_hora="2026-11-05T00:00:00-03:00")
    model.criar_transacao(d)
    f = {"inicio":"2026-11-02", "fim":"2026-11-12", "ordem":"valor_asc", "tamanho":10}
    p = model.listar_transacoes_paginadas(a["usuario_id"], f)
    assert p["total"] == 11 and len(p["itens"]) == 10
    assert p["itens"][0]["valor"] == 101
    assert model.listar_transacoes_paginadas(None, f)["total"] == 12
    resultado = model.exportar_transacoes_csv(a["usuario_id"], f)
    linhas = list(csv.DictReader(io.StringIO(resultado["csv"]), delimiter=";"))
    assert resultado["total"] == len(linhas) == 11
    assert linhas[0]["Comprador"] == "'=2+2"
    assert "Documento" not in linhas[0] and "E-mail" not in linhas[0]
    assert "OUTRO" not in resultado["csv"] and "cliente@teste.com" not in resultado["csv"]
    assert model.listar_transacoes_paginadas(a["usuario_id"], {"inicio":"2026-99-99"})["total"] == 0


def test_ordem_invalida_e_fila_preservada(banco_teste):
    a = criar_lojista()
    for i, score in enumerate((60, 80)):
        d = dados_transacao(a["usuario_id"], pedido_id=f"R{i}")
        d.update(pontuacao_risco=score, nivel_risco="ALTO", status_automatico="EM ANÁLISE", status="EM ANÁLISE")
        model.criar_transacao(d)
    f = {"revisao":True, "ordem":"valor_asc", "inicio":"2099-01-01"}
    assert [t["pontuacao_risco"] for t in model.listar_transacoes_paginadas(None,f)["itens"]] == [80,60]
    assert model.listar_transacoes_paginadas(a["usuario_id"], {"ordem":"DROP TABLE transacoes"})["total"] == 2
