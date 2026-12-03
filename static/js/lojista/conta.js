// conta — lojista.
import { contaData, contaDocumento, contaEmail, contaId, contaNome, contaTelefone, lojistaStatus } from "./elementos.js";
import { definirDadoPrivado } from "../privacidade.js";
import { formatarDocumento, formatarTelefone } from "../utils.js";



function preencherDadosConta(usuario) {
  contaId.textContent =
    usuario.usuario_id ?? "-";

  contaNome.textContent = usuario.nome ?? "-";

  definirDadoPrivado(contaDocumento, formatarDocumento(
      usuario.documento
    ));

  definirDadoPrivado(contaEmail, usuario.email ?? "-");

  definirDadoPrivado(contaTelefone, formatarTelefone(
      usuario.telefone
    ));

  contaData.textContent =
    usuario.data_criacao ?? "-";

  lojistaStatus.textContent =
    usuario.status ?? "-";
}

export { preencherDadosConta };
