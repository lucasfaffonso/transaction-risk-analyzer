// eventos-socket — lojista.
import { habilitarBotaoVerificacao, limparDadosTransacao, mostrarResultadoAnalise } from "./analise.js";
import { compradorNome, dadosTransacao, lojistaBloqueadas, lojistaEmAnalise, lojistaTotalTransacoes, mensagemAnalise, mensagemVerificacaoPedido, pedidoId, resultadoAnalise } from "./elementos.js";
import { dashboardStats } from "./estatisticas.js";
import { receberPagina, solicitarPagina } from "./filtros-paginacao.js";
import { socket } from "../socket.js";
import { state } from "../state.js";
import { $, limparMensagem, mostrarMensagem } from "../utils.js";



function registrarEventosSocket() {
  socket.on(
    "resultado_verificacao_pedido",
    (resultado) => {
      habilitarBotaoVerificacao();


      if (
        !resultado ||
        !resultado.sucesso
      ) {
        state.pedidoVerificadoId =
          null;

        dadosTransacao.classList.add(
          "oculto"
        );

        resultadoAnalise.classList.add(
          "oculto"
        );

        mostrarMensagem(
          mensagemVerificacaoPedido,
          resultado?.mensagem ||
            "Não foi possível verificar o pedido.",
          false
        );

        return;
      }


      const pedidoAtual =
        pedidoId.value.trim();


      if (
        pedidoAtual !==
        resultado.pedido_id
      ) {
        return;
      }


      state.pedidoVerificadoId =
        resultado.pedido_id;

      limparMensagem(
        mensagemAnalise
      );


      if (resultado.existe) {
        dadosTransacao.classList.add(
          "oculto"
        );

        mostrarMensagem(
          mensagemVerificacaoPedido,
          resultado.mensagem,
          true
        );

        mostrarResultadoAnalise(
          resultado.transacao
        );

        return;
      }


      resultadoAnalise.classList.add(
        "oculto"
      );

      limparDadosTransacao();

      dadosTransacao.classList.remove(
        "oculto"
      );

      mostrarMensagem(
        mensagemVerificacaoPedido,
        resultado.mensagem,
        true
      );

      compradorNome.focus();
    }
  );


  socket.on(
    "resultado_analise",
    (resultado) => {
      if (
        !resultado ||
        !resultado.sucesso
      ) {
        const campo =
          resultado?.campo
            ? $(resultado.campo)
            : null;

        if (campo) {
          import("../utils.js").then(
            ({ mostrarErro }) => {
              mostrarErro(
                campo,
                resultado.mensagem
              );
            }
          );
        } else {
          mostrarMensagem(
            mensagemAnalise,
            resultado?.mensagem ||
              "Não foi possível analisar a transação.",
            false
          );
        }

        return;
      }


      state.pedidoVerificadoId =
        resultado.transacao.pedido_id;


      dadosTransacao.classList.add(
        "oculto"
      );

      limparDadosTransacao();


      if (resultado.duplicada) {
        mostrarMensagem(
          mensagemVerificacaoPedido,
          "Esta transação já foi analisada. O resultado anterior foi reutilizado.",
          true
        );
      } else {
        mostrarMensagem(
          mensagemVerificacaoPedido,
          "Pedido analisado com sucesso.",
          true
        );
      }


      mostrarResultadoAnalise(
        resultado.transacao
      );


      solicitarPagina();
    }
  );


  socket.on("lista_minhas_transacoes", receberPagina);


  socket.on(
    "resumo_lojista",
    (resumo) => {
      if (!resumo) {
        return;
      }

      lojistaTotalTransacoes.textContent =
        resumo.total ?? 0;

      lojistaEmAnalise.textContent =
        resumo.em_analise ?? 0;

      lojistaBloqueadas.textContent =
        resumo.bloqueadas ?? 0;
    }
  );


  socket.on(
    "estatisticas_lojista",
    (dados) => {
      if (!dados) {
        return;
      }

      dashboardStats.receber(dados);
    }
  );
}

export { registrarEventosSocket };
