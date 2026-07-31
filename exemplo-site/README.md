# Bonato Web Studio

Sites e sistemas web sob medida, feitos com Python e Flask

Site gerado com [Site Creator](https://github.com/) — um gerador de sites Flask em Python.

## Rodar localmente

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate       # Linux/Mac

pip install -r requirements.txt
python app.py
```

Acesse `http://localhost:5000`.

## Publicar no Heroku

```bash
heroku login
heroku create exemplo-site
git init
git add .
git commit -m "Primeiro deploy"
git push heroku main
heroku open
```

Consulte o `DOCUMENTATION.md` do Site Creator para o passo a passo completo.
