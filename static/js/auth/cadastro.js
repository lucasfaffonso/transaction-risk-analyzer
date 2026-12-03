// cadastro — auth.
import { cadastroConfirmarSenha, cadastroDocumento, cadastroEmail, cadastroNome, cadastroSenha, cadastroTelefone, cadastroTipoPessoa, formCadastro, labelCadastroDocumento, mensagemCadastro } from "./elementos.js";
import { socket } from "../socket.js";
import { $, atualizarCampoDocumento, limparErro, limparMensagem } from "../utils.js";
import { validarConfirmacaoSenha, validarDocumento, validarEmail, validarObrigatorio, validarSenha, validarTelefone } from "../validators.js";



function limparErrosCadastro() {
  [
    cadastroNome,
    cadastroDocumento,
    cadastroEmail,
    cadastroTelefone,
    cadastroSenha,
    cadastroConfirmarSenha
  ].forEach(limparErro);
}

function restaurarFormularioCadastro() {
  formCadastro.reset();

  limparErrosCadastro();
  limparMensagem(mensagemCadastro);

  cadastroTipoPessoa.value = "PF";

  atualizarCampoDocumento(
    "PF",
    labelCadastroDocumento,
    cadastroDocumento,
    true
  );
}

function localizarCampoCadastro(nomeCampo) {
  const campos = {
    nome: cadastroNome,
    cadastro_nome: cadastroNome,

    documento: cadastroDocumento,
    cadastro_documento: cadastroDocumento,

    email: cadastroEmail,
    cadastro_email: cadastroEmail,

    telefone: cadastroTelefone,
    cadastro_telefone: cadastroTelefone,

    senha: cadastroSenha,
    cadastro_senha: cadastroSenha,

    confirmar_senha: cadastroConfirmarSenha,
    cadastro_confirmar_senha: cadastroConfirmarSenha
  };

  return campos[nomeCampo] || $(nomeCampo);
}

function enviarCadastro(event) {
  event.preventDefault();

  limparMensagem(mensagemCadastro);

  const validacoes = [
    validarObrigatorio(
      cadastroNome,
      "Informe o nome."
    ),

    validarDocumento(
      cadastroDocumento,
      cadastroTipoPessoa.value
    ),

    validarEmail(
      cadastroEmail
    ),

    validarTelefone(
      cadastroTelefone
    ),

    validarSenha(
      cadastroSenha
    ),

    validarConfirmacaoSenha(
      cadastroSenha,
      cadastroConfirmarSenha
    )
  ];

  if (validacoes.includes(false)) {
    return;
  }

  socket.emit(
    "cadastrar_usuario",
    {
      nome:
        cadastroNome.value.trim(),

      tipo_pessoa:
        cadastroTipoPessoa.value,

      documento:
        cadastroDocumento.value,

      email:
        cadastroEmail.value.trim(),

      telefone:
        cadastroTelefone.value,

      senha:
        cadastroSenha.value
    }
  );
}

function verificarDocumentoCadastro() {
  if (
    !validarDocumento(
      cadastroDocumento,
      cadastroTipoPessoa.value
    )
  ) {
    return;
  }

  socket.emit(
    "verificar_campo_cadastro",
    {
      campo: "documento",
      valor: cadastroDocumento.value
    }
  );
}

function verificarEmailCadastro() {
  if (!validarEmail(cadastroEmail)) {
    return;
  }

  socket.emit(
    "verificar_campo_cadastro",
    {
      campo: "email",
      valor: cadastroEmail.value.trim()
    }
  );
}

function registrarEventosCadastro() {
  formCadastro.addEventListener(
    "submit",
    enviarCadastro
  );

  cadastroNome.addEventListener(
    "blur",
    () => validarObrigatorio(
      cadastroNome,
      "Informe o nome."
    )
  );

  cadastroDocumento.addEventListener(
    "blur",
    verificarDocumentoCadastro
  );

  cadastroEmail.addEventListener(
    "blur",
    verificarEmailCadastro
  );

  cadastroTelefone.addEventListener(
    "blur",
    () => validarTelefone(
      cadastroTelefone
    )
  );

  cadastroSenha.addEventListener(
    "blur",
    () => validarSenha(
      cadastroSenha
    )
  );

  cadastroConfirmarSenha.addEventListener(
    "blur",
    () => validarConfirmacaoSenha(
      cadastroSenha,
      cadastroConfirmarSenha
    )
  );

  [
    cadastroNome,
    cadastroDocumento,
    cadastroEmail,
    cadastroTelefone,
    cadastroSenha,
    cadastroConfirmarSenha
  ].forEach(
    (campo) => {
      campo.addEventListener(
        "input",
        () => limparErro(campo)
      );
    }
  );

  cadastroTipoPessoa.addEventListener(
    "change",
    () => {
      cadastroDocumento.value = "";

      atualizarCampoDocumento(
        cadastroTipoPessoa.value,
        labelCadastroDocumento,
        cadastroDocumento,
        true
      );
    }
  );
}

export { limparErrosCadastro, localizarCampoCadastro, registrarEventosCadastro, restaurarFormularioCadastro };
