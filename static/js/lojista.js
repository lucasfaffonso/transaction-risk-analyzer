// Coordenação e inicialização — lojista.
import { registrarEventosFormulario, reiniciarAnalisePedido } from "./lojista/analise.js";
import { preencherDadosConta } from "./lojista/conta.js";
import { compradorDocumento, compradorTipoPessoa, labelCompradorDocumento, listaTransacoes, menuLojista, painelLojista, pedidoId, secoesLojista } from "./lojista/elementos.js";
import { dashboardStats } from "./lojista/estatisticas.js";
import { registrarEventosSocket } from "./lojista/eventos-socket.js";
import { definirPainelFiltros, limparFiltrosLojista, registrarEventosFiltros, reiniciarPaginacao, solicitarPagina } from "./lojista/filtros-paginacao.js";
import { state } from "./state.js";
import { $, atualizarCampoDocumento } from "./utils.js";

export { reiniciarAnalisePedido } from "./lojista/analise.js";
export { limparFiltrosLojista } from "./lojista/filtros-paginacao.js";

function mostrarSecaoLojista(idSecao) {
  secoesLojista.forEach(
    (secao) => {
      secao.classList.add("oculto");
    }
  );

  menuLojista.forEach(
    (botao) => {
      botao.classList.remove("ativo");
    }
  );

  const secao = $(idSecao);

  if (secao) {
    secao.classList.remove("oculto");
  }

  const botao = document.querySelector(
    `[data-secao-lojista="${idSecao}"]`
  );

  if (botao) {
    botao.classList.add("ativo");
  }
}

function registrarEventosMenu() {
  menuLojista.forEach(
    (botao) => {
      botao.addEventListener(
        "click",
        () => {
          const secao =
            botao.dataset.secaoLojista;


          mostrarSecaoLojista(
            secao
          );


          if (
            secao ===
            "lojista_analisar"
          ) {
            reiniciarAnalisePedido();

            pedidoId.focus();
          }


          if (
            secao ===
              "lojista_inicio" ||
            secao ===
              "lojista_transacoes"
          ) {
            solicitarPagina();
          }


          if (
            secao ===
            "lojista_estatisticas"
          ) {
            dashboardStats.solicitar();
          }
        }
      );
    }
  );
}

function abrirPainelLojista(
  usuario
) {
  state.usuarioAtual = usuario;

  painelLojista.classList.remove(
    "oculto"
  );

  preencherDadosConta(
    usuario
  );

  mostrarSecaoLojista(
    "lojista_inicio"
  );

  reiniciarAnalisePedido();

  solicitarPagina();
}

function fecharPainelLojista() {
  dashboardStats.limpar();
  definirPainelFiltros(false);
  reiniciarPaginacao();
  painelLojista.classList.add(
    "oculto"
  );

  state.transacoesLojista = [];
  state.pedidoVerificadoId = null;

  limparFiltrosLojista();

  reiniciarAnalisePedido();

  listaTransacoes.innerHTML = "";
}

function inicializarLojista() {
  dashboardStats.registrar();
  registrarEventosMenu();
  registrarEventosFormulario();
  registrarEventosFiltros();
  registrarEventosSocket();

  atualizarCampoDocumento(
    compradorTipoPessoa.value,
    labelCompradorDocumento,
    compradorDocumento
  );
}

export { abrirPainelLojista, fecharPainelLojista, inicializarLojista };
