"""
Motor de geração de sites.

Este módulo constrói, usando apenas a biblioteca padrão do Python (pathlib,
dataclasses, datetime), a estrutura completa de um site Flask funcional:
rotas, páginas HTML, formulário de contato, CSS/JS estático e os arquivos
necessários para publicação gratuita no Heroku (Procfile, runtime.txt,
requirements.txt).

Nenhuma dependência externa é usada para *gerar* o site — Flask só é
necessário para *executar* o site já gerado.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path


@dataclass
class SiteConfig:
    """Configuração usada para personalizar o site gerado."""

    nome: str                              # slug da pasta/projeto, ex: "meu-site"
    titulo: str = "Meu Site"               # nome exibido no site
    descricao: str = "Um site criado com o Site Creator"
    autor: str = "Seu Nome"
    email_contato: str = "contato@exemplo.com"
    cor_primaria: str = "#2563eb"
    cor_escura: str = "#1e3a8a"
    servicos: list[dict] = field(default_factory=lambda: [
        {"titulo": "Desenvolvimento Web", "descricao": "Sites e sistemas sob medida, do zero, com Python e Flask."},
        {"titulo": "Automação", "descricao": "Scripts e ferramentas que eliminam tarefas manuais repetitivas."},
        {"titulo": "Consultoria Técnica", "descricao": "Apoio para planejar arquitetura, deploy e boas práticas."},
    ])
    projetos: list[dict] = field(default_factory=lambda: [
        {"titulo": "Projeto Exemplo 1", "descricao": "Descrição breve do projeto e tecnologias usadas.", "link": "#"},
        {"titulo": "Projeto Exemplo 2", "descricao": "Descrição breve do projeto e tecnologias usadas.", "link": "#"},
    ])

    @property
    def ano(self) -> int:
        return datetime.now().year


class SiteGenerator:
    """Gera, em disco, a estrutura completa de um site Flask a partir de um SiteConfig."""

    def __init__(self, config: SiteConfig, saida: Path):
        self.cfg = config
        self.raiz = Path(saida) / config.nome

    # ------------------------------------------------------------------ #
    # Orquestração
    # ------------------------------------------------------------------ #
    def gerar(self, forcar: bool = False) -> Path:
        if self.raiz.exists() and any(self.raiz.iterdir()) and not forcar:
            raise FileExistsError(
                f"A pasta '{self.raiz}' já existe e não está vazia. "
                "Use --forcar para sobrescrever."
            )

        for pasta in (
            self.raiz,
            self.raiz / "templates",
            self.raiz / "static" / "css",
            self.raiz / "static" / "js",
            self.raiz / "data",
        ):
            pasta.mkdir(parents=True, exist_ok=True)

        arquivos = {
            self.raiz / "app.py": self._app_py(),
            self.raiz / "requirements.txt": self._requirements_txt(),
            self.raiz / "Procfile": self._procfile(),
            self.raiz / "runtime.txt": self._runtime_txt(),
            self.raiz / ".python-version": self._python_version(),
            self.raiz / ".gitignore": self._gitignore(),
            self.raiz / "README.md": self._readme_site(),
            self.raiz / "templates" / "base.html": self._base_html(),
            self.raiz / "templates" / "index.html": self._index_html(),
            self.raiz / "templates" / "sobre.html": self._sobre_html(),
            self.raiz / "templates" / "servicos.html": self._servicos_html(),
            self.raiz / "templates" / "projetos.html": self._projetos_html(),
            self.raiz / "templates" / "contato.html": self._contato_html(),
            self.raiz / "templates" / "404.html": self._404_html(),
            self.raiz / "static" / "css" / "style.css": self._style_css(),
            self.raiz / "static" / "js" / "script.js": self._script_js(),
            self.raiz / "data" / ".gitkeep": "",
        }

        for caminho, conteudo in arquivos.items():
            caminho.write_text(conteudo, encoding="utf-8")

        return self.raiz

    # ------------------------------------------------------------------ #
    # app.py — a aplicação Flask em si
    # ------------------------------------------------------------------ #
    def _app_py(self) -> str:
        c = self.cfg
        return f'''"""
{c.titulo} — aplicação Flask gerada pelo Site Creator.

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

