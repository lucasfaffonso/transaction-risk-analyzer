// estatisticas — lojista.
import { criarEstatisticasPainel } from "../estatisticas.js";
import { lojistaEstAlerta, lojistaEstAnalise, lojistaEstAprovadas, lojistaEstBloqueadas, lojistaEstTotal, lojistaRiscoAlto, lojistaRiscoBaixo, lojistaRiscoCritico, lojistaRiscoMedio, lojistaScoreMedio, lojistaTicketMedio, lojistaValorTotal, painelLojista } from "./elementos.js";
import { socket } from "../socket.js";
import { $, formatarMoeda } from "../utils.js";



const dashboardStats = criarEstatisticasPainel("lojista", socket, () => !$("lojista_estatisticas").classList.contains("oculto") && !painelLojista.classList.contains("oculto"), preencherEstatisticasLojista);

function preencherEstatisticasLojista(
  dados
) {
  lojistaEstTotal.textContent =
    dados.total ?? 0;

  lojistaEstAprovadas.textContent =
    dados.aprovadas ?? 0;

  lojistaEstAlerta.textContent =
    dados.aprovadas_alerta ?? 0;

  lojistaEstAnalise.textContent =
    dados.em_analise ?? 0;

  lojistaEstBloqueadas.textContent =
    dados.bloqueadas ?? 0;


  lojistaRiscoBaixo.textContent =
    dados.risco_baixo ?? 0;

  lojistaRiscoMedio.textContent =
    dados.risco_medio ?? 0;

  lojistaRiscoAlto.textContent =
    dados.risco_alto ?? 0;

  lojistaRiscoCritico.textContent =
    dados.risco_critico ?? 0;


  lojistaValorTotal.textContent =
    formatarMoeda(
      dados.valor_total
    );

  lojistaTicketMedio.textContent =
    formatarMoeda(
      dados.ticket_medio
    );

  lojistaScoreMedio.textContent =
    dados.score_medio ?? 0;
}

export { dashboardStats };
