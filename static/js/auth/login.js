// login — auth.
import { formLogin, loginEmail, loginSenha, mensagemLogin } from "./elementos.js";
import { socket } from "../socket.js";
import { limparErro, limparMensagem } from "../utils.js";
import { validarEmail, validarObrigatorio } from "../validators.js";



function limparErrosLogin() {
  limparErro(loginEmail);
  limparErro(loginSenha);
}

function enviarLogin(event) {
  event.preventDefault();

  limparMensagem(mensagemLogin);

  const emailValido =
    validarEmail(loginEmail);

  const senhaValida =
    validarObrigatorio(
      loginSenha,
      "Informe a senha."
    );

  if (
    !emailValido ||
    !senhaValida
  ) {
    return;
  }

  socket.emit(
    "login",
    {
      email: loginEmail.value.trim(),
      senha: loginSenha.value
    }
  );
}

function registrarEventosLogin() {
  formLogin.addEventListener(
    "submit",
    enviarLogin
  );

  loginEmail.addEventListener(
    "blur",
    () => validarEmail(loginEmail)
  );

  loginSenha.addEventListener(
    "blur",
    () => validarObrigatorio(
      loginSenha,
      "Informe a senha."
    )
  );

  [
    loginEmail,
    loginSenha
  ].forEach(
    (campo) => {
      campo.addEventListener(
        "input",
        () => limparErro(campo)
      );
    }
  );
}

export { limparErrosLogin, registrarEventosLogin };
