// elementos — admin.
import { $ } from "../utils.js";



const painelAdmin = $("painel_admin");

const menuAdmin = document.querySelectorAll(
  "[data-secao-admin]"
);

const secoesAdmin = document.querySelectorAll(
  ".secao-admin"
);

const adminTotalLojistas = $("admin_total_lojistas");

const adminTotalTransacoes = $("admin_total_transacoes");

const adminEmAnalise = $("admin_em_analise");

const adminBloqueadas = $("admin_bloqueadas");

const adminListaUsuarios = $("admin_lista_usuarios");

const adminNenhumUsuario = $("admin_nenhum_usuario");

const mensagemStatusUsuario = $("mensagem_status_usuario");

const adminListaTransacoes = $("admin_lista_transacoes");

const adminNenhumaTransacao = $("admin_nenhuma_transacao");

const mensagemRevisao = $("mensagem_revisao");

const filtroAdminBusca = $("filtro_admin_busca");

const filtroAdminRisco = $("filtro_admin_risco");

const filtroAdminStatus = $("filtro_admin_status");

const filtroAdminOrigem = $("filtro_admin_origem");

const formListaRisco = $("form_lista_risco");

const riscoNome = $("risco_nome");

const riscoTipoPessoa = $("risco_tipo_pessoa");

const riscoDocumento = $("risco_documento");

const riscoMotivo = $("risco_motivo");

const labelRiscoDocumento = $("label_risco_documento");

const mensagemListaRisco = $("mensagem_lista_risco");

const listaRiscoTabela = $("lista_risco_tabela");

const listaRiscoVazia = $("lista_risco_vazia");

const adminEstTotal = $("admin_est_total");

const adminEstAprovadas = $("admin_est_aprovadas");

const adminEstAlerta = $("admin_est_alerta");

const adminEstAnalise = $("admin_est_analise");

const adminEstBloqueadas = $("admin_est_bloqueadas");

const adminRiscoBaixo = $("admin_risco_baixo");

const adminRiscoMedio = $("admin_risco_medio");

const adminRiscoAlto = $("admin_risco_alto");

const adminRiscoCritico = $("admin_risco_critico");

const adminRevisoes = $("admin_revisoes");

const adminRevisoesAprovadas = $("admin_revisoes_aprovadas");

const adminRevisoesBloqueadas = $("admin_revisoes_bloqueadas");

const adminValorTotal = $("admin_valor_total");

const adminTicketMedio = $("admin_ticket_medio");

const adminScoreMedio = $("admin_score_medio");

export { adminBloqueadas, adminEmAnalise, adminEstAlerta, adminEstAnalise, adminEstAprovadas, adminEstBloqueadas, adminEstTotal, adminListaTransacoes, adminListaUsuarios, adminNenhumUsuario, adminNenhumaTransacao, adminRevisoes, adminRevisoesAprovadas, adminRevisoesBloqueadas, adminRiscoAlto, adminRiscoBaixo, adminRiscoCritico, adminRiscoMedio, adminScoreMedio, adminTicketMedio, adminTotalLojistas, adminTotalTransacoes, adminValorTotal, filtroAdminBusca, filtroAdminOrigem, filtroAdminRisco, filtroAdminStatus, formListaRisco, labelRiscoDocumento, listaRiscoTabela, listaRiscoVazia, mensagemListaRisco, mensagemRevisao, mensagemStatusUsuario, menuAdmin, painelAdmin, riscoDocumento, riscoMotivo, riscoNome, riscoTipoPessoa, secoesAdmin };
