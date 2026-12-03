"""Dados exclusivamente fictícios para demonstração local do MVP."""
import random
import secrets
import sqlite3
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from contextlib import closing
from werkzeug.security import generate_password_hash
import model
from presenter import analisar_risco

PREFIX = 'DEMO-SEED-V1-'

LOJAS = (
    'Mercado Horizonte', 'Moda Aurora', 'Tech Vitrine', 'Casa Jardim',
    'Esporte Avenida', 'Livraria Central', 'Pet Estrela', 'Mundo Digital',
    'Beleza Essencial', 'Auto Peças Horizonte',
)


def preparar_lojistas(conn):
    """Identifica contas existentes e evita sobrescrever contas ou reativá-las."""
    faltantes = []
    for i, loja in enumerate(LOJAS, 1):
        email = f'lojista-demo-{i:02d}@example.invalid'
        nome = 'DEMO - ' + loja
        conta = conn.execute(
            'SELECT nome, tipo_usuario FROM usuarios WHERE email = ?', (email,)
        ).fetchone()
        if conta is None:
            faltantes.append((nome, email))
        elif (conta['nome'], conta['tipo_usuario']) != (nome, 'LOJISTA'):
            raise SystemExit(f'Conta existente incompatível: {email}. Nada foi alterado.')
    return faltantes


def main():
    rng = random.Random(42)
    db = Path(model.BANCO)
    if not db.is_file():
        raise SystemExit('Banco inexistente. Inicie o servidor primeiro.')
    with closing(model.conectar()) as conn:
        faltantes = preparar_lojistas(conn)
        seed_existente = bool(
            conn.execute('SELECT 1 FROM transacoes WHERE pedido_id LIKE ?', (PREFIX+'%',)).fetchone()
            or conn.execute("SELECT 1 FROM lista_risco WHERE nome LIKE 'DEMO-SEED-V1 %'").fetchone()
        )
        if seed_existente and not faltantes:
            print('Lojistas e dados da demonstração já existem. Nada foi alterado.')
            return
        backup = db.with_name('backup_seed_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f') + '.db')
        with closing(sqlite3.connect(backup)) as dest:
            conn.backup(dest)
        usados = {r[0] for r in conn.execute('SELECT documento FROM lista_risco UNION SELECT documento FROM usuarios UNION SELECT comprador_documento FROM transacoes')}
        contas = []
        # Criação em uma única transação; nenhuma senha fixa no código.
        with conn:
            for nome, email in faltantes:
                senha = secrets.token_urlsafe(18)
                conn.execute(
                    """INSERT INTO usuarios (nome, tipo_pessoa, documento, email,
                    telefone, senha_hash, data_criacao, status, tipo_usuario)
                    VALUES (?, 'PJ', NULL, ?, NULL, ?, ?, 'ATIVA', 'LOJISTA')""",
                    (nome, email, generate_password_hash(senha),
                     datetime.now(model.FUSO_HORARIO).strftime('%d/%m/%Y')),
                )
                contas.append((email, senha))
        lojistas = []
        for i in range(1, len(LOJAS) + 1):
            row = conn.execute(
                "SELECT usuario_id FROM usuarios WHERE email = ? AND tipo_usuario = 'LOJISTA' AND status = 'ATIVA'",
                (f'lojista-demo-{i:02d}@example.invalid',),
            ).fetchone()
            if row is not None:
                lojistas.append(row['usuario_id'])
    print('Backup:', backup.name)
    print(f'{len(contas)} novos lojistas de demonstração; {len(lojistas)} ativos.')
    if contas:
        print('Credenciais geradas (guarde em local privado; não compartilhe o terminal):')
        for email, senha in contas:
            print(f'{email} | {senha}')
    if seed_existente:
        print('Transações ou lista de risco do seed já existem. Registros anteriores preservados.')
        return
    if not lojistas:
        raise SystemExit('Nenhum lojista de demonstração ativo. Ative uma conta antes de gerar transações.')
    # Documentos propositalmente inválidos, reservados à simulação.
    def documento(i):
        base = f'{i:09d}'
        d1 = (sum(int(n)*p for n,p in zip(base,range(10,1,-1)))*10)%11%10
        return base + str((d1+1)%10) + '0'
    docs = []
    for i in range(710000000,710010000):
        d = documento(i)
        if d not in usados:
            docs.append(d)
        if len(docs)==1030: break
    assert len(docs)==1030
    now = datetime.now(model.FUSO_HORARIO)
    first = (now-timedelta(days=30)).replace(hour=0,minute=0,second=0,microsecond=0)
    motivos = ['Histórico simulado de fraude','Movimentação atípica simulada','Tentativas repetidas simuladas','Identidade inconsistente simulada','Chargeback simulado']
    for i,d in enumerate(docs[:30]):
        model.adicionar_risco(f'DEMO-SEED-V1 Pessoa {i+1:03d}', 'PF', d, motivos[i%5], first.isoformat())
    eventos=[]
    # 650 baixo, 200 médio, 100 alto, 50 crítico, antes de eventuais regras adicionais.
    for i in range(1000):
        dia=first+timedelta(days=i%30)
        hora= rng.randrange(8,23)
        valor=round(rng.uniform(15,2800),2)
        if i<650: d=docs[30+i]
        elif i<850: d=docs[30+i]; valor=round(rng.uniform(3000,8500),2)
        elif i<950: d=docs[(i-850)%30]; valor=round(rng.uniform(3000,8500),2)
        else: d=docs[(i-950)%30]; valor=round(rng.uniform(3000,12000),2); hora=rng.randrange(0,6)
        dt=dia.replace(hour=hora,minute=rng.randrange(60),second=rng.randrange(60))
        eventos.append((dt,i,d,valor))
    counts=Counter()
    for dt,i,d,valor in sorted(eventos):
        pontos,nivel,status,raz = analisar_risco(d,valor,dt)
        model.criar_transacao(dict(lojista_id=lojistas[i%len(lojistas)],pedido_id=f'{PREFIX}{i+1:04d}',origem='WEB',comprador_nome=(f'DEMO-SEED-V1 Pessoa {docs.index(d)+1:03d}' if d in docs[:30] else f'Comprador fictício {i+1:04d}'),comprador_tipo_pessoa='PF',comprador_documento=d,comprador_email=f'demo-{d}@example.invalid',valor=valor,forma_pagamento=rng.choice(['PIX','CARTAO','BOLETO']),pontuacao_risco=pontos,nivel_risco=nivel,status_automatico=status,status=status,motivos_risco=raz,data_hora=dt.isoformat()))
        counts[nivel]+=1
    print('30 pessoas na lista de risco; 1000 transações adicionadas.')
    for k,v in counts.items(): print(k,v)

if __name__=='__main__': main()
