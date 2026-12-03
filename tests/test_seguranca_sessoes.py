"""Testes de regressão sobre sessões e autorização real do Socket.IO."""
import time
import pytest
from flask import Flask
from flask_socketio import SocketIO
import model
import presenter as p
from test_database import banco_teste, criar_lojista, dados_transacao


@pytest.fixture
def ambiente(banco_teste, monkeypatch):
    monkeypatch.setattr(p, 'usuarios_conectados', {})
    monkeypatch.setattr(p, 'sessoes_conectadas', {})
    monkeypatch.setattr(p, 'tokens_api', {})
    app = Flask(__name__)
    app.config.update(TESTING=True, SECRET_KEY='teste')
    sio = SocketIO(app, async_mode='threading')
    p.registrar_presenter(app, sio)
    yield app, sio


def conectar(ambiente, usuario, token=None):
    app, sio = ambiente
    token = token or p.criar_token_sessao_web(usuario['usuario_id'])
    c = sio.test_client(app)
    c.emit('restaurar_sessao', {'token_sessao': token})
    assert any(e['name'] == 'resultado_restaurar_sessao' and e['args'][0]['sucesso'] for e in c.get_received())
    return c, token


def test_sessao_expirada_em_socket_aberto(ambiente):
    u = criar_lojista()
    c, token = conectar(ambiente, u)
    with p._conexao_sessoes_web() as conn:
        conn.execute('UPDATE sessoes_web SET expira_em=? WHERE token_hash=?', (time.time()-1, p._hash_token_web(token)))
    assert not c.emit('verificar_sessao_web', callback=True)['sucesso']
    c.emit('listar_minhas_transacoes', {})
    assert not any(e['name'] == 'lista_minhas_transacoes' for e in c.get_received())


def test_encerrar_outras_sessoes_preserva_atual_e_outra_conta(ambiente):
    u = criar_lojista()
    v = criar_lojista(documento='12345678902', email='outra@example.invalid')
    a, ta = conectar(ambiente, u)
    b, tb = conectar(ambiente, u)
    c, tc = conectar(ambiente, v)
    lista = a.emit('listar_sessoes_web', callback=True)['sessoes']
    assert len(lista) == 2 and sum(s['atual'] for s in lista) == 1
    assert a.emit('encerrar_outras_sessoes_web', callback=True)['total'] == 1
    assert p.buscar_usuario_sessao_web(tb) is None
    assert a.emit('verificar_sessao_web', callback=True)['sucesso']
    assert c.emit('verificar_sessao_web', callback=True)['sucesso']
    assert not b.emit('verificar_sessao_web', callback=True)['sucesso']


def test_logout_nao_aceita_token_arbitrario(ambiente):
    u = criar_lojista()
    a, ta = conectar(ambiente, u)
    b, tb = conectar(ambiente, u)
    a.emit('logout', {'token_sessao': tb})
    assert p.buscar_usuario_sessao_web(ta) is None
    assert p.buscar_usuario_sessao_web(tb) is not None
    assert b.emit('verificar_sessao_web', callback=True)['sucesso']


def test_lojista_nao_acessa_admin_nem_transacoes_alheias(ambiente):
    u = criar_lojista()
    v = criar_lojista(documento='12345678902', email='outra@example.invalid')
    model.criar_transacao(dados_transacao(u['usuario_id'], pedido_id='PROPRIO'))
    model.criar_transacao(dados_transacao(v['usuario_id'], pedido_id='ALHEIO'))
    a, _ = conectar(ambiente, u)
    for evento in ['listar_transacoes_admin', 'listar_auditoria_admin', 'listar_usuarios_admin', 'listar_lista_risco', 'obter_estatisticas_admin']:
        a.emit(evento, {})
        respostas = a.get_received()
        if evento == 'listar_usuarios_admin':
            assert respostas == [{
                'name': 'resultado_usuarios_admin',
                'args': [{'sucesso': False, 'mensagem': 'Operação não permitida.'}],
                'namespace': '/',
            }], f'Resposta administrativa inesperada: {evento}'
        else:
            assert respostas == [], f'Resposta administrativa inesperada: {evento}'
    a.emit('listar_minhas_transacoes', {'lojista_id': v['usuario_id']})
    r = next(e['args'][0] for e in a.get_received() if e['name'] == 'lista_minhas_transacoes')
    assert r['total'] == 1 and r['itens'][0]['pedido_id'] == 'PROPRIO'
    csv = a.emit('exportar_transacoes_csv', {'lojista_id': v['usuario_id']}, callback=True)['csv']
    assert 'PROPRIO' in csv and 'ALHEIO' not in csv


def test_restauracao_invalida_limpa_vinculo(ambiente):
    a, _ = conectar(ambiente, criar_lojista())
    a.emit('restaurar_sessao', {'token_sessao': 'invalido'})
    assert not a.emit('verificar_sessao_web', callback=True)['sucesso']


def test_api_lojista_isolada_e_sem_token(ambiente):
    app, _ = ambiente
    u = criar_lojista()
    v = criar_lojista(documento='12345678902', email='outra@example.invalid')
    model.criar_transacao(dados_transacao(u['usuario_id'], pedido_id='PROPRIO'))
    model.criar_transacao(dados_transacao(v['usuario_id'], pedido_id='ALHEIO'))
    c = app.test_client()
    assert c.get('/api/v1/transacoes').status_code == 401
    token = p.criar_token_api(u['usuario_id'])
    r = c.get('/api/v1/transacoes', headers={'Authorization': 'Bearer '+token})
    assert r.status_code == 200
    assert [t['pedido_id'] for t in r.json['transacoes']] == ['PROPRIO']
