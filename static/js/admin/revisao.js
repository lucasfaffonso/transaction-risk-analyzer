// revisao — admin.
import { socket } from "../socket.js";
import { $ } from "../utils.js";



let revisaoPendente = null;

function revisarTransacao(transacaoId, decisao) {
  if (revisaoPendente) return;
  revisaoPendente = {transacao_id: transacaoId, decisao};
  $("tra_revisao_titulo").textContent = `${decisao === "APROVAR" ? "Aprovar" : "Bloquear"} transação #${transacaoId}`;
  $("tra_revisao_form").reset();
  $("tra_revisao_erro").textContent = "";
  $("tra_revisao_confirmar").disabled = false;
  $("tra_revisao_cancelar").disabled = false;
  $("tra_revisao_dialog").showModal();
  $("tra_revisao_justificativa").focus();
}

function registrarRevisao() {
  const dialog = $("tra_revisao_dialog");
  $("tra_revisao_cancelar").addEventListener("click", () => dialog.close());
  dialog.addEventListener("cancel", e => { if ($("tra_revisao_confirmar").disabled) e.preventDefault(); });
  socket.on("disconnect", () => {
    if (dialog.open) {
      $("tra_revisao_confirmar").disabled = false;
      $("tra_revisao_cancelar").disabled = false;
      $("tra_revisao_erro").textContent = "Conexão perdida. Confira o status antes de tentar novamente.";
    }
  });
  dialog.addEventListener("close", () => { revisaoPendente = null; $("tra_revisao_form").reset(); });
  $("tra_revisao_form").addEventListener("submit", e => {
    e.preventDefault();
    if (!revisaoPendente || $("tra_revisao_confirmar").disabled) return;
    const justificativa = $("tra_revisao_justificativa").value.trim();
    if (justificativa.length < 3) { $("tra_revisao_erro").textContent = "Informe a justificativa."; return; }
    $("tra_revisao_confirmar").disabled = true;
    $("tra_revisao_cancelar").disabled = true;
    socket.emit("revisar_transacao", {...revisaoPendente, justificativa});
  });
}

export { registrarRevisao, revisarTransacao };
