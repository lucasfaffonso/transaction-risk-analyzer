// auditoria — admin.
import { criarPaginadorAdmin } from "./paginador.js";
import { criarCelulaPrivada } from "../privacidade.js";
import { $, criarCelula } from "../utils.js";



const pagAuditoria = criarPaginadorAdmin("auditoria", "listar_auditoria_admin", "registros", renderizarAuditoria);

function celulaAuditoriaDupla(principal, secundario) {
  const td = document.createElement("td");
  const forte = document.createElement("span");
  forte.className = "tra-audit-principal";
  forte.textContent = principal;
  td.append(forte);
  if (secundario) {
    const sub = document.createElement("span");
    sub.className = "tra-audit-secundario";
    sub.textContent = secundario;
    td.append(sub);
  }
  return td;
}

function renderizarAuditoria(itens) {
  const lista = $("tra_auditoria_lista");
  lista.replaceChildren();
  if (!itens.length) {
    const linha = document.createElement("tr");
    const td = criarCelula("Nenhuma operação registrada até o momento.");
    td.colSpan = 5;
    td.className = "tra-audit-vazio";
    linha.append(td);
    lista.append(linha);
    return;
  }
  const acoes = new Map([
    ["APROVOU", ["Aprovou", "aprovar"]],
    ["BLOQUEOU", ["Bloqueou", "bloquear"]],
    ["ENVIOU", ["Enviou", "neutro"]],
    ["ADICIONOU", ["Adicionou", "neutro"]],
    ["REMOVEU", ["Removeu", "neutro"]],
    ["ALTEROU STATUS", ["Alterou status", "neutro"]]
  ]);
  const entidades = new Map([["TRANSAÇÃO", "Transação"], ["USUÁRIO", "Usuário"], ["LISTA DE RISCO", "Lista de risco"]]);
  for (const item of itens) {
    const linha = document.createElement("tr");
    const [data, ...hora] = String(item.data_hora || "—").split(" ");
    const dataTd = celulaAuditoriaDupla(data, hora.join(" "));
    const responsavel = celulaAuditoriaDupla(item.responsavel || "Usuário", item.usuario_id == null ? "" : `ID #${item.usuario_id}`);
    const acao = document.createElement("td");
    const selo = document.createElement("span");
    const [rotulo, estilo] = acoes.get(item.acao) || [String(item.acao || "—"), "neutro"];
    selo.className = `tra-audit-acao tra-audit-${estilo}`;
    selo.textContent = rotulo;
    acao.append(selo);
    const registro = celulaAuditoriaDupla(entidades.get(item.entidade) || String(item.entidade || "Registro"), item.registro_id == null ? "" : `#${item.registro_id}`);
    // Preserva o mecanismo de privacidade existente, inclusive para justificativas livres.
    const detalhe = criarCelulaPrivada(item.detalhe || "-");
    detalhe.classList.add("tra-audit-detalhe");
    const colunas = [dataTd, responsavel, acao, registro, detalhe];
    const rotulos = ["Data e hora", "Responsável", "Ação", "Registro", "Detalhe / justificativa"];
    colunas.forEach((td, i) => {td.dataset.rotulo = rotulos[i]; linha.append(td);});
    lista.append(linha);
  }
}

export { pagAuditoria };
