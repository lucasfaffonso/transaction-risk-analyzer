// estatisticas — admin.
import { adminEstAlerta, adminEstAnalise, adminEstAprovadas, adminEstBloqueadas, adminEstTotal, adminRevisoes, adminRevisoesAprovadas, adminRevisoesBloqueadas, adminRiscoAlto, adminRiscoBaixo, adminRiscoCritico, adminRiscoMedio, adminScoreMedio, adminTicketMedio, adminValorTotal, painelAdmin } from "./elementos.js";
import { criarEstatisticasPainel } from "../estatisticas.js";
import { socket } from "../socket.js";
import { $, formatarMoeda } from "../utils.js";



const dashboardStats = criarEstatisticasPainel("admin", socket, () => !$("admin_estatisticas").classList.contains("oculto") && !painelAdmin.classList.contains("oculto"), preencherEstatisticasAdmin);

function preencherEstatisticasAdmin(
  dados
) {
  adminEstTotal.textContent =
    dados.total ?? 0;

  adminEstAprovadas.textContent =
    dados.aprovadas ?? 0;

  adminEstAlerta.textContent =
    dados.aprovadas_alerta ?? 0;

  adminEstAnalise.textContent =
    dados.em_analise ?? 0;

  adminEstBloqueadas.textContent =
    dados.bloqueadas ?? 0;


  adminRiscoBaixo.textContent =
    dados.risco_baixo ?? 0;

  adminRiscoMedio.textContent =
    dados.risco_medio ?? 0;

  adminRiscoAlto.textContent =
    dados.risco_alto ?? 0;

  adminRiscoCritico.textContent =
    dados.risco_critico ?? 0;


  adminRevisoes.textContent =
    dados.revisoes ?? 0;

  adminRevisoesAprovadas.textContent =
    dados.revisoes_aprovadas ?? 0;

  adminRevisoesBloqueadas.textContent =
    dados.revisoes_bloqueadas ?? 0;


  adminValorTotal.textContent =
    formatarMoeda(
      dados.valor_total
    );

  adminTicketMedio.textContent =
    formatarMoeda(
      dados.ticket_medio
    );

  adminScoreMedio.textContent =
    dados.score_medio ?? 0;
}

export { dashboardStats };
