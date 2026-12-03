"""Interface pública da camada Model. Implementações no pacote dados."""

from dados.conexao import BASE_DIR, BANCO_PADRAO, FUSO_HORARIO
from dados.conexao import (
    conectar,
    testar_conexao,
    linha_para_dict,
)
from dados.banco import (
    _hash_senha_admin_inicial,
    inicializar_banco,
)
from dados.usuarios import (
    buscar_usuario_por_id,
    buscar_usuario_por_email,
    buscar_usuario_por_documento,
    listar_lojistas,
    criar_usuario,
    atualizar_status_usuario,
)
from dados.lista_risco import (
    documento_na_lista_risco,
    buscar_item_risco_por_id,
    listar_riscos,
    adicionar_risco,
    remover_risco,
)
from dados.transacoes import (
    buscar_motivos_transacao,
    preparar_transacao,
    buscar_transacao_por_id,
    buscar_transacao_por_pedido,
    _listar_transacoes_em_lote,
    listar_transacoes,
    buscar_transacoes_por_lojista,
    contar_transacoes_recentes,
    criar_transacao,
    atualizar_revisao_transacao,
)
from dados.paginacao import (
    listar_transacoes_paginadas,
    _listar_pagina_admin,
    listar_riscos_paginados,
    listar_lojistas_paginados,
)
from dados.auditoria import (
    _registrar_auditoria,
    listar_auditoria_paginada,
)
from dados.estatisticas import (
    resumo_transacoes_sql,
    estatisticas_dashboard,
)
from dados.exportacao import (
    exportar_transacoes_csv,
)

# Configuração pública mantida para aplicações e bancos temporários dos testes.
BANCO = BANCO_PADRAO