REGEX_EMAIL = re.compile(r"^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$")

SERVICOS = {c.servicos!r}

PROJETOS = {c.projetos!r}


@app.context_processor
def variaveis_globais():
    """Disponibiliza variáveis para todos os templates (usadas no base.html)."""
    return {{
        "titulo_site": "{c.titulo}",
        "descricao_site": "{c.descricao}",
        "autor_site": "{c.autor}",
        "ano_atual": datetime.now().year,
    }}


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
        dados = {{
            "nome": request.form.get("nome", "").strip(),
            "email": request.form.get("email", "").strip(),
            "assunto": request.form.get("assunto", "").strip(),
            "mensagem": request.form.get("mensagem", "").strip(),
        }}

        erros = validar_formulario(dados)

        if erros:
            for erro in erros:
                flash(erro, "erro")
            return render_template("contato.html", dados=dados), 400

        salvar_mensagem(dados)
        flash("Mensagem enviada com sucesso! Retornaremos em breve.", "sucesso")
        return redirect(url_for("contato"))

    return render_template("contato.html", dados={{}})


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
'''

    # ------------------------------------------------------------------ #
    # Templates HTML
    # ------------------------------------------------------------------ #
    def _base_html(self) -> str:
        return '''<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block titulo %}{{ titulo_site }}{% endblock %}</title>
    <meta name="description" content="{{ descricao_site }}">
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>
    <header class="cabecalho">
        <nav class="navbar">
            <a href="{{ url_for('home') }}" class="marca">{{ titulo_site }}</a>
            <button class="menu-toggle" id="menu-toggle" aria-label="Abrir menu">
                <span></span><span></span><span></span>
            </button>
            <ul class="menu" id="menu">
                <li><a href="{{ url_for('home') }}">Início</a></li>
                <li><a href="{{ url_for('sobre') }}">Sobre</a></li>
                <li><a href="{{ url_for('servicos') }}">Serviços</a></li>
                <li><a href="{{ url_for('projetos') }}">Projetos</a></li>
                <li><a href="{{ url_for('contato') }}" class="botao-nav">Contato</a></li>
            </ul>
        </nav>
    </header>

    <main>
        {% with mensagens = get_flashed_messages(with_categories=true) %}
            {% if mensagens %}
                <div class="flash-container">
                    {% for categoria, mensagem in mensagens %}
                        <div class="flash flash-{{ categoria }}">{{ mensagem }}</div>
                    {% endfor %}
                </div>
            {% endif %}
        {% endwith %}

        {% block conteudo %}{% endblock %}
    </main>

    <footer class="rodape">
        <p>&copy; {{ ano_atual }} {{ titulo_site }}. Todos os direitos reservados.</p>
        <p class="rodape-autor">Criado por {{ autor_site }} com Python + Flask.</p>
    </footer>

    <script src="{{ url_for('static', filename='js/script.js') }}"></script>
</body>
</html>
'''

    def _index_html(self) -> str:
        return '''{% extends "base.html" %}
{% block titulo %}{{ titulo_site }} — Início{% endblock %}
{% block conteudo %}
<section class="hero">
    <div class="hero-conteudo">
        <h1>{{ titulo_site }}</h1>
        <p class="hero-subtitulo">{{ descricao_site }}</p>
        <div class="hero-acoes">
            <a href="{{ url_for('servicos') }}" class="botao botao-primario">Ver serviços</a>
            <a href="{{ url_for('contato') }}" class="botao botao-secundario">Fale comigo</a>
        </div>
    </div>
</section>

<section class="secao">
    <h2>Por que este site?</h2>
    <div class="grade-cartoes">
        <div class="cartao">
            <h3>100% Python</h3>
            <p>Backend construído do zero com Flask, sem frameworks pesados.</p>
        </div>
        <div class="cartao">
            <h3>Rotas &amp; Formulários</h3>
            <p>Páginas dinâmicas e um formulário de contato com validação real.</p>
        </div>
        <div class="cartao">
            <h3>Pronto para deploy</h3>
            <p>Já vem com Procfile e requirements.txt para publicar no Heroku.</p>
        </div>
    </div>
