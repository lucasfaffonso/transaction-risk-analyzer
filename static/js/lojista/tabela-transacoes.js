import { listaTransacoes, nenhumaTransacao } from "./elementos.js";
import { abrirDetalhesTransacao } from "../modal.js";
import { criarBotao } from "../utils.js";
import { renderizarTabelaTransacoes } from "../components/tabela-transacoes.js";

function criarAcao(transacao) {
  const acao =
    document.createElement("td");

  acao.appendChild(
    criarBotao(
      "Detalhes",
      "botao-detalhes",
      () => {
        abrirDetalhesTransacao(
          transacao,
          false
        );
      }
    )
  );
  return acao;
}

export function renderizarTransacoes(transacoes) {
  renderizarTabelaTransacoes(transacoes, {lista: listaTransacoes, vazio: nenhumaTransacao, admin: false, criarAcao});
}
