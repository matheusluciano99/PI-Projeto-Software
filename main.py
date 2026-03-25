import os
import json
from flask import Flask, request, jsonify
import requests
from db import db
from models import Transacao

app = Flask(__name__)
postgres_host = os.environ.get("POSTGRES_HOST", "localhost")
app.config["SQLALCHEMY_DATABASE_URI"] = f"postgresql://appuser:apppass@{postgres_host}:5432/transacoes"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
 
@app.route("/transacao", methods=["POST"])
def create_transacao():
    user_id = request.headers.get("X-User-ID")

    response = requests.get(f"http://18.228.48.67/users/{user_id}")
    if response.status_code != 201:
        return jsonify({"error": "Usuário não encontrado"}), 404
    
    data = request.json
    user_data = response.json()
    user_email = user_data["email"]

    transacao = Transacao(
        codigo=data["codigo"],
        quantidade=data["quantidade"],
        preco_unitario=data["preco_unitario"],
        valor_total=data["quantidade"] * data["preco_unitario"],
        data=data["data"],
        user_id=user_id,
        user_email=user_email
    )

    db.session.add(transacao)
    db.session.commit()

    return jsonify({
        "id": str(transacao.id),
        "codigo": transacao.codigo,
        "quantidade": transacao.quantidade,
        "preco_unitario": transacao.preco_unitario,
        "valor_total": transacao.valor_total,
        "data": transacao.data.isoformat(),
        "user_id": transacao.user_id,
        "user_email": transacao.user_email
    }), 201


@app.route("/transacao/<uuid:transacao_id>", methods=["DELETE"])
def delete_transacao(transacao_id):
    transacao = Transacao.query.get_or_404(transacao_id)

    db.session.delete(transacao)
    db.session.commit()

    return "", 204

@app.route("/transacao", methods=["GET"])
def list_transacoes():
    user_id = request.args.get("id")

    if user_id:
        transacoes = Transacao.query.filter_by(user_id=user_id).all()
    else:
        transacoes = Transacao.query.all()

    return [
        {
            "id": str(transacao.id),
            "codigo": transacao.codigo,
            "quantidade": transacao.quantidade,
            "preco_unitario": transacao.preco_unitario,
            "valor_total": transacao.valor_total,
            "data": transacao.data.isoformat(),
            "user_id": transacao.user_id,
            "user_email": transacao.user_email
        }
        for transacao in transacoes
    ], 200

if __name__ == "__main__":
    app.run(debug=True, port=5001)
