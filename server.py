"""Ponto de entrada: monta as camadas Model, View e Presenter (MVP)."""
import os
import secrets

from dotenv import load_dotenv
from flask import Flask
from flask_socketio import SocketIO

import model
from presenter import TransactionRiskPresenter
from view import FlaskTransactionRiskView

# Variáveis de ambiente locais; Secrets do Replit têm precedência.
load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_urlsafe(32)
app.json.ensure_ascii = False

# Mesma origem por padrão. Para uma origem adicional, configure explicitamente.
origens = [v.strip() for v in os.environ.get("SOCKET_ALLOWED_ORIGINS", "").split(",") if v.strip()]
if "*" in origens:
    raise RuntimeError("Não use origem curinga no Socket.IO.")
socketio = SocketIO(app, **({"cors_allowed_origins": origens} if origens else {}))

@app.after_request
def cabecalhos_seguranca(resposta):
    resposta.headers["X-Content-Type-Options"] = "nosniff"
    resposta.headers["X-Frame-Options"] = "DENY"
    resposta.headers["Referrer-Policy"] = "no-referrer"
    if resposta.mimetype != "text/css" and not resposta.mimetype.startswith("image/"):
        resposta.headers["Cache-Control"] = "no-store"
    return resposta

# Model: inicialização da persistência.
model.inicializar_banco(os.environ.get("ADMIN_INITIAL_PASSWORD"))

# MVP: a aplicação entrega uma View ao Presenter.
view = FlaskTransactionRiskView()
presenter = TransactionRiskPresenter(view)
presenter.registrar(app, socketio)

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
