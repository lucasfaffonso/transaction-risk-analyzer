"""Interface pública do Presenter: estado compartilhado e composição dos fluxos."""
from datetime import datetime, timedelta
import hashlib
import secrets
import sqlite3
import sys
import time
from contextlib import contextmanager, closing

from flask import request
from werkzeug.security import check_password_hash

import model
from view import FlaskTransactionRiskView, ITransactionRiskView
from login_throttle import LimitadorTentativasLogin
from fluxos.configuracao import (
    FUSO_HORARIO,
    VALOR_ALTO,
    JANELA_TENTATIVAS_MINUTOS,
    LIMITE_TENTATIVAS,
    TOKEN_API_HORAS,
    SESSAO_WEB_HORAS,
    MAX_EMAIL_LOGIN,
    MAX_SENHA_LOGIN,
    MIN_SENHA_CADASTRO,
    MAX_PEDIDO_ID,
    MAX_NOME_COMPRADOR,
    MAX_DOCUMENTO_COMPRADOR,
    MAX_EMAIL_COMPRADOR,
    MAX_ID_BANCO,
)
from fluxos.validacoes import (
    extrair_credenciais_login,
    validar_payload_transacao,
    validar_campos_texto_payload,
    extrair_id_positivo_payload,
    validar_email,
    validar_documento,
    validar_telefone,
)
from fluxos import (
    http, cadastro, autenticacao, lojista, admin, lista_risco, sessoes,
    credenciais, tokens, serializacao, motor_risco, resumos, processamento, tempo_real,
)


from fluxos.tokens import _conexao_sessoes_web
from fluxos.tokens import _hash_token_web
from fluxos.tokens import obter_token_api
from fluxos.serializacao import usuario_publico
from fluxos.serializacao import item_risco_publico
from fluxos.serializacao import transacao_publica
from fluxos.resumos import gerar_resumo_lojista
from fluxos.resumos import gerar_estatisticas


# =========================================================
# ESTADO DA APLICAÇÃO
# =========================================================

usuarios_conectados = {}
# Vincula cada conexão à sessão persistida, sem guardar o token bruto.
sessoes_conectadas = {}

tokens_api = {}

limitador_login = LimitadorTentativasLogin()

_socketio = None
_view = None  # Contrato ITransactionRiskView injetado na inicialização.

# =========================================================
# MODEL - ATALHOS
# =========================================================


def buscar_usuario_por_id(usuario_id):
    return model.buscar_usuario_por_id(usuario_id)


def buscar_usuario_por_email(email):
    return model.buscar_usuario_por_email(email)


def buscar_usuario_por_documento(documento):
    return model.buscar_usuario_por_documento(documento)


def listar_lojistas():
    return model.listar_lojistas()


def buscar_transacoes_por_lojista(lojista_id):
    return model.buscar_transacoes_por_lojista(lojista_id)


def buscar_transacao_por_id(transacao_id):
    return model.buscar_transacao_por_id(transacao_id)


def buscar_transacao_por_pedido(
    lojista_id,
    pedido_id,
):
    return model.buscar_transacao_por_pedido(
        lojista_id,
        pedido_id,
    )


def documento_na_lista_risco(documento):
    return model.documento_na_lista_risco(documento)


def buscar_item_risco_por_id(risco_id):
    return model.buscar_item_risco_por_id(risco_id)


# Credenciais

def limpar_conexao(sid):
    return credenciais.limpar_conexao(sys.modules[__name__], sid)


def vincular_conexao(sid, usuario_id, token):
    return credenciais.vincular_conexao(sys.modules[__name__], sid, usuario_id, token)


def usuario_conexao_valida(sid):
    return credenciais.usuario_conexao_valida(sys.modules[__name__], sid)


def buscar_usuario_logado():
    return credenciais.buscar_usuario_logado(sys.modules[__name__])


def autenticar_com_limite(email, senha):
    return credenciais.autenticar_com_limite(sys.modules[__name__], email, senha)


