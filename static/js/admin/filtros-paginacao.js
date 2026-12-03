// Navegação administrativa e configuração dos filtros compartilhados.
import { adminListaTransacoes, adminNenhumaTransacao, filtroAdminBusca, filtroAdminStatus, menuAdmin, secoesAdmin } from "./elementos.js";
import { renderizarTransacoesAdmin } from "./tabela-transacoes.js";
import { criarControleTransacoes } from "../components/filtros-transacoes.js";
import { $ } from "../utils.js";

let modoRevisao = false;

function mostrarSecaoAdmin(idSecao) {
  const eraRevisao = modoRevisao;
  modoRevisao = idSecao === "admin_revisao";
  if (eraRevisao !== modoRevisao) { limparFiltrosAdmin(); adminListaTransacoes.replaceChildren(); }
  // TRA: central de revisão sem filtros v1
  filtroAdminBusca.closest(".filtros-transacoes").classList.toggle("oculto", modoRevisao);
  $("admin_filtros_avancados").classList.toggle("oculto", modoRevisao);
  adminNenhumaTransacao.textContent = modoRevisao ? "Nenhuma transação aguardando revisão." : "Nenhuma transação encontrada.";
  filtroAdminStatus.disabled = modoRevisao;
  if (modoRevisao) filtroAdminStatus.value = "EM ANÁLISE";
  $("tra_titulo_transacoes").textContent = modoRevisao ? "Central de revisão" : "Transações";
  $("tra_desc_transacoes").textContent = modoRevisao ? "Pendências de revisão, priorizadas pela pontuação de risco." : "Visualize, filtre e revise todas as transações analisadas pelo sistema.";
  secoesAdmin.forEach(
    (secao) => {
      secao.classList.add("oculto");
    }
  );

  menuAdmin.forEach(
    (botao) => {
      botao.classList.remove("ativo");
    }
  );

  const secao = $(modoRevisao ? "admin_transacoes" : idSecao);

  if (secao) {
    secao.classList.remove("oculto");
  }

  const botao = document.querySelector(
    `[data-secao-admin="${idSecao}"]`
  );

  if (botao) {
    botao.classList.add("ativo");
  }
}

const {definirPainelFiltros, limparFiltros: limparFiltrosAdmin, receberPagina, registrarEventosFiltros, reiniciarPaginacao, solicitarPagina} = criarControleTransacoes({
  prefixo: "admin", perfil: "ADMIN", evento: "listar_transacoes_admin",
  chaveEstado: "transacoesAdmin", renderizar: renderizarTransacoesAdmin,
  emRevisao: () => modoRevisao
});

function reiniciarModoRevisao() {
  modoRevisao = false;
  filtroAdminBusca.closest(".filtros-transacoes").classList.remove("oculto");
  $("admin_filtros_avancados").classList.remove("oculto");
  adminNenhumaTransacao.textContent = "Nenhuma transação encontrada.";
  filtroAdminStatus.disabled = false;
}

export { definirPainelFiltros, limparFiltrosAdmin, mostrarSecaoAdmin, receberPagina, registrarEventosFiltros, reiniciarModoRevisao, reiniciarPaginacao, solicitarPagina };