</section>
{% endblock %}
'''

    def _sobre_html(self) -> str:
        return '''{% extends "base.html" %}
{% block titulo %}Sobre — {{ titulo_site }}{% endblock %}
{% block conteudo %}
<section class="secao secao-estreita">
    <h1>Sobre</h1>
    <p>
        Este site foi gerado automaticamente pelo <strong>Site Creator</strong>,
        uma ferramenta em Python que cria sites Flask completos e funcionais,
        prontos para serem personalizados e publicados.
    </p>
    <p>
        Edite este texto em <code>templates/sobre.html</code> para contar sua
        própria história, experiência e diferenciais.
    </p>
</section>
{% endblock %}
'''

    def _servicos_html(self) -> str:
        return '''{% extends "base.html" %}
{% block titulo %}Serviços — {{ titulo_site }}{% endblock %}
{% block conteudo %}
<section class="secao">
    <h1>Serviços</h1>
    <div class="grade-cartoes">
        {% for servico in servicos %}
        <div class="cartao">
            <h3>{{ servico.titulo }}</h3>
            <p>{{ servico.descricao }}</p>
        </div>
        {% endfor %}
    </div>
</section>
{% endblock %}
'''

    def _projetos_html(self) -> str:
        return '''{% extends "base.html" %}
{% block titulo %}Projetos — {{ titulo_site }}{% endblock %}
{% block conteudo %}
<section class="secao">
    <h1>Projetos</h1>
    <div class="grade-cartoes">
        {% for projeto in projetos %}
        <div class="cartao">
            <h3>{{ projeto.titulo }}</h3>
            <p>{{ projeto.descricao }}</p>
            <a href="{{ projeto.link }}" class="link-cartao">Ver projeto &rarr;</a>
        </div>
        {% endfor %}
    </div>
</section>
{% endblock %}
'''

    def _contato_html(self) -> str:
        return '''{% extends "base.html" %}
{% block titulo %}Contato — {{ titulo_site }}{% endblock %}
{% block conteudo %}
<section class="secao secao-estreita">
    <h1>Contato</h1>
    <p>Preencha o formulário abaixo. Todos os campos são obrigatórios.</p>

    <form method="POST" action="{{ url_for('contato') }}" class="formulario" novalidate>
        <div class="campo">
            <label for="nome">Nome</label>
            <input type="text" id="nome" name="nome" value="{{ dados.get('nome', '') }}" required minlength="2">
        </div>

        <div class="campo">
            <label for="email">E-mail</label>
            <input type="email" id="email" name="email" value="{{ dados.get('email', '') }}" required>
        </div>

        <div class="campo">
            <label for="assunto">Assunto</label>
            <input type="text" id="assunto" name="assunto" value="{{ dados.get('assunto', '') }}">
        </div>

        <div class="campo">
            <label for="mensagem">Mensagem</label>
            <textarea id="mensagem" name="mensagem" rows="6" required minlength="10">{{ dados.get('mensagem', '') }}</textarea>
        </div>

        <button type="submit" class="botao botao-primario">Enviar mensagem</button>
    </form>
</section>
{% endblock %}
'''

    def _404_html(self) -> str:
        return '''{% extends "base.html" %}
{% block titulo %}Página não encontrada — {{ titulo_site }}{% endblock %}
{% block conteudo %}
<section class="secao secao-estreita secao-centralizada">
    <h1>404</h1>
    <p>A página que você procura não existe ou foi movida.</p>
    <a href="{{ url_for('home') }}" class="botao botao-primario">Voltar ao início</a>
