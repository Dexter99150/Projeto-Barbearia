from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
from bson import ObjectId
import os
import time

app = Flask(__name__)
CORS(app)

def get_db():
    uri = os.environ.get("MONGO_URI", "mongodb://admin:senha123@mongo-db:27017/")
    client = MongoClient(uri)
    return client["barbearia"]

def init_db():
    for i in range(10):
        try:
            db = get_db()
            # Inserir serviços padrão se a coleção estiver vazia
            if db.servicos.count_documents({}) == 0:
                db.servicos.insert_many([
                    {"nome": "Corte Simples", "preco": 25.00, "duracao_min": 30, "ativo": True},
                    {"nome": "Corte + Barba", "preco": 45.00, "duracao_min": 60, "ativo": True},
                    {"nome": "Barba", "preco": 25.00, "duracao_min": 30, "ativo": True},
                    {"nome": "Hidratação", "preco": 35.00, "duracao_min": 45, "ativo": True},
                ])
            print("MongoDB inicializado com sucesso!")
            return
        except Exception as e:
            print(f"Tentativa {i+1}: aguardando MongoDB... {e}")
            time.sleep(3)

def serializar(doc):
    doc["id"] = str(doc.pop("_id"))
    return doc

@app.route("/servicos", methods=["GET"])
def listar_servicos():
    db = get_db()
    servicos = [serializar(s) for s in db.servicos.find()]
    return jsonify(servicos)

@app.route("/servicos/<id>", methods=["GET"])
def buscar_servico(id):
    db = get_db()
    try:
        servico = db.servicos.find_one({"_id": ObjectId(id)})
    except Exception:
        return jsonify({"erro": "ID inválido"}), 400
    if not servico:
        return jsonify({"erro": "Serviço não encontrado"}), 404
    return jsonify(serializar(servico))

@app.route("/servicos", methods=["POST"])
def cadastrar_servico():
    data = request.get_json()
    if not data or not data.get("nome"):
        return jsonify({"erro": "Campo 'nome' é obrigatório"}), 400
    db = get_db()
    resultado = db.servicos.insert_one({
        "nome": data["nome"],
        "preco": data.get("preco", 0.0),
        "duracao_min": data.get("duracao_min", 30),
        "ativo": data.get("ativo", True)
    })
    return jsonify({"mensagem": "Serviço cadastrado com sucesso", "id": str(resultado.inserted_id)}), 201

@app.route("/servicos/<id>", methods=["PUT"])
def atualizar_servico(id):
    data = request.get_json()
    db = get_db()
    try:
        resultado = db.servicos.update_one(
            {"_id": ObjectId(id)},
            {"$set": {k: v for k, v in data.items()}}
        )
    except Exception:
        return jsonify({"erro": "ID inválido"}), 400
    if resultado.matched_count == 0:
        return jsonify({"erro": "Serviço não encontrado"}), 404
    return jsonify({"mensagem": "Serviço atualizado com sucesso"})

@app.route("/servicos/<id>", methods=["DELETE"])
def deletar_servico(id):
    db = get_db()
    try:
        resultado = db.servicos.delete_one({"_id": ObjectId(id)})
    except Exception:
        return jsonify({"erro": "ID inválido"}), 400
    if resultado.deleted_count == 0:
        return jsonify({"erro": "Serviço não encontrado"}), 404
    return jsonify({"mensagem": "Serviço removido com sucesso"})

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "servico": "api-servicos"})

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5001, debug=True)
