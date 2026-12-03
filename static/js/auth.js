// Coordenação e inicialização — auth.
import { localizarCampoCadastro, registrarEventosCadastro, restaurarFormularioCadastro } from "./auth/cadastro.js";
import { cadastroDocumento, cadastroTipoPessoa, formLogin, labelCadastroDocumento, mensagemCadastro, mensagemLogin } from "./auth/elementos.js";
import { limparErrosLogin, registrarEventosLogin } from "./auth/login.js";
import { mostrarLogin, registrarEventosNavegacao, registrarVisibilidadeSenhas } from "./auth/telas.js";
import { obterTokenSessao, removerTokenSessao, salvarTokenSessao, tentarRestaurarSessao } from "./auth/token.js";
import { socket } from "./socket.js";
import { atualizarCampoDocumento, limparMensagem, mostrarErro, mostrarMensagem } from "./utils.js";

export { mostrarLogin, mostrarCadastro } from "./auth/telas.js";

let aoAutenticar = null;

let aoSair = null;

function registrarEventosSocket() {
  socket.on("sessao_encerrada", () => {
    removerTokenSessao();
    if (typeof aoSair === "function") aoSair();
    mostrarLogin();
  });
  socket.on(
    "connect",
    tentarRestaurarSessao
  );


  socket.on(
    "resultado_verificacao_cadastro",
    (resultado) => {
      if (!resultado) {
        return;
      }

      if (resultado.disponivel) {
        return;
      }

      const campo =
        localizarCampoCadastro(
          resultado.campo
        );

      if (campo) {
        mostrarErro(
          campo,
          resultado.mensagem
        );
      }
    }
  );


  socket.on(
    "resultado_cadastro",
    (resultado) => {
      if (!resultado) {
        return;
      }

      if (!resultado.sucesso) {
        const campo =
          resultado.campo
            ? localizarCampoCadastro(
                resultado.campo
              )
            : null;

        if (campo) {
          mostrarErro(
            campo,
            resultado.mensagem
          );
        } else {
          mostrarMensagem(
            mensagemCadastro,
            resultado.mensagem,
            false
          );
        }

        return;
      }

      restaurarFormularioCadastro();

      salvarTokenSessao(
        resultado.token_sessao
      );

      if (typeof aoAutenticar === "function") {
        aoAutenticar(
          resultado.usuario
        );
      }
    }
  );


  socket.on(
    "resultado_login",
    (resultado) => {
      limparMensagem(
        mensagemLogin
      );

      if (
        !resultado ||
        !resultado.sucesso
      ) {
        mostrarMensagem(
          mensagemLogin,
          resultado?.mensagem ||
            "Não foi possível realizar o login.",
          false
        );

        return;
      }

      formLogin.reset();
      limparErrosLogin();

      salvarTokenSessao(
        resultado.token_sessao
      );

      if (typeof aoAutenticar === "function") {
        aoAutenticar(
          resultado.usuario
        );
      }
    }
  );


  socket.on(
    "resultado_restaurar_sessao",
    (resultado) => {
      if (
        !resultado ||
        !resultado.sucesso
      ) {
        removerTokenSessao();

        if (typeof aoSair === "function") {
          aoSair();
        }

        mostrarLogin();

        return;
      }

      if (typeof aoAutenticar === "function") {
        aoAutenticar(
          resultado.usuario
        );
      }
    }
  );


  socket.on(
    "resultado_logout",
    (resultado) => {
      if (
        !resultado ||
        !resultado.sucesso
      ) {
        return;
      }

      removerTokenSessao();

      restaurarFormularioCadastro();

      formLogin.reset();
      limparErrosLogin();

      limparMensagem(
        mensagemLogin
      );

      if (typeof aoSair === "function") {
        aoSair();
      }

      mostrarLogin();
    }
  );
}

function inicializarAutenticacao({
  onAuthenticated,
  onLogout
} = {}) {
  aoAutenticar = onAuthenticated;
  aoSair = onLogout;

  registrarVisibilidadeSenhas();
  registrarEventosLogin();
  registrarEventosCadastro();
  registrarEventosNavegacao();
  registrarEventosSocket();

  const tokenSessao = obterTokenSessao();

  if (tokenSessao) {
    if (socket.connected) {
      tentarRestaurarSessao();
    }
  } else {
    mostrarLogin();
  }

  atualizarCampoDocumento(
    cadastroTipoPessoa.value,
    labelCadastroDocumento,
    cadastroDocumento,
    true
  );
}

export { inicializarAutenticacao };
