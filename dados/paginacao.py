"""Consultas paginadas e filtros do banco de dados."""
from .conexao import conectar


def listar_transacoes_paginadas(lojista_id, filtros, *, exportar=False):
    import unicodedata
    from contextlib import closing
    def normalizar(valor):
        texto = str(valor or "")
        if texto.isascii():
            return texto.replace(".", "").replace("-", "").replace("/", "").lower().strip()
        texto = unicodedata.normalize("NFD", texto)
        return "".join(c for c in texto if not unicodedata.combining(c) and c not in ".-/").lower().strip()
    def inteiro(valor, padrao):
        try:
            return int(valor)
        except (ValueError, TypeError, OverflowError):
            return padrao
    filtros = filtros if isinstance(filtros, dict) else {}
    tamanho = inteiro(filtros.get("tamanho"), 10)
    if tamanho not in (10, 25, 50, 100):
        tamanho = 10
    pagina = max(1, inteiro(filtros.get("pagina"), 1))
    condicoes, args = [], []
    if lojista_id is not None:
        condicoes.append("t.lojista_id = ?")
        args.append(lojista_id)
    for chave, coluna in (("risco", "t.nivel_risco"), ("status", "t.status"), ("origem", "COALESCE(NULLIF(t.origem, ''), 'WEB')")):
        valor = filtros.get(chave)
        if isinstance(valor, str) and valor:
            condicoes.append(coluna + " = ?")
            args.append(valor[:100])
    revisao = lojista_id is None and filtros.get("revisao") is True
    if revisao:
        condicoes.extend(["t.revisada = 0", "t.status_automatico = 'EM ANÁLISE'", "t.status = 'EM ANÁLISE'"])
    busca = normalizar(str(filtros.get("busca") or "")[:300])
    if busca:
        campos = ["t.transacao_id", "t.pedido_id", "t.comprador_nome", "t.comprador_documento", "t.comprador_email"]
        if lojista_id is None:
            campos[2:2] = ["u.nome", "u.email"]
        expr = " || ' ' || ".join("COALESCE(CAST(" + c + " AS TEXT), '')" for c in campos)
        condicoes.append("INSTR(normalizar_paginacao(" + expr + "), ?) > 0")
        args.append(busca)
    # Intervalo inclusivo na data local gravada (ISO 8601).
    from datetime import date
    if not revisao:
        for chave, operador in (("inicio", ">="), ("fim", "<=")):
            valor = filtros.get(chave)
            if valor:
                try:
                    if not isinstance(valor, str) or date.fromisoformat(valor).isoformat() != valor:
                        raise ValueError()
                except (ValueError, TypeError):
                    condicoes.append("0 = 1")
                else:
                    condicoes.append("substr(t.data_hora, 1, 10) " + operador + " ?")
                    args.append(valor)
    # Apenas a pesquisa administrativa depende dos dados de usuários.
    join_usuarios = " LEFT JOIN usuarios u ON u.usuario_id = t.lojista_id"
    base = " FROM transacoes t"
    if busca and lojista_id is None:
        base += join_usuarios
    if condicoes:
        base += " WHERE " + " AND ".join(condicoes)
    with closing(conectar()) as conn:
        conn.create_function("normalizar_paginacao", 1, normalizar)
        conn.execute("BEGIN")
        # Materializa somente IDs em uma tabela temporária da conexão,
        # evitando normalizar os mesmos textos duas vezes (contagem e página).
        if busca:
            conn.execute("CREATE TEMP TABLE ids_busca (transacao_id INTEGER PRIMARY KEY)")
            conn.execute("INSERT INTO ids_busca SELECT t.transacao_id" + base, args)
            total = conn.execute("SELECT COUNT(*) FROM ids_busca").fetchone()[0]
            base = " FROM ids_busca b JOIN transacoes t ON t.transacao_id = b.transacao_id"
            args = []
        else:
            total = conn.execute("SELECT COUNT(*)" + base, args).fetchone()[0]
        paginas = max(1, (total + tamanho - 1) // tamanho)
        pagina = min(pagina, paginas)
        ordens = {"data_desc": "t.data_hora DESC", "data_asc": "t.data_hora ASC",
                  "valor_desc": "t.valor DESC", "valor_asc": "t.valor ASC",
                  "risco_desc": "t.pontuacao_risco DESC", "risco_asc": "t.pontuacao_risco ASC"}
        chave_ordem = filtros.get("ordem")
        ordem = "t.pontuacao_risco DESC" if revisao else ordens.get(chave_ordem if isinstance(chave_ordem, str) else "", "t.data_hora DESC")
        ordem += ", t.transacao_id DESC"
        if exportar:
            if total > 10000:
                raise ValueError("Limite de 10.000 transações por CSV. Reduza o período ou aplique filtros.")
            # Não selecionar documentos, e-mails ou outros dados de contato.
            colunas = "t.transacao_id, t.pedido_id, t.data_hora, u.nome AS lojista_nome, t.comprador_nome, t.valor, t.forma_pagamento, t.origem, t.pontuacao_risco, t.nivel_risco, t.status"
            if busca:
                base_exportacao = base + join_usuarios
            else:
                base_exportacao = " FROM transacoes t" + join_usuarios + (" WHERE " + " AND ".join(condicoes) if condicoes else "")
            return [dict(linha) for linha in conn.execute("SELECT " + colunas + base_exportacao + " ORDER BY " + ordem, args)]
        # Pagina IDs primeiro: só carrega os campos completos e o lojista
        # dos registros efetivamente exibidos, inclusive em OFFSET alto.
        sql_ids = "SELECT t.transacao_id" + base + " ORDER BY " + ordem + " LIMIT ? OFFSET ?"
        sql = ("SELECT t.*, u.nome AS lojista_nome, u.email AS lojista_email "
               "FROM (" + sql_ids + ") p JOIN transacoes t ON t.transacao_id = p.transacao_id" +
               join_usuarios + " ORDER BY " + ordem)
        linhas = conn.execute(sql, args + [tamanho, (pagina - 1) * tamanho]).fetchall()
        motivos = {}
        if linhas:
            ids = [l["transacao_id"] for l in linhas]
            sql = "SELECT transacao_id, motivo, pontos FROM motivos_transacao WHERE transacao_id IN (" + ",".join("?" for _ in ids) + ") ORDER BY motivo_id"
            for m in conn.execute(sql, ids):
                motivos.setdefault(m["transacao_id"], []).append({"motivo": m["motivo"], "pontos": m["pontos"]})
        itens = []
        for linha in linhas:
            item = dict(linha)
            item["revisada"] = bool(item["revisada"])
            item["motivos_risco"] = motivos.get(item["transacao_id"], [])
            itens.append(item)
    return {"itens": itens, "total": total, "pagina": pagina, "paginas": paginas, "tamanho": tamanho}


def _listar_pagina_admin(filtros, consulta_base, ordem):
    """Pagina uma consulta interna fixa, sem interpolar entrada do cliente."""
    from contextlib import closing

    def inteiro(valor, padrao):
        try:
            return int(valor)
        except (ValueError, TypeError, OverflowError):
            return padrao

    filtros = filtros if isinstance(filtros, dict) else {}
    tamanho = inteiro(filtros.get("tamanho"), 10)
    if tamanho not in (10, 25, 50, 100):
        tamanho = 10
    pagina = max(1, inteiro(filtros.get("pagina"), 1))
    with closing(conectar()) as conn:
        conn.execute("BEGIN")
        total = conn.execute("SELECT COUNT(*)" + consulta_base).fetchone()[0]
        paginas = max(1, (total + tamanho - 1) // tamanho)
        pagina = min(pagina, paginas)
        linhas = conn.execute(
            "SELECT *" + consulta_base + " ORDER BY " + ordem + " LIMIT ? OFFSET ?",
            (tamanho, (pagina - 1) * tamanho),
        ).fetchall()
        itens = [dict(linha) for linha in linhas]
    return {"itens": itens, "total": total, "pagina": pagina,
            "paginas": paginas, "tamanho": tamanho}


def listar_riscos_paginados(filtros=None):
    return _listar_pagina_admin(filtros, " FROM lista_risco", "risco_id")


def listar_lojistas_paginados(filtros=None):
    return _listar_pagina_admin(
        filtros, " FROM usuarios WHERE tipo_usuario = 'LOJISTA'", "usuario_id"
    )
