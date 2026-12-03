// Configuração dos filtros compartilhados para o lojista.
import { renderizarTransacoes } from "./tabela-transacoes.js";
import { criarControleTransacoes } from "../components/filtros-transacoes.js";

const {definirPainelFiltros, limparFiltros: limparFiltrosLojista, receberPagina, registrarEventosFiltros, reiniciarPaginacao, solicitarPagina} = criarControleTransacoes({
  prefixo: "lojista", perfil: "LOJISTA", evento: "listar_minhas_transacoes",
  chaveEstado: "transacoesLojista", renderizar: renderizarTransacoes
});

export { definirPainelFiltros, limparFiltrosLojista, receberPagina, registrarEventosFiltros, reiniciarPaginacao, solicitarPagina };
