# Documentação Técnica — Site Creator

Documentação de referência para quem vai usar, manter ou estender o gerador de sites.
Para uma visão geral "de portfólio", veja o [README.md](README.md).

## Sumário

1. [Arquitetura](#1-arquitetura)
2. [Uso do CLI](#2-uso-do-cli)
3. [O site gerado: rotas e formulário](#3-o-site-gerado-rotas-e-formulário)
4. [Personalização e extensão](#4-personalização-e-extensão)
5. [Rodando localmente](#5-rodando-localmente)
6. [Publicando no Heroku (passo a passo)](#6-publicando-no-heroku-passo-a-passo)
7. [Alternativas gratuitas ao Heroku](#7-alternativas-gratuitas-ao-heroku)
8. [Solução de problemas](#8-solução-de-problemas)

---

## 1. Arquitetura

O projeto tem duas partes bem separadas:

1. **O gerador** (`create_site.py` + `site_creator/generator.py`) — um programa Python que **não depende de Flask**. Ele apenas monta strings de código-fonte (HTML, CSS, JS, Python) e as escreve em disco com `pathlib`. Isso é o que atende ao requisito de "criar sites com Python do zero": nenhum arquivo é copiado de um template estático — cada arquivo do site final é escrito por uma função Python.

2. **O site gerado** (ex.: `exemplo-site/`) — uma aplicação Flask real e independente, que só depende de `Flask` (e `gunicorn` em produção). É esse site que roda, responde HTTP e processa o formulário.

```
create_site.py  ──usa──▶  site_creator.SiteConfig / SiteGenerator ──escreve──▶  meu-site/app.py (Flask)
```

### `SiteConfig`

Dataclass em `site_creator/generator.py` que guarda os parâmetros do site: nome/slug, título, descrição, autor, e-mail de contato, cor primária, lista de serviços e lista de projetos.

### `SiteGenerator`

Recebe um `SiteConfig` e um diretório de saída. O método `gerar()`:

1. Cria a árvore de pastas (`templates/`, `static/css`, `static/js`, `data/`).
2. Monta o conteúdo de cada arquivo (métodos privados `_app_py`, `_base_html`, `_style_css` etc., cada um retornando uma string).
3. Grava tudo em disco com `Path.write_text`.

Não há Jinja2 nem outro motor de templates envolvido na **geração** — apenas f-strings e strings triple-quoted do Python padrão. O Jinja2 só entra em cena depois, dentro do site gerado, porque é a engine de templates que o próprio Flask já usa internamente.

## 2. Uso do CLI

```bash
python create_site.py <nome> [opções]
```

| Opção          | Descrição                                             | Padrão                              |
|----------------|--------------------------------------------------------|--------------------------------------|
| `nome`         | Nome do projeto/pasta (posicional). Se omitido, ativa o modo interativo. | —          |
| `--titulo`     | Título exibido no site                                  | `Meu Site`                          |
| `--descricao`  | Descrição/slogan                                        | `Um site criado com o Site Creator` |
| `--autor`      | Nome do autor/responsável                               | `Seu Nome`                          |
| `--email`      | E-mail de contato                                       | `contato@exemplo.com`               |
| `--cor`        | Cor primária em hex (ex: `#16a34a`)                     | `#2563eb`                           |
| `--saida`      | Diretório onde o projeto será criado                    | diretório atual (`.`)               |
| `--forcar`     | Sobrescreve a pasta de destino se ela já existir e não estiver vazia | desativado      |

O nome do projeto é normalizado para um slug (`minúsculas`, espaços viram `-`, caracteres inválidos são removidos), garantindo que a pasta e o nome do app no Heroku sejam sempre válidos.

**Modo interativo:** rode `python create_site.py` sem argumentos e responda às perguntas no terminal.

## 3. O site gerado: rotas e formulário

| Rota         | Método(s)   | Descrição                                             |
|--------------|-------------|--------------------------------------------------------|
| `/`          | GET         | Página inicial (hero + destaques)                       |
| `/sobre`     | GET         | Página sobre                                             |
| `/servicos`  | GET         | Lista de serviços (vem de uma lista Python em `app.py`)  |
| `/projetos`  | GET         | Portfólio de projetos (idem)                             |
| `/contato`   | GET, POST   | Formulário de contato                                    |
| qualquer 404 | —           | Página de erro customizada (`templates/404.html`)        |

### Validação do formulário de contato

Toda a validação é feita em Python puro, sem bibliotecas de formulários (ex.: sem Flask-WTF, para manter a única dependência como Flask):

- **Nome**: mínimo de 2 caracteres.
- **E-mail**: validado por uma expressão regular simples (`REGEX_EMAIL`).
- **Mensagem**: mínimo de 10 caracteres.

Se houver erro, a rota retorna **HTTP 400** e re-renderiza o formulário com os dados já digitados (via `dados.get(...)` nos templates) e mensagens de erro via `flash()`. Se os dados forem válidos, a mensagem é anexada a `data/mensagens.json` (criado automaticamente) e o usuário é redirecionado (padrão *Post/Redirect/Get*) com uma mensagem de sucesso.

`data/mensagens.json` é um armazenamento simples baseado em arquivo — suficiente para um site institucional de baixo volume, sem exigir configuração de banco de dados. Para volumes maiores, substitua `salvar_mensagem()` em `app.py` por uma integração com banco de dados ou serviço de e-mail.

## 4. Personalização e extensão

- **Adicionar uma nova página:** crie um template em `templates/`, estenda `base.html` e registre uma rota em `app.py` com `@app.route(...)`. Adicione o link correspondente em `templates/base.html` (bloco `<ul class="menu">`).
- **Alterar serviços/projetos:** edite as listas `SERVICOS` e `PROJETOS` no topo de `app.py` do site gerado — são apenas listas de dicionários.
- **Trocar a cor do site:** re-gere o site com `--cor "#hex"`, ou edite diretamente as variáveis CSS em `static/css/style.css` (`:root { --cor-primaria: ... }`).
- **Alterar o layout do gerador em si:** todo o conteúdo gerado vive em `site_creator/generator.py`, em métodos como `_index_html`, `_style_css` etc. — edite essas strings para mudar o que é gerado para *todos* os novos sites.

## 5. Rodando localmente

```bash
cd meu-site
python -m venv venv
venv\Scripts\activate        # Windows (PowerShell/cmd)
source venv/bin/activate     # Linux/Mac

pip install -r requirements.txt
python app.py
```

Por padrão, `app.py` sobe em modo debug na porta 5000 (respeitando as variáveis de ambiente `PORT` e `FLASK_DEBUG`, usadas em produção pelo Heroku).

## 6. Publicando no Heroku (passo a passo)

> **Nota importante:** o Heroku descontinuou seu plano gratuito em novembro de 2022. Hoje, o plano mais barato é o **Eco Dyno** (cerca de US$ 5/mês, compartilhado entre todos os seus apps eco) — ele fica dormente após 30 min de inatividade, como o antigo free tier. Alunos podem obter créditos gratuitos via o [GitHub Student Developer Pack](https://education.github.com/pack). Os passos abaixo continuam válidos independentemente do plano escolhido. Se você precisa de hospedagem **permanentemente gratuita**, veja a seção 7.

### 6.1. Pré-requisitos

1. Conta no [Heroku](https://signup.heroku.com/).
2. [Heroku CLI](https://devcenter.heroku.com/articles/heroku-cli) instalado.
3. Git instalado e o site gerado inicializado como repositório Git.

### 6.2. Passos

```bash
cd meu-site

# 1. Login no Heroku (abre o navegador)
heroku login

# 2. Cria o app no Heroku (o nome deve ser único globalmente)
heroku create meu-site

# 3. Garante que o projeto é um repositório git
git init
git add .
git commit -m "Primeiro deploy"

# 4. Envia o código para o Heroku — isso dispara o build automático
git push heroku main
# (se seu branch local for "master": git push heroku master)

# 5. Garante que ao menos 1 dyno web esteja rodando
heroku ps:scale web=1

# 6. Abre o site publicado no navegador
heroku open
```

O Heroku detecta automaticamente que é uma aplicação Python (por causa do `requirements.txt`) e usa o comando definido em `Procfile` (`web: gunicorn app:app`) para iniciar o servidor de produção.

### 6.3. Variáveis de ambiente

Defina uma chave secreta própria em produção (usada pelo Flask para assinar as flash messages):

```bash
heroku config:set SECRET_KEY="uma-chave-longa-e-aleatoria"
```

### 6.4. Ver logs em produção

```bash
heroku logs --tail
```

## 7. Alternativas gratuitas ao Heroku

Como o Heroku não oferece mais um plano 100% gratuito, considere estas opções — todas compatíveis com o mesmo `app.py`/`requirements.txt` gerado (podendo exigir pequenos ajustes de configuração):

| Serviço            | Plano gratuito                              |
|---------------------|----------------------------------------------|
| [Render](https://render.com)         | Web Service free (dorme após inatividade) |
| [Railway](https://railway.app)       | Créditos gratuitos mensais limitados       |
| [PythonAnywhere](https://www.pythonanywhere.com) | Plano "Beginner" gratuito, sempre ativo |
| [Fly.io](https://fly.io)             | Camada gratuita limitada por uso           |

## 8. Solução de problemas

- **`ModuleNotFoundError: No module named 'flask'`** — ative o ambiente virtual e rode `pip install -r requirements.txt`.
- **`heroku: command not found`** — instale o Heroku CLI e reabra o terminal.
- **App abre mas mostra erro 500 no Heroku** — rode `heroku logs --tail` para ver o traceback; verifique se `SECRET_KEY` foi definida e se o `Procfile` está na raiz do projeto enviado.
- **Formulário sempre retorna erro de e-mail inválido** — confirme que o campo `email` do formulário contém um endereço no formato `usuario@dominio.com`; a validação usa uma regex simples, não faz verificação de DNS/MX.
- **Mensagens de contato não aparecem em produção** — o Heroku usa um sistema de arquivos efêmero: qualquer arquivo escrito em runtime (como `data/mensagens.json`) é perdido a cada novo deploy ou reinício do dyno. Para persistência real em produção, troque `salvar_mensagem()` por um banco de dados externo (ex.: Heroku Postgres) ou um serviço de e-mail transacional.
