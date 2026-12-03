// lista-risco — admin.
import { formListaRisco, labelRiscoDocumento, listaRiscoTabela, listaRiscoVazia, mensagemListaRisco, riscoDocumento, riscoMotivo, riscoNome, riscoTipoPessoa } from "./elementos.js";
import { criarPaginadorAdmin } from "./paginador.js";
import { criarCelulaPrivada } from "../privacidade.js";
import { socket } from "../socket.js";
import { $, atualizarCampoDocumento, criarBotao, criarCelula, formatarDocumento, limparErro, limparMensagem, mostrarErro, mostrarMensagem } from "../utils.js";
import { validarDocumento, validarObrigatorio } from "../validators.js";



const pagRisco = criarPaginadorAdmin("risco", "listar_lista_risco", "documentos", renderizarListaRisco);

const abrirRisco = $("risco_abrir_formulario");
const confirmarRisco = $("risco_confirmar_adicao");
const cancelarRisco = $("risco_cancelar_adicao");
let operacaoPendente = null;

function definirFormularioRisco(aberto, focar = false) {
  formListaRisco.classList.toggle("oculto", !aberto);
  abrirRisco.setAttribute("aria-expanded", String(aberto));
  abrirRisco.classList.toggle("oculto", aberto);
  if (focar) (aberto ? riscoNome : abrirRisco).focus();
}

function definirOperacaoRisco(operacao) {
  operacaoPendente = operacao;
  const ocupado = Boolean(operacao);
  abrirRisco.disabled = confirmarRisco.disabled = cancelarRisco.disabled = ocupado;
  formListaRisco.setAttribute("aria-busy", String(operacao === "adicionar"));
  formListaRisco.querySelectorAll("input, select").forEach(campo => {
    campo.disabled = operacao === "adicionar";
  });
  listaRiscoTabela.querySelectorAll("button").forEach(botao => {
    botao.disabled = ocupado;
  });
}

function limparFormularioRisco(focar = false) {
  definirOperacaoRisco(null);
  definirFormularioRisco(false, focar);
  formListaRisco.reset();

  riscoTipoPessoa.value = "PF";

  [
    riscoNome,
    riscoDocumento,
    riscoMotivo
  ].forEach(limparErro);

  atualizarCampoDocumento(
    "PF",
    labelRiscoDocumento,
    riscoDocumento
  );
}

function renderizarListaRisco(lista) {
  listaRiscoTabela.innerHTML = "";

  listaRiscoVazia.style.display =
    lista.length
      ? "none"
      : "block";


  lista.forEach(
    (item) => {
      const linha =
        document.createElement(
          "tr"
        );

      const acao =
        document.createElement(
          "td"
        );


      acao.appendChild(
        criarBotao(
          "Remover",
          "botao-remover",
          () => {
            removerDaListaRisco(
              item.risco_id
            );
          }
        )
      );


      linha.append(
        criarCelula(
          item.risco_id
        ),

        criarCelula(
          item.nome
        ),

        criarCelulaPrivada(
          formatarDocumento(
            item.documento
          )
        ),

        criarCelula(
          item.motivo
        ),

        criarCelula(
          item.data_adicao
        ),

        acao
      );


      acao.querySelector("button").disabled = Boolean(operacaoPendente);
      listaRiscoTabela.appendChild(
        linha
      );
    }
  );
}

function enviarListaRisco(event) {
  event.preventDefault();
  if (operacaoPendente || formListaRisco.classList.contains("oculto")) return;

  limparMensagem(
    mensagemListaRisco
  );


  const validacoes = [
    validarObrigatorio(
      riscoNome,
      "Informe o nome."
    ),

    validarDocumento(
      riscoDocumento,
      riscoTipoPessoa.value
    ),

    validarObrigatorio(
      riscoMotivo,
      "Informe o motivo."
    )
  ];


  if (validacoes.includes(false)) {
    return;
  }


  if (!socket.connected) {
    mostrarMensagem(mensagemListaRisco, "Sem conexão. Tente novamente quando reconectar.", false);
    return;
  }
  definirOperacaoRisco("adicionar");
  socket.emit(
    "adicionar_lista_risco",
    {
      nome:
        riscoNome.value.trim(),

      tipo_pessoa:
        riscoTipoPessoa.value,

      documento:
        riscoDocumento.value,

      motivo:
        riscoMotivo.value.trim()
    }
  );
}

function removerDaListaRisco(riscoId) {
  if (operacaoPendente) return;
  if (!socket.connected) {
    mostrarMensagem(mensagemListaRisco, "Sem conexão. Tente novamente quando reconectar.", false);
    return;
  }
  definirOperacaoRisco("remover");
  limparMensagem(
    mensagemListaRisco
  );

  socket.emit(
    "remover_lista_risco",
    {
      risco_id:
        riscoId
    }
  );
}

function receberResultadoListaRisco(resultado) {
  if (!resultado) return;
  const adicionando = operacaoPendente === "adicionar";
  definirOperacaoRisco(null);
  if (!resultado.sucesso) {
    const campo = adicionando && resultado.campo ? $(resultado.campo) : null;
    if (campo && formListaRisco.contains(campo)) {
      mostrarErro(campo, resultado.mensagem);
      limparMensagem(mensagemListaRisco);
      campo.focus();
    } else {
      mostrarMensagem(mensagemListaRisco, resultado.mensagem, false);
    }
    return;
  }
  if (adicionando) limparFormularioRisco(true);
  mostrarMensagem(mensagemListaRisco, resultado.mensagem, true);
  pagRisco.solicitar(adicionando ? 1 : undefined);
}

function registrarEventosListaRisco() {
  abrirRisco.addEventListener("click", () => {
    if (operacaoPendente) return;
    limparMensagem(mensagemListaRisco);
    definirFormularioRisco(true, true);
  });
  cancelarRisco.addEventListener("click", () => {
    if (operacaoPendente) return;
    limparFormularioRisco(true);
    limparMensagem(mensagemListaRisco);
  });
  socket.on("disconnect", () => {
    if (!operacaoPendente) return;
    definirOperacaoRisco(null);
    mostrarMensagem(mensagemListaRisco, "Conexão interrompida. Consulte a lista após reconectar antes de repetir a operação.", false);
  });
  formListaRisco.addEventListener(
    "submit",
    enviarListaRisco
  );


  riscoNome.addEventListener(
    "blur",
    () => validarObrigatorio(
      riscoNome,
      "Informe o nome."
    )
  );


  riscoDocumento.addEventListener(
    "blur",
    () => validarDocumento(
      riscoDocumento,
      riscoTipoPessoa.value
    )
  );


  riscoMotivo.addEventListener(
    "blur",
    () => validarObrigatorio(
      riscoMotivo,
      "Informe o motivo."
    )
  );


  [
    riscoNome,
    riscoDocumento,
    riscoMotivo
  ].forEach(
    (campo) => {
      campo.addEventListener(
        "input",
        () => limparErro(campo)
      );
    }
  );


  riscoTipoPessoa.addEventListener(
    "change",
    () => {
      riscoDocumento.value = "";

      atualizarCampoDocumento(
        riscoTipoPessoa.value,
        labelRiscoDocumento,
        riscoDocumento
      );
    }
  );
}

export { limparFormularioRisco, pagRisco, receberResultadoListaRisco, registrarEventosListaRisco };
