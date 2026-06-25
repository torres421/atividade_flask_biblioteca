from flask import Flask, flash, jsonify, redirect, render_template, request, url_for
import json
import os

app = Flask(__name__)
app.secret_key = "biblioteca-flask"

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


def montar_livro(dados):
    return {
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


def campos_obrigatorios_preenchidos(dados):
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
            return False, campo

    return True, None


def dados_do_formulario():
    return {
        "isbn": request.form.get("isbn", "").strip(),
        "titulo": request.form.get("titulo", "").strip(),
        "autor": request.form.get("autor", "").strip(),
        "editora": request.form.get("editora", "").strip(),
        "genero": request.form.get("genero", "").strip(),
        "ano_publicacao": request.form.get("ano_publicacao", "").strip(),
        "paginas": request.form.get("paginas", "").strip(),
        "status": request.form.get("status", "disponivel").strip(),
        "localizacao": request.form.get("localizacao", "").strip()
    }


@app.route("/")
def home():
    livros = carregar_livros()
    return render_template("index.html", livros=livros)


@app.route("/cadastrar", methods=["POST"])
def cadastrar_livro_formulario():
    dados = dados_do_formulario()
    valido, campo = campos_obrigatorios_preenchidos(dados)

    if not valido:
        flash(f"O campo '{campo}' é obrigatório.", "danger")
        return redirect(url_for("home"))

    livros = carregar_livros()

    for livro in livros:
        if livro.get("isbn") == dados.get("isbn"):
            flash("Já existe um livro com esse ISBN.", "danger")
            return redirect(url_for("home"))

    livros.append(montar_livro(dados))
    salvar_livros(livros)
    flash("Livro cadastrado com sucesso.", "success")
    return redirect(url_for("home"))


@app.route("/atualizar", methods=["GET", "POST"])
def atualizar_livro_formulario():
    livros = carregar_livros()

    if request.method == "GET":
        isbn = request.args.get("isbn")

        if not isbn:
            flash("Informe o ISBN do livro que deseja atualizar.", "danger")
            return redirect(url_for("home"))

        for livro in livros:
            if livro.get("isbn") == isbn:
                return render_template("atualizar.html", livro=livro)

        flash("Livro não encontrado para atualização.", "danger")
        return redirect(url_for("home"))

    dados = dados_do_formulario()
    valido, campo = campos_obrigatorios_preenchidos(dados)

    if not valido:
        flash(f"O campo '{campo}' é obrigatório.", "danger")
        return redirect(url_for("atualizar_livro_formulario", isbn=dados.get("isbn")))

    for livro in livros:
        if livro.get("isbn") == dados.get("isbn"):
            livro.update(montar_livro(dados))
            salvar_livros(livros)
            flash("Livro atualizado com sucesso.", "success")
            return redirect(url_for("home"))

    flash("Livro não encontrado para atualização.", "danger")
    return redirect(url_for("home"))


@app.route("/deletar/<isbn>", methods=["POST"])
def deletar_livro_formulario(isbn):
    livros = carregar_livros()

    for livro in livros:
        if livro.get("isbn") == isbn:
            livros.remove(livro)
            salvar_livros(livros)
            flash("Livro removido com sucesso.", "success")
            return redirect(url_for("home"))

    flash("Livro não encontrado para exclusão.", "danger")
    return redirect(url_for("home"))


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

    valido, campo = campos_obrigatorios_preenchidos(dados)

    if not valido:
        return jsonify({"erro": f"O campo '{campo}' é obrigatório"}), 400

    livros = carregar_livros()

    for livro in livros:
        if livro.get("isbn") == dados.get("isbn"):
            return jsonify({"erro": "Já existe um livro com esse ISBN"}), 409

    novo_livro = montar_livro(dados)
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
            for campo, valor in dados.items():
                if campo != "isbn":
                    livro[campo] = valor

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