# Tokens

def revogar_token_sessao_web(token):
    return tokens.revogar_token_sessao_web(sys.modules[__name__], token)


def criar_token_sessao_web(usuario_id):
    return tokens.criar_token_sessao_web(sys.modules[__name__], usuario_id)


def buscar_usuario_sessao_web(token):
    return tokens.buscar_usuario_sessao_web(sys.modules[__name__], token)


def criar_token_api(usuario_id):
    return tokens.criar_token_api(sys.modules[__name__], usuario_id)


def buscar_usuario_api():
    return tokens.buscar_usuario_api(sys.modules[__name__])


def encerrar_sessoes_usuario(usuario_id):
    return tokens.encerrar_sessoes_usuario(sys.modules[__name__], usuario_id)


# Serializacao

def transacoes_admin_em_lote(transacoes):
    return serializacao.transacoes_admin_em_lote(sys.modules[__name__], transacoes)


def transacao_admin_publica(transacao):
    return serializacao.transacao_admin_publica(sys.modules[__name__], transacao)


# Motor risco

def contar_transacoes_recentes(documento, data_hora):
    return motor_risco.contar_transacoes_recentes(sys.modules[__name__], documento, data_hora)


def analisar_risco(documento, valor, data_hora):
    return motor_risco.analisar_risco(sys.modules[__name__], documento, valor, data_hora)


# Resumos

def gerar_resumo_admin():
    return resumos.gerar_resumo_admin(sys.modules[__name__])


# Processamento

def processar_transacao(lojista, dados, origem='WEB'):
    return processamento.processar_transacao(sys.modules[__name__], lojista, dados, origem)


# Tempo real

def atualizar_web_lojista(lojista_id):
    return tempo_real.atualizar_web_lojista(sys.modules[__name__], lojista_id)


def atualizar_web_admin():
    return tempo_real.atualizar_web_admin(sys.modules[__name__])


class TransactionRiskPresenter:
    """Coordena operações e entrega resultados a uma View injetada.

    O Model persiste dados; o Presenter interpreta ações, valida regras,
    decide respostas; a View não importa nem acessa o Model.
    """

    def __init__(self, view: ITransactionRiskView):
        self.view = view

    def registrar(self, app, socketio):
        registrar_presenter(app, socketio, self)

    def processar(self, lojista, dados, origem="WEB"):
        return processar_transacao(lojista, dados, origem=origem)

    def consultar_transacoes(self, lojista_id):
        transacoes = buscar_transacoes_por_lojista(lojista_id)
        return [transacao_publica(item) for item in reversed(transacoes)]

    def verificar_saude(self):
        banco_ok = model.testar_conexao()
        return {
            "sucesso": banco_ok,
            "servico": "Transaction Risk Analyzer",
            "status": "online" if banco_ok else "erro",
            "versao": "1.0",
            "database": {
                "tipo": "SQLite",
                "status": "conectado" if banco_ok else "desconectado",
            },
        }, 200 if banco_ok else 500


def registrar_presenter(app, socketio, presenter=None):
    """Compõe os fluxos HTTP e Socket.IO mantendo a interface original."""
    global _socketio, _view
    presenter = presenter or TransactionRiskPresenter(FlaskTransactionRiskView())
    _socketio = socketio
    _view = presenter.view

    # O contexto compartilhado conserva a resolução das dependências em tempo
    # de execução, inclusive as substituições usadas pelos testes de regressão.
    contexto = sys.modules[__name__]
    http.registrar(app, socketio, presenter, contexto)
    cadastro.registrar(app, socketio, presenter, contexto)
    autenticacao.registrar(app, socketio, presenter, contexto)
    lojista.registrar(app, socketio, presenter, contexto)
    admin.registrar(app, socketio, presenter, contexto)
    lista_risco.registrar(app, socketio, presenter, contexto)
    sessoes.registrar(app, socketio, presenter, contexto)
