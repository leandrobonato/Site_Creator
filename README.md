# Site Creator

**Gerador de sites Flask, escrito 100% em Python, do zero.**
Crie um site institucional completo — com páginas, rotas e formulário de contato funcionais — em segundos, e publique-o gratuitamente na web.

---

## ✨ O que é

O **Site Creator** é uma ferramenta de linha de comando que gera a estrutura completa de um site profissional pronto para uso: backend em Flask, páginas HTML responsivas, CSS próprio (sem dependências externas de front-end) e todos os arquivos necessários para publicação em produção.

Não é um template estático — é um **programa Python** que escreve, ele mesmo, o código-fonte de outro site funcional.

## 🚀 Funcionalidades

- **Geração 100% em Python** — nenhum arquivo é copiado; tudo é escrito programaticamente a partir de um único comando.
- **Site Flask real e funcional** — não é uma maquete: roda localmente com `python app.py` e responde a requisições de verdade.
- **Rotas, páginas e formulário** — Início, Sobre, Serviços, Projetos e Contato, com formulário validado no servidor (nome, e-mail e mensagem).
- **Persistência simples** — mensagens do formulário de contato são salvas em `data/mensagens.json`, sem necessidade de banco de dados.
- **Design responsivo** próprio, com menu mobile, cartões de serviço/projeto e mensagens de sucesso/erro (flash messages).
- **Pronto para deploy gratuito** — já inclui `Procfile`, `runtime.txt` e `requirements.txt` para publicar no Heroku em minutos.
- **Zero dependências pesadas** — a única biblioteca de terceiros usada pelo site gerado é o **Flask** (+ `gunicorn`, exigido pelo próprio Heroku para servir a aplicação em produção).
- **100% personalizável** — título, descrição, autor, cor primária, serviços e projetos são parametrizáveis via linha de comando ou modo interativo.

## 🧱 Stack

| Camada             | Tecnologia               |
|--------------------|---------------------------|
| Backend            | Python 3.12 + Flask       |
| Templates          | Jinja2 (embutido no Flask)|
| Front-end          | HTML5 + CSS3 puro         |
| Servidor de produção | Gunicorn                |
| Deploy             | Heroku                    |

## ⚡ Quick start

```bash
git clone <este-repositorio>
cd Site_Creator
pip install -r requirements.txt

python create_site.py minha-empresa \
    --titulo "Minha Empresa" \
    --descricao "Soluções digitais sob medida" \
    --autor "Seu Nome" \
    --cor "#2563eb"
```

Isso cria a pasta `minha-empresa/` com um site Flask completo. Para rodar:

```bash
cd minha-empresa
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux/Mac

pip install -r requirements.txt
python app.py
```

Acesse `http://localhost:5000`.

> Prefere responder a perguntas em vez de decorar flags? Rode `python create_site.py` sem argumentos para o modo interativo.

## 📁 Estrutura do projeto

```
Site_Creator/
├── create_site.py           # CLI do gerador
├── site_creator/
│   ├── __init__.py
│   └── generator.py         # motor de geração (SiteConfig + SiteGenerator)
├── exemplo-site/            # site de exemplo já gerado, pronto para rodar
├── requirements.txt
├── README.md
└── DOCUMENTATION.md
```

Cada site gerado tem, por sua vez, esta estrutura:

```
meu-site/
├── app.py                   # aplicação Flask (rotas + formulário)
├── requirements.txt
├── Procfile                 # comando de start para o Heroku
├── runtime.txt / .python-version
├── data/                    # mensagens de contato (JSON)
├── static/
│   ├── css/style.css
│   └── js/script.js
└── templates/
    ├── base.html
    ├── index.html, sobre.html, servicos.html, projetos.html, contato.html
    └── 404.html
```

## ☁️ Deploy gratuito no Heroku

```bash
cd minha-empresa
heroku login
heroku create minha-empresa
git init && git add . && git commit -m "Primeiro deploy"
git push heroku main
heroku open
```

O passo a passo detalhado, incluindo variáveis de ambiente e solução de problemas comuns, está em [DOCUMENTATION.md](DOCUMENTATION.md).

## 🖼️ Demonstração

Um site de exemplo já gerado está disponível em [`exemplo-site/`](exemplo-site) — rode-o localmente para ver o resultado antes de gerar o seu.

## 📄 Licença

MIT — use, modifique e reutilize livremente em projetos pessoais e comerciais.

## 👤 Autor

Desenvolvido por **Leandro Miozzo Bonato** como parte de um portfólio de projetos em Python.
