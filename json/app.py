from flask import Flask, jsonify, render_template, request
import json
import os

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PASTA_ARQUIVOS = os.path.join(BASE_DIR, "arquivos")
ARQUIVO = os.path.join(PASTA_ARQUIVOS, "biblioteca.json")


def carregar_livros():
    if not os.path.exists(PASTA_ARQUIVOS):
        os.makedirs(PASTA_ARQUIVOS)

    if not os.path.exists(ARQUIVO):
        with open(ARQUIVO, "w", encoding="utf-8") as arquivo:
            json.dump([], arquivo, ensure_ascii=False, indent=4)

    with open(ARQUIVO, "r", encoding="utf-8") as arquivo:
        try:
            return json.load(arquivo)
        except json.JSONDecodeError:
            return []


def salvar_livros(livros):
    if not os.path.exists(PASTA_ARQUIVOS):
        os.makedirs(PASTA_ARQUIVOS)

    with open(ARQUIVO, "w", encoding="utf-8") as arquivo:
        json.dump(livros, arquivo, ensure_ascii=False, indent=4)


@app.route("/")
def home():
    livros = carregar_livros()
    return render_template("index.html", livros=livros)


@app.route("/api")
def api():
    return jsonify({
        "mensagem": "API da Biblioteca funcionando",
        "rotas": {
            "GET /livros": "Listar todos os livros",
            "GET /livros/<isbn>": "Buscar livro por ISBN",
            "POST /livros": "Cadastrar novo livro",
            "PUT /livros/<isbn>": "Alterar livro",
            "DELETE /livros/<isbn>": "Excluir livro"
        }
    })


@app.route("/livros", methods=["GET"])
def listar_livros():
    livros = carregar_livros()
    return jsonify(livros), 200


@app.route("/livros/<isbn>", methods=["GET"])
def buscar_livro(isbn):
    livros = carregar_livros()

    for livro in livros:
        if livro.get("isbn") == isbn:
            return jsonify(livro), 200

    return jsonify({"erro": "Livro não encontrado"}), 404


@app.route("/livros", methods=["POST"])
def cadastrar_livro():
    dados = request.get_json()

    if not dados:
        return jsonify({"erro": "Envie os dados em JSON"}), 400

    campos_obrigatorios = [
        "isbn",
        "titulo",
        "autor",
        "editora",
        "genero",
        "ano_publicacao",
        "paginas",
        "localizacao"
    ]

    for campo in campos_obrigatorios:
        if not dados.get(campo):
            return jsonify({"erro": f"O campo '{campo}' é obrigatório"}), 400

    livros = carregar_livros()

    for livro in livros:
        if livro.get("isbn") == dados.get("isbn"):
            return jsonify({"erro": "Já existe um livro com esse ISBN"}), 409

    novo_livro = {
        "isbn": dados.get("isbn"),
        "titulo": dados.get("titulo"),
        "autor": dados.get("autor"),
        "editora": dados.get("editora"),
        "genero": dados.get("genero"),
        "ano_publicacao": dados.get("ano_publicacao"),
        "paginas": dados.get("paginas"),
        "status": dados.get("status", "disponivel"),
        "localizacao": dados.get("localizacao")
    }

    livros.append(novo_livro)
    salvar_livros(livros)

    return jsonify({
        "mensagem": "Livro cadastrado com sucesso",
        "livro": novo_livro
    }), 201


@app.route("/livros/<isbn>", methods=["PUT"])
def alterar_livro(isbn):
    dados = request.get_json()

    if not dados:
        return jsonify({"erro": "Envie os dados em JSON"}), 400

    livros = carregar_livros()

    for livro in livros:
        if livro.get("isbn") == isbn:
            livro["titulo"] = dados.get("titulo", livro.get("titulo"))
            livro["autor"] = dados.get("autor", livro.get("autor"))
            livro["editora"] = dados.get("editora", livro.get("editora"))
            livro["genero"] = dados.get("genero", livro.get("genero"))
            livro["ano_publicacao"] = dados.get(
                "ano_publicacao",
                livro.get("ano_publicacao")
            )
            livro["paginas"] = dados.get("paginas", livro.get("paginas"))
            livro["status"] = dados.get("status", livro.get("status"))
            livro["localizacao"] = dados.get("localizacao", livro.get("localizacao"))

            salvar_livros(livros)

            return jsonify({
                "mensagem": "Livro alterado com sucesso",
                "livro": livro
            }), 200

    return jsonify({"erro": "Livro não encontrado"}), 404


@app.route("/livros/<isbn>", methods=["DELETE"])
def excluir_livro(isbn):
    livros = carregar_livros()

    for livro in livros:
        if livro.get("isbn") == isbn:
            livros.remove(livro)
            salvar_livros(livros)

            return jsonify({
                "mensagem": "Livro excluído com sucesso",
                "livro": livro
            }), 200

    return jsonify({"erro": "Livro não encontrado"}), 404


if __name__ == "__main__":
    app.run(debug=True, port=5001)
