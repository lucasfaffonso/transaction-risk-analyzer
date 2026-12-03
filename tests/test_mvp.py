"""Verificações de integração das camadas MVP."""
from flask import Flask
from flask_socketio import SocketIO

import model
from presenter import TransactionRiskPresenter
from view import FlaskTransactionRiskView, ITransactionRiskView


def test_view_implementa_contrato():
    assert isinstance(FlaskTransactionRiskView(), ITransactionRiskView)


def test_presenter_orquestra_processamento(monkeypatch):
    import presenter
    view = FlaskTransactionRiskView()
    fluxo = TransactionRiskPresenter(view)
    monkeypatch.setattr(presenter, 'processar_transacao', lambda lojista, dados, origem: {
        'sucesso': True, 'origem': origem, 'pedido_id': dados['pedido_id']
    })
    retorno = fluxo.processar({'usuario_id': 1}, {'pedido_id': 'T-001'}, origem='API')
    assert retorno == {'sucesso': True, 'origem': 'API', 'pedido_id': 'T-001'}


def test_view_nao_depende_do_model():
    import ast
    from pathlib import Path
    arvore = ast.parse((Path(__file__).resolve().parents[1] / 'view.py').read_text())
    importacoes = [item for item in arvore.body if isinstance(item, (ast.Import, ast.ImportFrom))]
    assert all(not (
        (isinstance(i, ast.ImportFrom) and i.module == 'model') or
        (isinstance(i, ast.Import) and any(a.name == 'model' for a in i.names))
    ) for i in importacoes)


def test_presenter_registra_interface_http(monkeypatch):
    app = Flask(__name__, template_folder=str(__import__('pathlib').Path(__file__).resolve().parents[1] / 'templates'))
    app.config['TESTING'] = True
    app.config['SECRET_KEY'] = 'segredo-de-teste'
    socketio = SocketIO(app, async_mode='threading')
    presenter = TransactionRiskPresenter(FlaskTransactionRiskView())
    monkeypatch.setattr(model, 'testar_conexao', lambda: True)
    presenter.registrar(app, socketio)
    cliente = app.test_client()
    resposta = cliente.get('/api/v1/health')
    assert resposta.status_code == 200
    assert resposta.get_json()['status'] == 'online'
    assert cliente.get('/').status_code == 200
