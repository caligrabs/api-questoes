import os
from flask import Flask, jsonify
from api_questoes import ErroConsultaSupabase, buscar_correta, buscar_dica, buscar_questao

app = Flask(__name__)


@app.get("/health")
def health():
    return jsonify({"status": "ok"}), 200


@app.get("/questoes/<int:numero>")
def rota_questao(numero: int):
    try:
        questao = buscar_questao(numero)
    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400
    except ErroConsultaSupabase as erro:
        return jsonify({"erro": str(erro)}), int(erro.status)

    if questao is None:
        return jsonify({"erro": "Questão não encontrada."}), 404
    return jsonify(questao), 200


@app.get("/questoes/<int:numero>/correta")
def rota_correta(numero: int):
    try:
        correta = buscar_correta(numero)
    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 404
    except ErroConsultaSupabase as erro:
        return jsonify({"erro": str(erro)}), int(erro.status)

    return jsonify({"numero": numero, "correta": correta}), 200


@app.get("/dica/<int:numero>")
def rota_dica(numero: int):
    try:
        dica = buscar_dica(numero)
    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400
    except ErroConsultaSupabase as erro:
        return jsonify({"erro": str(erro)}), int(erro.status)

    return jsonify({"numero": numero, "dica": dica}), 200


if __name__ == "__main__":
    porta = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=porta)
