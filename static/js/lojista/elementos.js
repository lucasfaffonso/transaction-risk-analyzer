// elementos — lojista.
import { $ } from "../utils.js";



const painelLojista = $("painel_lojista");

const menuLojista = document.querySelectorAll(
  "[data-secao-lojista]"
);

const secoesLojista = document.querySelectorAll(
  ".secao-painel"
);

const lojistaStatus = $("lojista_status");

const lojistaTotalTransacoes = $("lojista_total_transacoes");

const lojistaEmAnalise = $("lojista_em_analise");

const lojistaBloqueadas = $("lojista_bloqueadas");

const contaId = $("conta_id");

const contaNome = $("conta_nome");

const contaDocumento = $("conta_documento");

const contaEmail = $("conta_email");

const contaTelefone = $("conta_telefone");

const contaData = $("conta_data");

const formTransacao = $("form_transacao");

const pedidoId = $("pedido_id");

const botaoVerificarPedido = $("botao_verificar_pedido");

const mensagemVerificacaoPedido = $(
  "mensagem_verificacao_pedido"
);

const dadosTransacao = $("dados_transacao");

const compradorNome = $("comprador_nome");

const compradorTipoPessoa = $("comprador_tipo_pessoa");

const compradorDocumento = $("comprador_documento");

const compradorEmail = $("comprador_email");

const transacaoValor = $("transacao_valor");

const formaPagamento = $("forma_pagamento");

const labelCompradorDocumento = $(
  "label_comprador_documento"
);

const mensagemAnalise = $("mensagem_analise");

const resultadoAnalise = $("resultado_analise");

const resultadoPontuacao = $("resultado_pontuacao");

const resultadoRisco = $("resultado_risco");

const resultadoStatus = $("resultado_status");

const resultadoMotivos = $("resultado_motivos");

const listaTransacoes = $("lista_transacoes");

const nenhumaTransacao = $("nenhuma_transacao");

const filtroLojistaBusca = $("filtro_lojista_busca");

const filtroLojistaRisco = $("filtro_lojista_risco");

const filtroLojistaStatus = $("filtro_lojista_status");

const filtroLojistaOrigem = $("filtro_lojista_origem");

const lojistaEstTotal = $("lojista_est_total");

const lojistaEstAprovadas = $("lojista_est_aprovadas");

const lojistaEstAlerta = $("lojista_est_alerta");

const lojistaEstAnalise = $("lojista_est_analise");

const lojistaEstBloqueadas = $("lojista_est_bloqueadas");

const lojistaRiscoBaixo = $("lojista_risco_baixo");

const lojistaRiscoMedio = $("lojista_risco_medio");

const lojistaRiscoAlto = $("lojista_risco_alto");

const lojistaRiscoCritico = $("lojista_risco_critico");

const lojistaValorTotal = $("lojista_valor_total");

const lojistaTicketMedio = $("lojista_ticket_medio");

const lojistaScoreMedio = $("lojista_score_medio");

export { botaoVerificarPedido, compradorDocumento, compradorEmail, compradorNome, compradorTipoPessoa, contaData, contaDocumento, contaEmail, contaId, contaNome, contaTelefone, dadosTransacao, filtroLojistaBusca, filtroLojistaOrigem, filtroLojistaRisco, filtroLojistaStatus, formTransacao, formaPagamento, labelCompradorDocumento, listaTransacoes, lojistaBloqueadas, lojistaEmAnalise, lojistaEstAlerta, lojistaEstAnalise, lojistaEstAprovadas, lojistaEstBloqueadas, lojistaEstTotal, lojistaRiscoAlto, lojistaRiscoBaixo, lojistaRiscoCritico, lojistaRiscoMedio, lojistaScoreMedio, lojistaStatus, lojistaTicketMedio, lojistaTotalTransacoes, lojistaValorTotal, mensagemAnalise, mensagemVerificacaoPedido, menuLojista, nenhumaTransacao, painelLojista, pedidoId, resultadoAnalise, resultadoMotivos, resultadoPontuacao, resultadoRisco, resultadoStatus, secoesLojista, transacaoValor };
