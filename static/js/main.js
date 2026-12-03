import { inicializarPrivacidade, reiniciarPrivacidade } from "./privacidade.js";
import { state } from "./state.js";
import { socket } from "./socket.js";
let toastTimer;
function inicializarToasts() {
  const toast = document.createElement("div");
  toast.id = "tra_toast";
  toast.className = "tra-toast";
  toast.setAttribute("role", "status");
  toast.hidden = true;
  document.body.append(toast);
  const eventos = {resultado_revisao:"Revisão registrada.", resultado_status_usuario:"Status atualizado.", resultado_lista_risco:"Lista de risco atualizada.", resultado_analise:"Transação analisada."};
  for (const [evento, mensagem] of Object.entries(eventos)) socket.on(evento, r => {
    if (!state.usuarioAtual || !r?.sucesso) return;
    clearTimeout(toastTimer);
    toast.textContent = mensagem;
    toast.hidden = false;
    toastTimer = setTimeout(() => { toast.hidden = true; }, 3500);
  });
}

import {
  inicializarAutenticacao
} from "./auth.js";

import {
  inicializarModal,
  fecharDetalhesTransacao
} from "./modal.js";

import {
  abrirPainelLojista,
  fecharPainelLojista,
  inicializarLojista
} from "./lojista.js";

import {
  abrirPainelAdmin,
  fecharPainelAdmin,
  inicializarAdmin
} from "./admin.js";

import {
  $
} from "./utils.js";


const telaLogin = $("tela_login");
const telaCadastro = $("tela_cadastro");

const aplicacao = $("aplicacao");

const tituloUsuario = $("titulo_usuario");
const tipoUsuario = $("tipo_usuario");


function esconderAutenticacao() {
  telaLogin.classList.add(
    "oculto"
  );

  telaCadastro.classList.add(
    "oculto"
  );
}


function abrirAplicacao(usuario) {
  if (!usuario) {
    return;
  }

  state.usuarioAtual = usuario;

  esconderAutenticacao();

  fecharPainelLojista();
  fecharPainelAdmin();

  aplicacao.classList.remove(
    "oculto"
  );

  tituloUsuario.textContent = `Olá, ${usuario.nome}`;

  if (
    usuario.tipo_usuario === "ADMIN"
  ) {
    tipoUsuario.textContent =
      "Administrador";

    abrirPainelAdmin(
      usuario
    );

    return;
  }

  tipoUsuario.textContent =
    "Lojista";

  abrirPainelLojista(
    usuario
  );
}


function encerrarAplicacao() {
  document.getElementById("tra_sessoes_dialog").close();
  reiniciarPrivacidade();
  clearTimeout(toastTimer);
  $("tra_toast").hidden = true;
  fecharPainelLojista();
  fecharPainelAdmin();
  fecharDetalhesTransacao();

  state.usuarioAtual = null;
  state.pedidoVerificadoId = null;
  state.transacoesLojista = [];
  state.transacoesAdmin = [];

  tituloUsuario.textContent = "";
  tipoUsuario.textContent = "";

  aplicacao.classList.add(
    "oculto"
  );
}


function inicializarAplicacao() {
  inicializarPrivacidade();
  inicializarSessoes();
  inicializarToasts();
  inicializarModal();

  inicializarLojista();

  inicializarAdmin();

  inicializarAutenticacao({
    onAuthenticated:
      abrirAplicacao,

    onLogout:
      encerrarAplicacao
  });
}


inicializarAplicacao();

function inicializarSessoes() {
  const dialog = $("tra_sessoes_dialog");
  const lista = $("tra_sessoes_lista");
  const msg = $("tra_sessoes_msg");
  const encerrar = $("tra_sessoes_encerrar");
  function carregar() {
    encerrar.disabled = true;
    lista.textContent = "Carregando...";
    socket.timeout(5000).emit("listar_sessoes_web", (erro, r) => {
      if (!dialog.open) return;
      lista.replaceChildren();
      if (erro || !r?.sucesso) { lista.textContent = "Não foi possível consultar as sessões."; return; }
      for (const sessao of r.sessoes) {
        const item = document.createElement("div"); item.className = "tra-sessao-item";
        const titulo = document.createElement("strong"); titulo.textContent = sessao.atual ? "Sessão atual" : "Outra sessão web";
        const detalhe = document.createElement("small"); detalhe.textContent = "Expira em " + sessao.expira_em;
        item.append(titulo, detalhe); lista.append(item);
      }
      encerrar.disabled = !r.sessoes.some(s => !s.atual);
    });
  }
  $("tra_sessoes_abrir").addEventListener("click", () => { msg.textContent = ""; dialog.showModal(); carregar(); });
  $("tra_sessoes_fechar").addEventListener("click", () => dialog.close());
  encerrar.addEventListener("click", () => {
    if (!window.confirm("Encerrar todas as outras sessões web desta conta?")) return;
    encerrar.disabled = true;
    socket.timeout(5000).emit("encerrar_outras_sessoes_web", (erro, r) => {
      if (!dialog.open) return;
      msg.textContent = erro || !r?.sucesso ? "Não foi possível encerrar as sessões." : `${r.total} sessão(ões) encerrada(s).`;
      carregar();
    });
  });
  setInterval(() => {
    if (!state.usuarioAtual || !socket.connected) return;
    const token = sessionStorage.getItem("transaction_risk_token_sessao");
    socket.timeout(5000).emit("verificar_sessao_web", (erro, r) => {
      if (!erro && r?.sucesso === false && state.usuarioAtual && token === sessionStorage.getItem("transaction_risk_token_sessao")) { sessionStorage.removeItem("transaction_risk_token_sessao"); encerrarAplicacao(); $("tela_login").classList.remove("oculto"); }
    });
  }, 60000);
}
