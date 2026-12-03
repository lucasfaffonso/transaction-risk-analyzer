"""Camada View do Transaction Risk Analyzer (arquitetura MVP).

Contrato de saída utilizado pelo Presenter. A View entrega HTML, respostas
REST e eventos Socket.IO, mas NÃO consulta o banco e NÃO calcula risco.
"""
from abc import ABC, abstractmethod

from flask import jsonify, render_template
from flask_socketio import emit


class ITransactionRiskView(ABC):
    """Interface de apresentação; permite trocar a View sem mudar regras."""

    @abstractmethod
    def renderizar_template(self, nome, **contexto):
        """Exibir página HTML usando dados já preparados pelo Presenter."""

    @abstractmethod
    def resposta_json(self, dados):
        """Serializar a resposta HTTP sem decidir sobre regras de negócio."""

    @abstractmethod
    def emitir_evento(self, evento, dados, **opcoes):
        """Notificar o cliente conectado sobre uma ação."""

    @abstractmethod
    def emitir_para_socket(self, socketio, evento, dados, **opcoes):
        """Enviar atualização preparada pelo Presenter a um cliente."""


class FlaskTransactionRiskView(ITransactionRiskView):
    """View web concreta: Flask + Jinja + Socket.IO."""

    def renderizar_template(self, nome, **contexto):
        return render_template(nome, **contexto)

    def resposta_json(self, dados):
        return jsonify(dados)

    def emitir_evento(self, evento, dados, **opcoes):
        return emit(evento, dados, **opcoes)

    def emitir_para_socket(self, socketio, evento, dados, **opcoes):
        return socketio.emit(evento, dados, **opcoes)
