"""Benchmark local e isolado do Transaction Risk Analyzer.
Execute na raiz do projeto: python benchmark_desempenho.py
Não importa server.py, não lê nem copia o banco real, não altera o projeto.
"""
import argparse
import csv
import gc
import math
import platform
import random
import secrets
import sqlite3
import statistics
import tempfile
import time
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path

VOLUMES = (1000, 10000, 50000, 100000)


def popular(model, quantidade):
    """Carga sintética em lote, fora das medições; preserva índices reais."""
    agora = datetime.now(model.FUSO_HORARIO).replace(microsecond=0)
    rng = random.Random(42)
    # Não são contas utilizáveis: dados artificiais, banco temporário.
    ids = []
    with closing(model.conectar()) as conn, conn:
        for i in range(10):
            ids.append(conn.execute('''INSERT INTO usuarios
                (nome,tipo_pessoa,documento,email,telefone,senha_hash,data_criacao,status,tipo_usuario)
                VALUES (?,?,?,?,?,?,?,?,?)''', (f'Loja Benchmark {i+1}', 'PF', f'BENCH-LOJA-{i}',
                f'loja{i}@example.invalid', None, 'inutilizavel', agora.isoformat(), 'ATIVA', 'LOJISTA')).lastrowid)
        linhas, motivos, logs = [], [], []
        for i in range(1, quantidade + 1):
            data = (agora - timedelta(seconds=rng.randrange(30*86400))).replace(hour=12 if i%20 < 13 else 2)
            grupo = i % 20
            valor = round(rng.uniform(20, 2800) if grupo < 17 else rng.uniform(3100, 12000), 2)
            doc = f'BENCH-COMPRADOR-{i%5000:05d}'
            # Pontuações consistentes com os fatores sintéticos selecionados.
            fatores = []
            if grupo >= 18:
                doc = f'BENCH-RISCO-{i%30:02d}'
                fatores.append(('Documento presente na lista de risco', 50))
            if data.hour < 6:
                fatores.append(('Transação realizada em horário incomum', 20))
            if valor >= 3000:
                fatores.append(('Valor elevado da transação', 30))
            score = sum(p for _, p in fatores)
            nivel, status = (('BAIXO','APROVADA') if score < 30 else ('MÉDIO','APROVADA COM ALERTA') if score < 60 else ('ALTO','EM ANÁLISE') if score < 90 else ('CRÍTICO','BLOQUEADA'))
            # Garante distribuição equilibrada entre lojistas.
            uid = ids[(i-1)%10]
            origem = 'API' if i%3 == 0 else 'WEB'
            linhas.append((i,uid,f'BENCH-{i:07d}',origem,f'Comprador Benchmark {i:07d}','PF',doc,
                           f'comprador{i}@example.invalid',valor,('PIX','CARTAO','BOLETO')[i%3],score,nivel,status,status,data.isoformat()))
            motivos.extend((i,m,p) for m,p in fatores)
            logs.append((data.isoformat(),uid,'ENVIOU','TRANSAÇÃO',i,origem))
        conn.executemany('''INSERT INTO lista_risco (nome,tipo_pessoa,documento,motivo,data_adicao) VALUES (?,?,?,?,?)''',
            [(f'Pessoa Benchmark {i}', 'PF', f'BENCH-RISCO-{i:02d}', 'Dado sintético', agora.isoformat()) for i in range(30)])
        conn.executemany('''INSERT INTO transacoes (transacao_id,lojista_id,pedido_id,origem,comprador_nome,comprador_tipo_pessoa,comprador_documento,comprador_email,valor,forma_pagamento,pontuacao_risco,nivel_risco,status_automatico,status,data_hora) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', linhas)
        conn.executemany('INSERT INTO motivos_transacao (transacao_id,motivo,pontos) VALUES (?,?,?)', motivos)
        conn.executemany('INSERT INTO logs_auditoria (data_hora,usuario_id,acao,entidade,registro_id,detalhe) VALUES (?,?,?,?,?,?)', logs)
    return ids[0], agora


def medir(nome, funcao, validar, repeticoes, volume, escopo, esperado, resultados):
    validar(funcao())  # aquecimento (não contabilizado)
    tempos = []
    for _ in range(repeticoes):
        inicio = time.perf_counter_ns()
        retorno = funcao()
        tempos.append((time.perf_counter_ns()-inicio)/1_000_000)
        validar(retorno)  # fora da medição
    ordenados = sorted(tempos)
    linha = dict(volume=volume, operacao=nome, escopo=escopo, registros_esperados=esperado,
                 repeticoes=repeticoes, mediana_ms=round(statistics.median(tempos),3),
                 p95_ms=round(ordenados[math.ceil(.95*len(ordenados))-1],3),
                 media_ms=round(statistics.mean(tempos),3), max_ms=round(max(tempos),3))
    resultados.append(linha)
    print(f"  {nome:30s} mediana {linha['mediana_ms']:10.3f} ms | p95 {linha['p95_ms']:10.3f} ms", flush=True)


def exigir(condicao, mensagem):
    if not condicao:
        raise RuntimeError('Validação falhou: '+mensagem)


def executar(model, presenter, volume, repeticoes, resultados):
    with tempfile.TemporaryDirectory(prefix='tra-benchmark-') as pasta:
        caminho = Path(pasta) / 'benchmark.sqlite3'
        anterior = model.BANCO
        model.BANCO = str(caminho)
        try:
            exigir(Path(model.BANCO).resolve() == caminho.resolve() and not caminho.exists(), 'isolamento do banco')
            model.inicializar_banco(secrets.token_urlsafe(24))
            uid, agora = popular(model, volume)
            lojista = model.buscar_usuario_por_id(uid)
            with closing(model.conectar()) as conn:
                exigir(Path(conn.execute('PRAGMA database_list').fetchone()[2]).resolve() == caminho.resolve(), 'caminho SQLite')
                exigir(conn.execute('SELECT COUNT(*) FROM transacoes').fetchone()[0] == volume, 'volume inicial')
            print(f'\n{volume:,} transações | 10 lojistas | banco temporário'.replace(',', '.'), flush=True)
            def m(nome, f, v, escopo, esperado):
                medir(nome, f, v, repeticoes, volume, escopo, esperado, resultados)
            def pagina(ret, total):
                exigir(ret['total'] == total and len(ret['itens']) == min(total,10), 'paginação')
            m('Página inicial admin', lambda: model.listar_transacoes_paginadas(None, {'pagina':1,'tamanho':10}), lambda r: pagina(r,volume), 'admin / 10 por página', volume)
            m('Última página admin', lambda: model.listar_transacoes_paginadas(None, {'pagina':volume//10,'tamanho':10}), lambda r: pagina(r,volume), 'admin / OFFSET alto', volume)
            m('Página inicial lojista', lambda: model.listar_transacoes_paginadas(uid, {'pagina':1,'tamanho':10}), lambda r: pagina(r,volume//10), 'um lojista', volume//10)
            m('Busca por pedido', lambda: model.listar_transacoes_paginadas(None, {'busca':f'BENCH-{volume:07d}','tamanho':10}), lambda r: pagina(r,1), 'admin / busca textual', 1)
            with closing(model.conectar()) as conn:
                total_alto = conn.execute("SELECT COUNT(*) FROM transacoes WHERE nivel_risco='ALTO'").fetchone()[0]
            m('Filtro e ordenação', lambda: model.listar_transacoes_paginadas(None, {'risco':'ALTO','ordem':'valor_desc','tamanho':10}), lambda r: pagina(r,total_alto), 'admin / risco alto', total_alto)
            m('Estatísticas admin', lambda: model.estatisticas_dashboard(None,'todos'), lambda r: exigir(r['total']==volume,'estatísticas'), 'todo histórico', volume)
            m('Estatísticas lojista', lambda: model.estatisticas_dashboard(uid,'todos'), lambda r: exigir(r['total']==volume//10,'estatísticas lojista'), 'um lojista', volume//10)
            m('Auditoria paginada', lambda: model.listar_auditoria_paginada({'pagina':1,'tamanho':10}), lambda r: pagina(r,volume), 'admin / 10 por página', volume)
            # Exportar por lojista garante o limite original de 10 mil linhas.
            m('Exportação CSV lojista', lambda: model.exportar_transacoes_csv(uid,{}), lambda r: exigir(r['total']==volume//10 and bool(r['csv']), 'CSV'), 'um lojista / até 10 mil', volume//10)
            # Cada chamada persiste uma transação inédita; executar por último.
            sequencia = 0
            def processar():
                nonlocal sequencia
                sequencia += 1
                return presenter.processar_transacao(lojista, {
                    'pedido_id':f'BENCH-NOVA-{sequencia:05d}', 'comprador_nome':'Comprador Benchmark',
                    'comprador_tipo_pessoa':'PF', 'comprador_documento':f'{sequencia:011d}',
                    'comprador_email':'benchmark@example.com', 'forma_pagamento':'PIX', 'valor':4500.0}, origem='WEB')
            m('Análise e persistência', processar, lambda r: exigir(r.get('sucesso') is True and not r.get('duplicada'), 'nova transação'), 'Presenter / sem transporte web', 1)
            with closing(model.conectar()) as conn:
                exigir(conn.execute('SELECT COUNT(*) FROM transacoes').fetchone()[0] == volume+repeticoes+1, 'persistência das novas transações')
                exigir(conn.execute('PRAGMA quick_check').fetchone()[0]=='ok','integridade SQLite')
        finally:
            model.BANCO = anterior
            gc.collect()  # libera conexões SQLite antes de remover o banco temporário no Windows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--volumes', nargs='+', type=int, choices=VOLUMES, default=list(VOLUMES))
    parser.add_argument('--repeticoes', type=int, default=20)
    args = parser.parse_args()
    if not 5 <= args.repeticoes <= 100:
        parser.error('Use de 5 a 100 repetições.')
    # Não importar server: ele inicializa o banco real.
    import model
    import presenter
    resultados = []
    print(f'Python {platform.python_version()} | SQLite {sqlite3.sqlite_version} | {platform.platform()}')
    print(f'{args.repeticoes} medições por operação, após 1 aquecimento. Sem Flask/Socket.IO em execução, navegador ou ngrok.')
    for volume in dict.fromkeys(args.volumes):
        executar(model, presenter, volume, args.repeticoes, resultados)
    destino = Path.cwd() / f"resultado_benchmark_{datetime.now():%Y%m%d_%H%M%S_%f}.csv"
    with destino.open('x', encoding='utf-8-sig', newline='') as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(resultados[0]), delimiter=';')
        escritor.writeheader()
        for linha in resultados:
            escritor.writerow({k:str(v).replace('.', ',') if isinstance(v,float) else v for k,v in linha.items()})
    print(f'\nResultados: {destino}\nBancos temporários descartados. Banco original não utilizado.')


if __name__ == '__main__':
    main()
