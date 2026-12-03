// Coordenação e inicialização — admin.
import { pagAuditoria } from "./admin/auditoria.js";
import { adminEmAnalise, adminListaTransacoes, adminListaUsuarios, labelRiscoDocumento, listaRiscoTabela, mensagemListaRisco, mensagemRevisao, mensagemStatusUsuario, menuAdmin, painelAdmin, riscoDocumento, riscoTipoPessoa } from "./admin/elementos.js";
import { dashboardStats } from "./admin/estatisticas.js";
import { registrarEventosSocket } from "./admin/eventos-socket.js";
import { definirPainelFiltros, limparFiltrosAdmin, mostrarSecaoAdmin, registrarEventosFiltros, reiniciarModoRevisao, reiniciarPaginacao, solicitarPagina } from "./admin/filtros-paginacao.js";
import { limparFormularioRisco, pagRisco, registrarEventosListaRisco } from "./admin/lista-risco.js";
import { registrarRevisao } from "./admin/revisao.js";
import { pagUsuarios } from "./admin/usuarios.js";
import { socket } from "./socket.js";
import { state } from "./state.js";
import { $, atualizarCampoDocumento, limparMensagem } from "./utils.js";

export { limparFiltrosAdmin } from "./admin/filtros-paginacao.js";

function registrarEventosMenu() {
  menuAdmin.forEach(
    (botao) => {
      botao.addEventListener(
        "click",
        () => {
          const secao =
            botao.dataset.secaoAdmin;


          mostrarSecaoAdmin(
            secao
          );


          if (
            secao === "admin_inicio"
          ) {
            socket.emit(
              "obter_resumo_admin"
            );
          }


          if (
            secao === "admin_usuarios"
          ) {
            limparMensagem(
              mensagemStatusUsuario
            );

            pagUsuarios.solicitar();
          }


          if (
            secao === "admin_transacoes" || secao === "admin_revisao"
          ) {
            limparMensagem(
              mensagemRevisao
            );

            solicitarPagina(1);
          }

          if (secao === "admin_auditoria") pagAuditoria.solicitar(1);

          if (
            secao === "admin_risco"
          ) {
            limparMensagem(
              mensagemListaRisco
            );

            pagRisco.solicitar();
          }


          if (
            secao ===
            "admin_estatisticas"
          ) {
            dashboardStats.solicitar();
          }
        }
      );
    }
  );
}

function abrirPainelAdmin(
  usuario
) {
  state.usuarioAtual = usuario;
  $("admin_sino_revisao").classList.remove("oculto");

  painelAdmin.classList.remove(
    "oculto"
  );

  mostrarSecaoAdmin(
    "admin_inicio"
  );

  socket.emit(
    "obter_resumo_admin"
  );
}

function fecharPainelAdmin() {
  dashboardStats.limpar();
  definirPainelFiltros(false);
  $("admin_sino_revisao").classList.add("oculto");
  $("admin_sino_contador").hidden = true;
  if ($("tra_revisao_dialog").open) $("tra_revisao_dialog").close();
  reiniciarModoRevisao();
  pagAuditoria.limpar();
  $("tra_auditoria_lista").replaceChildren();
  pagUsuarios.limpar();
  pagRisco.limpar();
  reiniciarPaginacao();
  painelAdmin.classList.add(
    "oculto"
  );

  state.transacoesAdmin = [];

  limparFiltrosAdmin();

  limparMensagem(
    mensagemStatusUsuario
  );

  limparMensagem(
    mensagemRevisao
  );

  limparMensagem(
    mensagemListaRisco
  );

  limparFormularioRisco();

  adminListaUsuarios.innerHTML = "";
  adminListaTransacoes.innerHTML = "";
  listaRiscoTabela.innerHTML = "";
}

function inicializarAdmin() {
  dashboardStats.registrar();
  pagAuditoria.registrar();
  registrarRevisao();
  $("tra_auditoria_atualizar").addEventListener("click", () => pagAuditoria.solicitar());
  const abrirRevisao = () => { mostrarSecaoAdmin("admin_revisao"); solicitarPagina(1); };
  $("admin_sino_revisao").addEventListener("click", abrirRevisao);
  const cardPendencias = adminEmAnalise.closest(".resumo-item");
  cardPendencias.setAttribute("role", "button");
  cardPendencias.tabIndex = 0;
  cardPendencias.classList.add("tra-clicavel");
  cardPendencias.addEventListener("click", abrirRevisao);
  cardPendencias.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); abrirRevisao(); } });
  pagUsuarios.registrar();
  pagRisco.registrar();
  registrarEventosMenu();
  registrarEventosFiltros();
  registrarEventosListaRisco();
  registrarEventosSocket();

  atualizarCampoDocumento(
    riscoTipoPessoa.value,
    labelRiscoDocumento,
    riscoDocumento
  );
}

export { abrirPainelAdmin, fecharPainelAdmin, inicializarAdmin };
