// Renderização compartilhada; cada perfil define suas ações específicas.
import { criarCelulaPrivada } from "../privacidade.js";
import { aplicarClasseRisco, criarBadgeOrigem, criarCelula, formatarDocumento, formatarMoeda } from "../utils.js";

export function renderizarTabelaTransacoes(transacoes, {lista, vazio, admin = false, criarAcao}) {
  lista.innerHTML = "";
  vazio.style.display = transacoes.length ? "none" : "block";
  for (const transacao of transacoes) {
    const linha = document.createElement("tr");
    const origem = document.createElement("td");
    origem.appendChild(criarBadgeOrigem(transacao.origem || "WEB"));
    const risco = criarCelula(transacao.nivel_risco);
    aplicarClasseRisco(risco, transacao.nivel_risco);
    const acao = criarAcao(transacao);
    linha.append(
      criarCelula(transacao.transacao_id),
      criarCelula(transacao.pedido_id || "-"),
      criarCelula(transacao.data_hora),
      ...(admin ? [criarCelula(transacao.lojista_nome)] : []),
      criarCelula(transacao.comprador_nome),
      criarCelulaPrivada(formatarDocumento(transacao.comprador_documento)),
      criarCelula(formatarMoeda(transacao.valor)),
      criarCelula(transacao.forma_pagamento),
      ...(admin ? [origem, criarCelula(transacao.pontuacao_risco), risco, criarCelula(transacao.status)] : [risco, criarCelula(transacao.status), origem]),
      acao
    );
    lista.appendChild(linha);
  }
}
