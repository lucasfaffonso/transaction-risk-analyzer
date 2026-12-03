// usuarios — admin.
import { adminListaUsuarios, adminNenhumUsuario, mensagemStatusUsuario } from "./elementos.js";
import { criarPaginadorAdmin } from "./paginador.js";
import { criarCelulaPrivada } from "../privacidade.js";
import { socket } from "../socket.js";
import { criarBotao, criarCelula, formatarDocumento, formatarTelefone, limparMensagem } from "../utils.js";



// Preserva a data civil registrada, sem conversão de fuso horário.
function formatarDataCadastro(valor) {
  const texto = String(valor ?? "").trim();
  const iso = /^(\d{4})-(\d{2})-(\d{2})(?:[T ]|$)/.exec(texto);
  if (iso) return `${iso[3]}/${iso[2]}/${iso[1]}`;
  const brasileira = /^(\d{2}\/\d{2}\/\d{4})(?:[T ]|$)/.exec(texto);
  return brasileira ? brasileira[1] : texto || "—";
}

function renderizarUsuariosAdmin(usuarios) {
  adminListaUsuarios.innerHTML = "";

  adminNenhumUsuario.style.display =
    usuarios.length
      ? "none"
      : "block";


  usuarios.forEach(
    (usuario) => {
      const linha = document.createElement(
        "tr"
      );


      const status = document.createElement(
        "td"
      );

      const statusTexto =
        document.createElement(
          "span"
        );

      statusTexto.textContent =
        usuario.status;

      statusTexto.className =
        usuario.status === "ATIVA"
          ? "status-ativa"
          : "status-inativa";

      status.appendChild(
        statusTexto
      );


      const acao = document.createElement(
        "td"
      );

      const contaAtiva =
        usuario.status === "ATIVA";


      acao.appendChild(
        criarBotao(
          contaAtiva
            ? "Desativar"
            : "Ativar",

          contaAtiva
            ? "botao-desativar"
            : "botao-ativar",

          () => {
            limparMensagem(
              mensagemStatusUsuario
            );

            socket.emit(
              "alterar_status_usuario",
              {
                usuario_id:
                  usuario.usuario_id,

                status:
                  contaAtiva
                    ? "INATIVA"
                    : "ATIVA"
              }
            );
          }
        )
      );


      linha.append(
        criarCelula(
          usuario.usuario_id
        ),

        criarCelula(
          usuario.nome
        ),

        criarCelula(
          usuario.tipo_pessoa === "PF"
            ? "Pessoa Física"
            : "Pessoa Jurídica"
        ),

        criarCelulaPrivada(
          formatarDocumento(
            usuario.documento
          )
        ),

        criarCelulaPrivada(
          usuario.email
        ),

        criarCelulaPrivada(
          formatarTelefone(
            usuario.telefone
          )
        ),

        criarCelula(
          formatarDataCadastro(usuario.data_criacao)
        ),

        status,

        acao
      );


      adminListaUsuarios.appendChild(
        linha
      );
    }
  );
}

const pagUsuarios = criarPaginadorAdmin("usuarios", "listar_usuarios_admin", "lojistas", renderizarUsuariosAdmin);

export { pagUsuarios };