</section>
{% endblock %}
'''

    # ------------------------------------------------------------------ #
    # CSS / JS estáticos
    # ------------------------------------------------------------------ #
    def _style_css(self) -> str:
        c = self.cfg
        return f''':root {{
    --cor-primaria: {c.cor_primaria};
    --cor-escura: {c.cor_escura};
    --cor-texto: #1f2937;
    --cor-texto-suave: #4b5563;
    --cor-fundo: #ffffff;
    --cor-fundo-suave: #f3f4f6;
    --cor-borda: #e5e7eb;
    --sombra: 0 1px 3px rgba(0, 0, 0, 0.1), 0 1px 2px rgba(0, 0, 0, 0.06);
    --raio: 10px;
}}

* {{ box-sizing: border-box; }}

body {{
    margin: 0;
    font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
    color: var(--cor-texto);
    background: var(--cor-fundo);
    line-height: 1.6;
}}

a {{ color: var(--cor-primaria); text-decoration: none; }}
a:hover {{ text-decoration: underline; }}

/* Cabeçalho / navegação */
.cabecalho {{
    border-bottom: 1px solid var(--cor-borda);
    position: sticky;
    top: 0;
    background: var(--cor-fundo);
    z-index: 10;
}}

.navbar {{
    max-width: 1100px;
    margin: 0 auto;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 1rem 1.5rem;
}}

.marca {{
    font-weight: 700;
    font-size: 1.25rem;
    color: var(--cor-texto);
}}
.marca:hover {{ text-decoration: none; }}

.menu {{
    list-style: none;
    display: flex;
    gap: 1.5rem;
    margin: 0;
    padding: 0;
    align-items: center;
}}

.menu a {{ color: var(--cor-texto-suave); font-weight: 500; }}
.menu a:hover {{ color: var(--cor-primaria); text-decoration: none; }}

.botao-nav {{
    background: var(--cor-primaria);
    color: #fff !important;
    padding: 0.5rem 1rem;
    border-radius: var(--raio);
}}

.menu-toggle {{
    display: none;
    flex-direction: column;
    gap: 4px;
    background: none;
    border: none;
    cursor: pointer;
    padding: 0.5rem;
}}
.menu-toggle span {{
    width: 24px;
    height: 2px;
    background: var(--cor-texto);
}}

/* Hero */
.hero {{
    background: linear-gradient(135deg, var(--cor-primaria), var(--cor-escura));
    color: #fff;
    padding: 5rem 1.5rem;
    text-align: center;
}}
.hero-conteudo {{ max-width: 700px; margin: 0 auto; }}
.hero h1 {{ font-size: 2.5rem; margin-bottom: 0.5rem; }}
.hero-subtitulo {{ font-size: 1.15rem; opacity: 0.9; margin-bottom: 2rem; }}
.hero-acoes {{ display: flex; gap: 1rem; justify-content: center; flex-wrap: wrap; }}

