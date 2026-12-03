import pytest
import model
from test_database import banco_teste, criar_lojista, dados_transacao


def criar_pendente(lojista, pedido, score):
    dados = dados_transacao(lojista["usuario_id"], pedido_id=pedido)
    dados.update(pontuacao_risco=score, nivel_risco="ALTO", status_automatico="EM ANÁLISE", status="EM ANÁLISE")
    return model.criar_transacao(dados)


def test_fila_e_auditoria(banco_teste):
    admin = model.buscar_usuario_por_email("admin@risk.com")["usuario_id"]
    loja = criar_lojista()
    a = criar_pendente(loja, "P1", 60)
    b = criar_pendente(loja, "P2", 80)
    model.criar_transacao(dados_transacao(loja["usuario_id"], pedido_id="P3"))
    fila = model.listar_transacoes_paginadas(None, {"revisao": True})
    assert [i["transacao_id"] for i in fila["itens"]] == [b["transacao_id"], a["transacao_id"]]
    assert model.resumo_transacoes_sql()["em_analise"] == 2
    assert model.atualizar_revisao_transacao(b["transacao_id"], "APROVADA", "APROVADA", "26/11/2026 15:00:00", admin_id=admin, justificativa="Conferência concluída")
    assert not model.atualizar_revisao_transacao(b["transacao_id"], "BLOQUEADA", "BLOQUEADA", "26/11/2026 15:00:01", admin_id=admin, justificativa="Segunda revisão")
    assert model.listar_transacoes_paginadas(None, {"revisao": True})["total"] == 1
    assert model.resumo_transacoes_sql()["em_analise"] == 1
    logs = model.listar_auditoria_paginada()["itens"]
    assert len(logs) == 4
    assert logs[0]["acao"] == "APROVOU" and logs[0]["detalhe"] == "Conferência concluída"
    assert logs[0]["usuario_id"] == admin


def test_justificativa_invalida_reverte(banco_teste):
    admin = model.buscar_usuario_por_email("admin@risk.com")["usuario_id"]
    t = criar_pendente(criar_lojista(), "P1", 80)
    with pytest.raises(ValueError):
        model.atualizar_revisao_transacao(t["transacao_id"], "APROVADA", "APROVADA", "26/11/2026 15:00:00", admin_id=admin, justificativa=" ")
    assert not model.buscar_transacao_por_id(t["transacao_id"])["revisada"]
    assert model.listar_auditoria_paginada()["total"] == 1


def test_auditoria_risco_e_usuario(banco_teste):
    admin = model.buscar_usuario_por_email("admin@risk.com")["usuario_id"]
    loja = criar_lojista()
    r = model.adicionar_risco("Fictício", "PF", "00000000000", "Teste", "26/11/2026", admin_id=admin)
    assert model.remover_risco(r["risco_id"], admin_id=admin)
    assert not model.remover_risco(r["risco_id"], admin_id=admin)
    assert model.atualizar_status_usuario(loja["usuario_id"], "INATIVA", admin_id=admin)
    assert [i["acao"] for i in model.listar_auditoria_paginada()["itens"]] == ["ALTEROU STATUS", "REMOVEU", "ADICIONOU"]


def test_auditoria_paginada(banco_teste):
    loja = criar_lojista()
    for n in range(12):
        model.criar_transacao(dados_transacao(loja["usuario_id"], pedido_id=f"P{n}"))
    a = model.listar_auditoria_paginada({"pagina": 1})
    b = model.listar_auditoria_paginada({"pagina": 2})
    assert (a["total"], a["paginas"], len(a["itens"]), len(b["itens"])) == (12, 2, 10, 2)
    assert not {i["log_id"] for i in a["itens"]} & {i["log_id"] for i in b["itens"]}
