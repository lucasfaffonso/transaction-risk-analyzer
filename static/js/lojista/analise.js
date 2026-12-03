// analise — lojista.
import { botaoVerificarPedido, compradorDocumento, compradorEmail, compradorNome, compradorTipoPessoa, dadosTransacao, formaPagamento, formTransacao, labelCompradorDocumento, mensagemAnalise, mensagemVerificacaoPedido, pedidoId, resultadoAnalise, resultadoMotivos, resultadoPontuacao, resultadoRisco, resultadoStatus, transacaoValor } from "./elementos.js";
import { socket } from "../socket.js";
import { state } from "../state.js";
import { aplicarClasseRisco, atualizarCampoDocumento, limparErro, limparMensagem, mostrarMensagem } from "../utils.js";
import { validarDocumento, validarEmail, validarObrigatorio, validarPedidoId, validarValorTransacao } from "../validators.js";



function habilitarBotaoVerificacao() {
  botaoVerificarPedido.disabled = false;

  botaoVerificarPedido.textContent =
    "Verificar transação";
}

function desabilitarBotaoVerificacao() {
  botaoVerificarPedido.disabled = true;

  botaoVerificarPedido.textContent =
    "Verificando...";
}

function limparDadosTransacao() {
  compradorNome.value = "";
  compradorTipoPessoa.value = "PF";
  compradorDocumento.value = "";
  compradorEmail.value = "";
  transacaoValor.value = "";
  formaPagamento.value = "CARTAO";

  [
    compradorNome,
    compradorDocumento,
    compradorEmail,
    transacaoValor
  ].forEach(limparErro);

  atualizarCampoDocumento(
    "PF",
    labelCompradorDocumento,
    compradorDocumento
  );
}

function invalidarPedidoVerificado() {
  state.pedidoVerificadoId = null;

  dadosTransacao.classList.add(
    "oculto"
  );

  resultadoAnalise.classList.add(
    "oculto"
  );

  limparMensagem(
    mensagemVerificacaoPedido
  );

  limparMensagem(
    mensagemAnalise
  );
}

function reiniciarAnalisePedido() {
  formTransacao.reset();

  state.pedidoVerificadoId = null;

  limparErro(pedidoId);

  limparDadosTransacao();

  limparMensagem(
    mensagemVerificacaoPedido
  );

  limparMensagem(
    mensagemAnalise
  );

  dadosTransacao.classList.add(
    "oculto"
  );

  resultadoAnalise.classList.add(
    "oculto"
  );

  habilitarBotaoVerificacao();
}

function verificarPedido() {
  limparMensagem(
    mensagemVerificacaoPedido
  );

  limparMensagem(
    mensagemAnalise
  );

  resultadoAnalise.classList.add(
    "oculto"
  );

  dadosTransacao.classList.add(
    "oculto"
  );

  state.pedidoVerificadoId = null;

  if (!validarPedidoId(pedidoId)) {
    return;
  }

  desabilitarBotaoVerificacao();

  socket.emit(
    "verificar_pedido_id",
    {
      pedido_id:
        pedidoId.value.trim()
    }
  );
}

function mostrarResultadoAnalise(
  transacao
) {
  resultadoAnalise.classList.remove(
    "oculto"
  );

  resultadoPontuacao.textContent =
    transacao.pontuacao_risco ?? 0;

  resultadoRisco.textContent =
    transacao.nivel_risco ?? "-";

  resultadoStatus.textContent =
    transacao.status ?? "-";


  resultadoRisco.className =
    "risco-texto";

  aplicarClasseRisco(
    resultadoRisco,
    transacao.nivel_risco
  );


  resultadoMotivos.innerHTML = "";

  const motivos =
    transacao.motivos_risco || [];


  if (!motivos.length) {
    const item =
      document.createElement("li");

    item.textContent =
      "Nenhum fator de risco identificado.";

    resultadoMotivos.appendChild(
      item
    );

    return;
  }


  motivos.forEach(
    (motivo) => {
      const item =
        document.createElement("li");

      item.textContent =
        `+${motivo.pontos} - ${motivo.motivo}`;

      resultadoMotivos.appendChild(
        item
      );
    }
  );
}

function enviarTransacao(event) {
  event.preventDefault();

  limparMensagem(
    mensagemAnalise
  );


  const pedidoAtual =
    pedidoId.value.trim();


  if (!validarPedidoId(pedidoId)) {
    return;
  }


  if (
    state.pedidoVerificadoId !==
    pedidoAtual
  ) {
    dadosTransacao.classList.add(
      "oculto"
    );

    mostrarMensagem(
      mensagemVerificacaoPedido,
      "Verifique o ID da transação antes de continuar.",
      false
    );

    return;
  }


  if (
    dadosTransacao.classList.contains(
      "oculto"
    )
  ) {
    return;
  }


  const validacoes = [
    validarObrigatorio(
      compradorNome,
      "Informe o nome do comprador."
    ),

    validarDocumento(
      compradorDocumento,
      compradorTipoPessoa.value
    ),

    validarEmail(
      compradorEmail
    ),

    validarValorTransacao(
      transacaoValor
    )
  ];


  if (validacoes.includes(false)) {
    return;
  }


  socket.emit(
    "analisar_transacao",
    {
      pedido_id:
        pedidoAtual,

      comprador_nome:
        compradorNome.value.trim(),

      comprador_tipo_pessoa:
        compradorTipoPessoa.value,

      comprador_documento:
        compradorDocumento.value,

      comprador_email:
        compradorEmail.value.trim(),

      valor:
        Number(
          transacaoValor.value
        ),

      forma_pagamento:
        formaPagamento.value
    }
  );
}

function registrarEventosFormulario() {
  pedidoId.addEventListener(
    "input",
    () => {
      limparErro(pedidoId);

      invalidarPedidoVerificado();
    }
  );


  pedidoId.addEventListener(
    "keydown",
    (event) => {
      if (event.key === "Enter") {
        event.preventDefault();

        verificarPedido();
      }
    }
  );


  botaoVerificarPedido.addEventListener(
    "click",
    verificarPedido
  );


  compradorNome.addEventListener(
    "blur",
    () => validarObrigatorio(
      compradorNome,
      "Informe o nome do comprador."
    )
  );


  compradorDocumento.addEventListener(
    "blur",
    () => validarDocumento(
      compradorDocumento,
      compradorTipoPessoa.value
    )
  );


  compradorEmail.addEventListener(
    "blur",
    () => validarEmail(
      compradorEmail
    )
  );


  transacaoValor.addEventListener(
    "blur",
    () => validarValorTransacao(
      transacaoValor
    )
  );


  [
    compradorNome,
    compradorDocumento,
    compradorEmail,
    transacaoValor
  ].forEach(
    (campo) => {
      campo.addEventListener(
        "input",
        () => limparErro(campo)
      );
    }
  );


  compradorTipoPessoa.addEventListener(
    "change",
    () => {
      compradorDocumento.value = "";

      atualizarCampoDocumento(
        compradorTipoPessoa.value,
        labelCompradorDocumento,
        compradorDocumento
      );
    }
  );


  formTransacao.addEventListener(
    "submit",
    enviarTransacao
  );
}

export { habilitarBotaoVerificacao, limparDadosTransacao, mostrarResultadoAnalise, registrarEventosFormulario, reiniciarAnalisePedido };
