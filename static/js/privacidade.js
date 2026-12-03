// TRA: privacidade visual v2
// Exclusivamente apresentação. Não é controle de acesso nem anonimização.
let oculto = true;
let dados = new WeakMap();
function mascarar(valor) {
  if (/^\d{3}\.\d{3}\.\d{3}-\d{2}$/.test(valor)) return "***.***.***-**";
  if (/^\d{2}\.\d{3}\.\d{3}\/\d{4}-\d{2}$/.test(valor)) return "**.***.***/****-**";
  if (/^\(\d{2}\) \d{4,5}-\d{4}$/.test(valor)) return valor.replace(/\d/g, "*");
  if (valor.includes("@")) return "******@******";
  return "••••••••";
}

function renderizar(elemento, registro) {
  elemento.textContent = registro.prefixo + (oculto && registro.valor && registro.valor !== "-" ? mascarar(registro.valor) : registro.valor);
}

export function definirDadoPrivado(elemento, valor, prefixo = "") {
  if (!elemento) return;
  const registro = { valor: String(valor ?? ""), prefixo };
  dados.set(elemento, registro);
  elemento.setAttribute("data-dado-privado", "");
  renderizar(elemento, registro);
}

export function criarCelulaPrivada(valor) {
  const td = document.createElement("td");
  definirDadoPrivado(td, valor);
  return td;
}

function atualizar() {
  document.body.classList.toggle("privacidade-ativa", oculto);
  document.querySelectorAll("[data-dado-privado]").forEach(elemento => {
    const registro = dados.get(elemento);
    if (registro) renderizar(elemento, registro);
  });
  document.querySelectorAll("[data-alternar-privacidade]").forEach(botao => {
    botao.setAttribute("aria-pressed", String(oculto));
    botao.title = oculto ? "Mostrar dados pessoais" : "Ocultar dados pessoais";
    botao.setAttribute("aria-label", botao.title);
  });
}

export function reiniciarPrivacidade() {
  oculto = true;
  atualizar();
  // Evita restaurar dados do usuário anterior em elementos reaproveitados.
  document.querySelectorAll("[data-dado-privado]").forEach(elemento => {
    elemento.textContent = "";
    elemento.removeAttribute("data-dado-privado");
  });
  dados = new WeakMap();
}

export function inicializarPrivacidade() {
  document.querySelectorAll("[data-alternar-privacidade]").forEach(botao => {
    botao.addEventListener("click", () => {
      oculto = !oculto;
      atualizar();
    });
  });
  atualizar();
}
