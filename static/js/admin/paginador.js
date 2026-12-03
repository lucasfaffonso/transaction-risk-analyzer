// paginador — admin.
import { socket } from "../socket.js";
import { state } from "../state.js";
import { $ } from "../utils.js";



function criarPaginadorAdmin(prefixo, evento, rotulo, renderizar) {
  const tamanho = $(`${prefixo}_pag_tamanho`);
  const info = $(`${prefixo}_pag_info`);
  const numero = $(`${prefixo}_pag_numero`);
  const anterior = $(`${prefixo}_pag_anterior`);
  const proximo = $(`${prefixo}_pag_proximo`);
  let pagina = 1, paginas = 1, sequencia = 0, timer;
  const adminLogado = () => state.usuarioAtual?.tipo_usuario === "ADMIN";

  function solicitar(destino = pagina) {
    if (!adminLogado()) return;
    clearTimeout(timer);
    const requisicao = ++sequencia;
    pagina = Math.max(1, destino);
    info.textContent = "Carregando...";
    anterior.disabled = proximo.disabled = true;
    socket.emit(evento, {pagina, tamanho: Number(tamanho.value), requisicao});
    timer = setTimeout(() => {
      if (requisicao === sequencia) {
        info.textContent = "Não foi possível carregar. Reabra a aba para tentar novamente.";
      }
    }, 15000);
  }

  function receber(resultado) {
    if (!adminLogado() || !resultado || resultado.requisicao !== sequencia || !Array.isArray(resultado.itens)) return;
    clearTimeout(timer);
    pagina = resultado.pagina;
    paginas = resultado.paginas;
    renderizar(resultado.itens);
    const inicio = resultado.total ? (pagina - 1) * resultado.tamanho + 1 : 0;
    const fim = inicio ? inicio + resultado.itens.length - 1 : 0;
    info.textContent = `Exibindo ${inicio}–${fim} de ${resultado.total} ${rotulo}`;
    numero.textContent = `${pagina} / ${paginas}`;
    anterior.disabled = pagina <= 1;
    proximo.disabled = pagina >= paginas;
  }

  function registrar() {
    tamanho.addEventListener("change", () => solicitar(1));
    anterior.addEventListener("click", () => solicitar(pagina - 1));
    proximo.addEventListener("click", () => solicitar(pagina + 1));
  }

  function limpar() {
    clearTimeout(timer);
    ++sequencia;
    pagina = paginas = 1;
    tamanho.value = "10";
    info.textContent = "";
    numero.textContent = "1 / 1";
    anterior.disabled = proximo.disabled = true;
  }
  return {solicitar, receber, registrar, limpar};
}

export { criarPaginadorAdmin };