/* Botões */
.botao {{
    display: inline-block;
    padding: 0.75rem 1.5rem;
    border-radius: var(--raio);
    font-weight: 600;
    cursor: pointer;
    border: 2px solid transparent;
}}
.botao-primario {{ background: #fff; color: var(--cor-primaria); }}
.botao-primario:hover {{ opacity: 0.9; text-decoration: none; }}
.botao-secundario {{ border-color: #fff; color: #fff; }}
.botao-secundario:hover {{ background: rgba(255,255,255,0.15); text-decoration: none; }}

/* Seções */
.secao {{ max-width: 1100px; margin: 0 auto; padding: 3.5rem 1.5rem; }}
.secao-estreita {{ max-width: 700px; }}
.secao-centralizada {{ text-align: center; }}
.secao h1 {{ margin-bottom: 1rem; }}
.secao h2 {{ margin-bottom: 1.5rem; }}

.grade-cartoes {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 1.5rem;
    margin-top: 1.5rem;
}}

.cartao {{
    background: var(--cor-fundo-suave);
    border: 1px solid var(--cor-borda);
    border-radius: var(--raio);
    padding: 1.5rem;
}}
.cartao h3 {{ margin-top: 0; color: var(--cor-primaria); }}
.link-cartao {{ font-weight: 600; }}

/* Formulário */
.formulario {{ display: flex; flex-direction: column; gap: 1.25rem; margin-top: 2rem; }}
.campo {{ display: flex; flex-direction: column; gap: 0.4rem; }}
.campo label {{ font-weight: 600; font-size: 0.9rem; }}
.campo input, .campo textarea {{
    padding: 0.7rem 0.9rem;
    border: 1px solid var(--cor-borda);
    border-radius: var(--raio);
    font-size: 1rem;
    font-family: inherit;
}}
.campo input:focus, .campo textarea:focus {{
    outline: none;
    border-color: var(--cor-primaria);
}}
.formulario .botao {{ align-self: flex-start; background: var(--cor-primaria); color: #fff; }}
.formulario .botao:hover {{ opacity: 0.9; }}

/* Flash messages */
.flash-container {{ max-width: 1100px; margin: 1rem auto 0; padding: 0 1.5rem; }}
.flash {{
    padding: 0.9rem 1.1rem;
    border-radius: var(--raio);
    margin-bottom: 0.75rem;
    font-weight: 500;
}}
.flash-sucesso {{ background: #dcfce7; color: #166534; border: 1px solid #86efac; }}
.flash-erro {{ background: #fee2e2; color: #991b1b; border: 1px solid #fca5a5; }}

/* Rodapé */
.rodape {{
    text-align: center;
    padding: 2rem 1.5rem;
    border-top: 1px solid var(--cor-borda);
    color: var(--cor-texto-suave);
    font-size: 0.9rem;
}}
.rodape-autor {{ margin-top: 0.25rem; font-size: 0.8rem; }}

/* Responsivo */
@media (max-width: 720px) {{
    .menu-toggle {{ display: flex; }}
    .menu {{
        position: absolute;
        top: 100%;
        left: 0;
        right: 0;
        background: var(--cor-fundo);
        flex-direction: column;
        align-items: flex-start;
        padding: 1rem 1.5rem;
        border-bottom: 1px solid var(--cor-borda);
        display: none;
    }}
    .menu.aberto {{ display: flex; }}
    .hero h1 {{ font-size: 2rem; }}
}}
'''

    def _script_js(self) -> str:
        return '''document.addEventListener("DOMContentLoaded", () => {
    const toggle = document.getElementById("menu-toggle");
    const menu = document.getElementById("menu");

    if (toggle && menu) {
        toggle.addEventListener("click", () => {
            menu.classList.toggle("aberto");
        });
    }

    // Marca o link do menu correspondente à página atual como ativo.
    const caminhoAtual = window.location.pathname;
    document.querySelectorAll(".menu a").forEach((link) => {
        if (link.getAttribute("href") === caminhoAtual) {
            link.style.color = "var(--cor-primaria)";
        }
    });
});
'''

    # ------------------------------------------------------------------ #
    # Arquivos de configuração / deploy
    # ------------------------------------------------------------------ #
    def _requirements_txt(self) -> str:
        return "Flask==3.0.3\ngunicorn==22.0.0\n"

    def _procfile(self) -> str:
        return "web: gunicorn app:app\n"

    def _runtime_txt(self) -> str:
        return "python-3.12.4\n"

    def _python_version(self) -> str:
        return "3.12.4\n"

    def _gitignore(self) -> str:
        return '''__pycache__/
*.pyc
.venv/
venv/
env/
.env
data/mensagens.json
.DS_Store
'''

    def _readme_site(self) -> str:
        c = self.cfg
        return f'''# {c.titulo}

{c.descricao}

Site gerado com [Site Creator](https://github.com/) — um gerador de sites Flask em Python.

## Rodar localmente

```bash
python -m venv venv
venv\\Scripts\\activate        # Windows
source venv/bin/activate       # Linux/Mac

pip install -r requirements.txt
python app.py
```

Acesse `http://localhost:5000`.

## Publicar no Heroku

```bash
heroku login
heroku create {c.nome}
git init
git add .
git commit -m "Primeiro deploy"
git push heroku main
heroku open
```

Consulte o `DOCUMENTATION.md` do Site Creator para o passo a passo completo.
'''
