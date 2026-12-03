// Controle compartilhado de filtros, paginação e exportação de transações.
import { socket } from "../socket.js";
import { state } from "../state.js";
import { $ } from "../utils.js";

export function criarControleTransacoes({prefixo, perfil, evento, chaveEstado, renderizar, emRevisao = () => false}) {
  const filtroBusca = $(`filtro_${prefixo}_busca`);
  const filtroRisco = $(`filtro_${prefixo}_risco`);
  const filtroStatus = $(`filtro_${prefixo}_status`);
  const filtroOrigem = $(`filtro_${prefixo}_origem`);

  let paginaAtual = 1, totalPaginas = 1, sequenciaPagina = 0, timerPagina;

  const pagTamanho = $(`${prefixo}_pag_tamanho`);

  const pagInfo = $(`${prefixo}_pag_info`);

  const pagNumero = $(`${prefixo}_pag_numero`);

  const pagAnterior = $(`${prefixo}_pag_anterior`);

  const pagProximo = $(`${prefixo}_pag_proximo`);

  const filtroInicio = $(`${prefixo}_filtro_inicio`);

  const filtroFim = $(`${prefixo}_filtro_fim`);

  const filtroOrdem = $(`${prefixo}_filtro_ordem`);

  const avisoFiltros = $(`${prefixo}_aviso_filtros`);

  const botaoCSV = $(`${prefixo}_exportar_csv`);

  const botaoFiltrosAvancados = $(`${prefixo}_alternar_filtros`);

  const painelFiltrosAvancados = $(`${prefixo}_filtros_avancados`);

  const contadorFiltrosAvancados = $(`${prefixo}_contagem_filtros`);

  function definirPainelFiltros(aberto) {
    painelFiltrosAvancados.hidden = !aberto;
    botaoFiltrosAvancados.setAttribute("aria-expanded", String(aberto));
  }

  function atualizarContadorFiltros() {
    const total = [filtroRisco, filtroStatus, filtroOrigem, filtroInicio, filtroFim]
      .filter(campo => campo.value !== "").length + Number(filtroOrdem.value !== "data_desc");
    contadorFiltrosAvancados.textContent = String(total);
    contadorFiltrosAvancados.hidden = total === 0;
    botaoFiltrosAvancados.setAttribute("aria-label", total ? `Filtros avançados (${total} ativos)` : "Filtros avançados");
  }

  function filtrosAvancadosValidos() {
    if (emRevisao()) return true;
    const valido = !filtroInicio.value || !filtroFim.value || filtroInicio.value <= filtroFim.value;
    avisoFiltros.textContent = valido ? "" : "A data inicial deve ser anterior ou igual à final.";
    return valido;
  }

  function obterFiltrosExportacao() {
    return {busca: filtroBusca.value, risco: filtroRisco.value,
      status: filtroStatus.value, origem: filtroOrigem.value,
      inicio: filtroInicio.value, fim: filtroFim.value, ordem: filtroOrdem.value};
  }

  function exportarCSV() {
    if (emRevisao() || !filtrosAvancadosValidos() || !state.usuarioAtual) return;
    const usuarioId = state.usuarioAtual.usuario_id;
    botaoCSV.disabled = true;
    avisoFiltros.textContent = "Preparando CSV...";
    socket.timeout(20000).emit("exportar_transacoes_csv", obterFiltrosExportacao(), (erro, resultado) => {
      botaoCSV.disabled = false;
      if (!state.usuarioAtual || state.usuarioAtual.usuario_id !== usuarioId) return;
      if (erro || !resultado?.sucesso) { avisoFiltros.textContent = resultado?.mensagem || "Não foi possível exportar. Tente novamente."; return; }
      if (!resultado.total) { avisoFiltros.textContent = "Nenhuma transação para exportar."; return; }
      const url = URL.createObjectURL(new Blob(["\uFEFF", resultado.csv], {type: "text/csv;charset=utf-8"}));
      const link = document.createElement("a");
      link.href = url; link.download = "transacoes-" + new Date().toISOString().slice(0,10) + ".csv";
      document.body.appendChild(link); link.click(); link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      avisoFiltros.textContent = `${resultado.total} transações exportadas, sem documentos ou e-mails.`;
    });
  }

  function solicitarPagina(pagina = paginaAtual) {
    if (!filtrosAvancadosValidos()) return;
    clearTimeout(timerPagina);
    if (!state.usuarioAtual || state.usuarioAtual.tipo_usuario !== perfil) return;
    paginaAtual = Math.max(1, pagina);
    const requisicao = ++sequenciaPagina;
    pagInfo.textContent = "Carregando...";
    pagAnterior.disabled = pagProximo.disabled = true;
    const filtros = obterFiltrosExportacao();
    const revisao = emRevisao();
    if (revisao) Object.assign(filtros, {busca: "", risco: "", status: "EM ANÁLISE", origem: "", inicio: "", fim: ""});
    socket.emit(evento, {
      pagina: paginaAtual, tamanho: Number(pagTamanho.value), requisicao,
      ...filtros, ...(perfil === "ADMIN" ? {revisao} : {})
    });
    timerPagina = setTimeout(() => {
      if (requisicao === sequenciaPagina) {
        pagInfo.textContent = "Não foi possível carregar. Reabra a aba Transações para tentar novamente.";
      }
    }, 15000);
  }

  function aplicarFiltros() {
    atualizarContadorFiltros();
    if (emRevisao()) return;
    clearTimeout(timerPagina);
    ++sequenciaPagina;
    paginaAtual = 1;
    pagAnterior.disabled = pagProximo.disabled = true;
    timerPagina = setTimeout(() => solicitarPagina(1), 250);
  }

  function receberPagina(resultado) {
    if (!state.usuarioAtual || state.usuarioAtual.tipo_usuario !== perfil) return;
    if (resultado?.atualizar) {
      if (!$(`${prefixo}_transacoes`).classList.contains("oculto")) solicitarPagina();
      return;
    }
    if (!resultado || resultado.requisicao !== sequenciaPagina || !Array.isArray(resultado.itens)) return;
    clearTimeout(timerPagina);
    paginaAtual = resultado.pagina;
    totalPaginas = resultado.paginas;
    state[chaveEstado] = resultado.itens;
    renderizar(resultado.itens);
    const inicio = resultado.total ? (paginaAtual - 1) * resultado.tamanho + 1 : 0;
    const fim = inicio ? inicio + resultado.itens.length - 1 : 0;
    pagInfo.textContent = `Exibindo ${inicio}–${fim} de ${resultado.total} transações`;
    pagNumero.textContent = `${paginaAtual} / ${totalPaginas}`;
    pagAnterior.disabled = paginaAtual <= 1;
    pagProximo.disabled = paginaAtual >= totalPaginas;
  }

  function limparFiltros() {
    filtroBusca.value = "";
    filtroRisco.value = "";
    filtroStatus.value = "";
    filtroOrigem.value = "";
    filtroInicio.value = filtroFim.value = "";
    filtroOrdem.value = "data_desc";
    avisoFiltros.textContent = "";
    atualizarContadorFiltros();
  }

  function registrarEventosFiltros() {
    botaoFiltrosAvancados.addEventListener("click", () => definirPainelFiltros(painelFiltrosAvancados.hidden));
    atualizarContadorFiltros();
    [filtroInicio, filtroFim, filtroOrdem].forEach(campo => campo.addEventListener("change", () => aplicarFiltros()));
    $(`${prefixo}_limpar_filtros`).addEventListener("click", () => { limparFiltros(); solicitarPagina(1); });
    botaoCSV.addEventListener("click", exportarCSV);
    pagTamanho.addEventListener("change", () => solicitarPagina(1));
    pagAnterior.addEventListener("click", () => solicitarPagina(paginaAtual - 1));
    pagProximo.addEventListener("click", () => solicitarPagina(paginaAtual + 1));
    filtroBusca.addEventListener(
      "input",
      aplicarFiltros
    );

    [
      filtroRisco,
      filtroStatus,
      filtroOrigem
    ].forEach(
      (campo) => {
        campo.addEventListener(
          "change",
          aplicarFiltros
        );
      }
    );
  }

  function reiniciarPaginacao() {
    clearTimeout(timerPagina);
    ++sequenciaPagina;
    paginaAtual = totalPaginas = 1;
    pagTamanho.value = "10";
    pagInfo.textContent = "";
    pagNumero.textContent = "1 / 1";
    pagAnterior.disabled = pagProximo.disabled = true;
  }

  return {definirPainelFiltros, limparFiltros, receberPagina, registrarEventosFiltros, reiniciarPaginacao, solicitarPagina};
}
