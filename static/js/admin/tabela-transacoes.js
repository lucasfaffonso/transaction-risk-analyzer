import { adminListaTransacoes, adminNenhumaTransacao } from "./elementos.js";
import { revisarTransacao } from "./revisao.js";
import { abrirDetalhesTransacao } from "../modal.js";
import { criarBotao } from "../utils.js";
import { renderizarTabelaTransacoes } from "../components/tabela-transacoes.js";

function criarAcao(transacao) {
  const acao =
    document.createElement(
      "td"
    );

  const container =
    document.createElement(
      "div"
    );

  container.className =
    "acoes-transacao";


  container.appendChild(
    criarBotao(
      "Detalhes",
      "botao-detalhes",
      () => {
        abrirDetalhesTransacao(
          transacao,
          true
        );
      }
    )
  );


  if (
    transacao.status_automatico ===
      "EM ANÁLISE" &&
    !transacao.revisada
  ) {
    container.append(
      criarBotao(
        "Aprovar",
        "botao-aprovar",
        () => {
          revisarTransacao(
            transacao.transacao_id,
            "APROVAR"
          );
        }
      ),

      criarBotao(
        "Bloquear",
        "botao-bloquear",
        () => {
          revisarTransacao(
            transacao.transacao_id,
            "BLOQUEAR"
          );
        }
      )
    );
  } else if (
    transacao.revisada
  ) {
    const texto =
      document.createElement(
        "span"
      );

    texto.className =
      "texto-revisado";

    texto.textContent =
      transacao.decisao_revisao
        ? `Revisada: ${transacao.decisao_revisao}`
        : "Revisada";

    container.appendChild(
      texto
    );
  }


  acao.appendChild(
    container
  );
  return acao;
}

export function renderizarTransacoesAdmin(transacoes) {
  renderizarTabelaTransacoes(transacoes, {lista: adminListaTransacoes, vazio: adminNenhumaTransacao, admin: true, criarAcao});
}
