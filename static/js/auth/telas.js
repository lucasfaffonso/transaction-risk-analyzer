// telas — auth.
import { limparErrosCadastro } from "./cadastro.js";
import { aplicacao, botaoAbrirCadastro, botaoAbrirLogin, botaoSair, formCadastro, formLogin, mensagemCadastro, mensagemLogin, telaCadastro, telaLogin } from "./elementos.js";
import { limparErrosLogin } from "./login.js";
import { solicitarLogout } from "./token.js";
import { $, limparMensagem } from "../utils.js";



function definirVisibilidadeSenha(botao, visivel) {
  const campo = $(botao.getAttribute("aria-controls"));
  if (!campo) return;
  campo.type = visivel ? "text" : "password";
  botao.setAttribute("aria-pressed", String(visivel));
  const descricao = visivel ? "Ocultar senha" : "Mostrar senha";
  botao.setAttribute("title", descricao);
}

function ocultarSenhas() {
  document.querySelectorAll(".auth-card .alternar-senha").forEach(
    (botao) => definirVisibilidadeSenha(botao, false)
  );
}

function registrarVisibilidadeSenhas() {
  document.querySelectorAll(".auth-card .alternar-senha").forEach((botao) => {
    botao.addEventListener("click", () => {
      definirVisibilidadeSenha(botao, botao.getAttribute("aria-pressed") !== "true");
    });
  });
  [formLogin, formCadastro].forEach((formulario) => {
    formulario.addEventListener("reset", ocultarSenhas);
  });
  ocultarSenhas();
}

function mostrarLogin() {
  ocultarSenhas();
  telaLogin.classList.remove("oculto");
  telaCadastro.classList.add("oculto");
  aplicacao.classList.add("oculto");

  limparMensagem(mensagemCadastro);
}

function mostrarCadastro() {
  ocultarSenhas();
  telaLogin.classList.add("oculto");
  telaCadastro.classList.remove("oculto");
  aplicacao.classList.add("oculto");

  limparMensagem(mensagemLogin);
}

function registrarEventosNavegacao() {
  botaoAbrirCadastro.addEventListener(
    "click",
    () => {
      limparMensagem(mensagemLogin);
      limparErrosLogin();

      mostrarCadastro();
    }
  );

  botaoAbrirLogin.addEventListener(
    "click",
    () => {
      limparMensagem(mensagemCadastro);
      limparErrosCadastro();

      mostrarLogin();
    }
  );

  botaoSair.addEventListener(
    "click",
    solicitarLogout
  );
}

export { mostrarCadastro, mostrarLogin, registrarEventosNavegacao, registrarVisibilidadeSenhas };
