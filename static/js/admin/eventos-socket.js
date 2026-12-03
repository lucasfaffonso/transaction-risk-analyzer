// eventos-socket — admin.
import { pagAuditoria } from "./auditoria.js";
import { adminBloqueadas, adminEmAnalise, adminTotalLojistas, adminTotalTransacoes, mensagemRevisao, mensagemStatusUsuario } from "./elementos.js";
import { dashboardStats } from "./estatisticas.js";
import { receberPagina, solicitarPagina } from "./filtros-paginacao.js";
import { receberResultadoListaRisco, pagRisco } from "./lista-risco.js";
import { pagUsuarios } from "./usuarios.js";
import { socket } from "../socket.js";
import { state } from "../state.js";
import { $, mostrarMensagem } from "../utils.js";



function registrarEventosSocket() {
  // Resumo
  socket.on(
    "resumo_admin",
    (resumo) => {
      if (!resumo) {
        return;
      }

      adminTotalLojistas.textContent =
        resumo.lojistas ?? 0;

      adminTotalTransacoes.textContent =
        resumo.transacoes ?? 0;

      if (state.usuarioAtual?.tipo_usuario !== "ADMIN") return;
      adminEmAnalise.textContent = resumo.em_analise ?? 0;
      const n = Number(resumo.em_analise) || 0;
      const contador = $("admin_sino_contador");
      contador.hidden = n === 0;
      contador.textContent = n > 99 ? "99+" : String(n);
      $("admin_sino_revisao").title = `${n} transações aguardando revisão`;
      $("admin_sino_revisao").setAttribute("aria-label", `${n} transações aguardando revisão. Abrir central.`);

      adminBloqueadas.textContent =
        resumo.bloqueadas ?? 0;
    }
  );


  // Estatísticas
  socket.on(
    "estatisticas_admin",
    (dados) => {
      if (!dados) {
        return;
      }

      dashboardStats.receber(dados);
    }
  );


  // Usuários
  socket.on("lista_usuarios_admin", pagUsuarios.receber);


  socket.on(
    "resultado_usuarios_admin",
    (resultado) => {
      if (
        resultado &&
        !resultado.sucesso
      ) {
        mostrarMensagem(
          mensagemStatusUsuario,
          resultado.mensagem,
          false
        );
      }
    }
  );


  socket.on(
    "resultado_status_usuario",
    (resultado) => {
      if (!resultado) {
        return;
      }

      mostrarMensagem(
        mensagemStatusUsuario,
        resultado.mensagem,
        resultado.sucesso
      );


      if (resultado.sucesso) {
        pagUsuarios.solicitar();

        socket.emit(
          "obter_resumo_admin"
        );
      }
    }
  );


  // Transações
  socket.on("lista_transacoes_admin", receberPagina);


  socket.on(
    "resultado_transacoes_admin",
    (resultado) => {
      if (
        resultado &&
        !resultado.sucesso
      ) {
        mostrarMensagem(
          mensagemRevisao,
          resultado.mensagem,
          false
        );
      }
    }
  );


  // Revisão
  socket.on(
    "resultado_revisao",
    (resultado) => {
      if (!resultado) {
        return;
      }

      $("tra_revisao_confirmar").disabled = false;
      $("tra_revisao_cancelar").disabled = false;
      if (resultado.sucesso) {
        if ($("tra_revisao_dialog").open) $("tra_revisao_dialog").close();
      } else if ($("tra_revisao_dialog").open) {
        $("tra_revisao_erro").textContent = resultado.mensagem;
      }
      mostrarMensagem(
        mensagemRevisao,
        resultado.mensagem,
        resultado.sucesso
      );


      if (resultado.sucesso) {
        solicitarPagina();

        socket.emit(
          "obter_resumo_admin"
        );

        dashboardStats.solicitar();
      }
    }
  );


  // Lista de risco
  socket.on("resultado_lista_risco", receberResultadoListaRisco);

  socket.on("lista_risco_atualizada", pagRisco.receber);
  socket.on("lista_auditoria_admin", pagAuditoria.receber);
  socket.on("resumo_admin", () => {
    if (state.usuarioAtual?.tipo_usuario === "ADMIN" && !$("admin_auditoria").classList.contains("oculto")) pagAuditoria.solicitar();
  });
}

export { registrarEventosSocket };
