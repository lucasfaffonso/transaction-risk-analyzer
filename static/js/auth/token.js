// token — auth.
import { socket } from "../socket.js";



const CHAVE_TOKEN_SESSAO = "transaction_risk_token_sessao";

function salvarTokenSessao(token) {
  if (
    typeof token !== "string" ||
    !token
  ) {
    return;
  }

  sessionStorage.setItem(
    CHAVE_TOKEN_SESSAO,
    token
  );
}

function obterTokenSessao() {
  return sessionStorage.getItem(
    CHAVE_TOKEN_SESSAO
  );
}

function removerTokenSessao() {
  sessionStorage.removeItem(
    CHAVE_TOKEN_SESSAO
  );
}

function tentarRestaurarSessao() {
  const tokenSessao = obterTokenSessao();

  if (!tokenSessao) {
    return;
  }

  socket.emit(
    "restaurar_sessao",
    {
      token_sessao: tokenSessao
    }
  );
}

function solicitarLogout() {
  socket.emit(
    "logout",
    {
      token_sessao: obterTokenSessao()
    }
  );
}

export { obterTokenSessao, removerTokenSessao, salvarTokenSessao, solicitarLogout, tentarRestaurarSessao };
