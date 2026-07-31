"""
Bonato Web Studio — aplicação Flask gerada pelo Site Creator.

Rotas:
    GET  /            -> página inicial
    GET  /sobre        -> página sobre
    GET  /servicos      -> lista de serviços
    GET  /projetos      -> portfólio de projetos
    GET  /contato       -> formulário de contato
    POST /contato       -> processa o envio do formulário de contato
"""

import json
import os
import re
from datetime import datetime
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "troque-esta-chave-em-producao")

BASE_DIR = Path(__file__).resolve().parent
ARQUIVO_MENSAGENS = BASE_DIR / "data" / "mensagens.json"

REGEX_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

SERVICOS = [{'titulo': 'Desenvolvimento Web', 'descricao': 'Sites e sistemas sob medida, do zero, com Python e Flask.'}, {'titulo': 'Automação', 'descricao': 'Scripts e ferramentas que eliminam tarefas manuais repetitivas.'}, {'titulo': 'Consultoria Técnica', 'descricao': 'Apoio para planejar arquitetura, deploy e boas práticas.'}]

PROJETOS = [{'titulo': 'Projeto Exemplo 1', 'descricao': 'Descrição breve do projeto e tecnologias usadas.', 'link': '#'}, {'titulo': 'Projeto Exemplo 2', 'descricao': 'Descrição breve do projeto e tecnologias usadas.', 'link': '#'}]


@app.context_processor
def variaveis_globais():
    """Disponibiliza variáveis para todos os templates (usadas no base.html)."""
    return {
        "titulo_site": "Bonato Web Studio",
        "descricao_site": "Sites e sistemas web sob medida, feitos com Python e Flask",
        "autor_site": "Leandro Bonato",
        "ano_atual": datetime.now().year,
    }


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/sobre")
def sobre():
    return render_template("sobre.html")


@app.route("/servicos")
def servicos():
    return render_template("servicos.html", servicos=SERVICOS)


@app.route("/projetos")
def projetos():
    return render_template("projetos.html", projetos=PROJETOS)


@app.route("/contato", methods=["GET", "POST"])
def contato():
    if request.method == "POST":
        dados = {
            "nome": request.form.get("nome", "").strip(),
            "email": request.form.get("email", "").strip(),
            "assunto": request.form.get("assunto", "").strip(),
            "mensagem": request.form.get("mensagem", "").strip(),
        }

        erros = validar_formulario(dados)

        if erros:
            for erro in erros:
                flash(erro, "erro")
            return render_template("contato.html", dados=dados), 400

        salvar_mensagem(dados)
        flash("Mensagem enviada com sucesso! Retornaremos em breve.", "sucesso")
        return redirect(url_for("contato"))

    return render_template("contato.html", dados={})


def validar_formulario(dados: dict) -> list[str]:
    erros = []
    if len(dados["nome"]) < 2:
        erros.append("Informe um nome válido (mínimo 2 caracteres).")
    if not REGEX_EMAIL.match(dados["email"]):
        erros.append("Informe um e-mail válido.")
    if len(dados["mensagem"]) < 10:
        erros.append("A mensagem deve ter pelo menos 10 caracteres.")
    return erros


def salvar_mensagem(dados: dict) -> None:
    """Persiste a mensagem recebida em um arquivo JSON local."""
    ARQUIVO_MENSAGENS.parent.mkdir(parents=True, exist_ok=True)

    mensagens = []
    if ARQUIVO_MENSAGENS.exists():
        try:
            mensagens = json.loads(ARQUIVO_MENSAGENS.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            mensagens = []

    dados["recebido_em"] = datetime.now().isoformat(timespec="seconds")
    mensagens.append(dados)

    ARQUIVO_MENSAGENS.write_text(
        json.dumps(mensagens, ensure_ascii=False, indent=2), encoding="utf-8"
    )


@app.errorhandler(404)
def pagina_nao_encontrada(_erro):
    return render_template("404.html"), 404


if __name__ == "__main__":
    porta = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "1") == "1"
    app.run(host="0.0.0.0", port=porta, debug=debug)
