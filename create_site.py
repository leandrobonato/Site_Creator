#!/usr/bin/env python3
"""
Site Creator — CLI para gerar sites Flask completos a partir do zero.

Uso:
    python create_site.py meu-site
    python create_site.py meu-site --titulo "Minha Empresa" --autor "Fulano" \\
        --descricao "Sites e sistemas sob medida" --cor "#16a34a"

    Sem argumentos, o script entra em modo interativo e pergunta os dados.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from site_creator import SiteConfig, SiteGenerator

SLUG_INVALIDO = re.compile(r"[^a-z0-9\-]")


def normalizar_slug(nome: str) -> str:
    slug = nome.strip().lower().replace(" ", "-")
    slug = SLUG_INVALIDO.sub("", slug)
    return slug or "meu-site"


def modo_interativo() -> SiteConfig:
    print("=== Site Creator — criação interativa ===\n")
    nome = input("Nome do projeto (pasta, ex: meu-site): ").strip() or "meu-site"
    titulo = input("Título do site [Meu Site]: ").strip() or "Meu Site"
    descricao = input("Descrição/slogan do site: ").strip() or "Um site criado com o Site Creator"
    autor = input("Seu nome (autor) [Seu Nome]: ").strip() or "Seu Nome"
    email_contato = input("E-mail de contato [contato@exemplo.com]: ").strip() or "contato@exemplo.com"
    cor = input("Cor primária em hex [#2563eb]: ").strip() or "#2563eb"

    return SiteConfig(
        nome=normalizar_slug(nome),
        titulo=titulo,
        descricao=descricao,
        autor=autor,
        email_contato=email_contato,
        cor_primaria=cor,
    )


def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Gera um site Flask funcional (rotas, páginas e formulário de contato), "
                    "pronto para publicar de graça no Heroku."
    )
    parser.add_argument("nome", nargs="?", help="Nome do projeto / pasta a ser criada (ex: meu-site)")
    parser.add_argument("--titulo", default=None, help="Título exibido no site")
    parser.add_argument("--descricao", default=None, help="Descrição/slogan do site")
    parser.add_argument("--autor", default=None, help="Nome do autor/responsável pelo site")
    parser.add_argument("--email", dest="email_contato", default=None, help="E-mail de contato exibido/usado no site")
    parser.add_argument("--cor", dest="cor_primaria", default=None, help="Cor primária do site, em hex (ex: #2563eb)")
    parser.add_argument("--saida", default=".", help="Diretório onde o projeto será criado (padrão: diretório atual)")
    parser.add_argument("--forcar", action="store_true", help="Sobrescreve a pasta de destino se ela já existir")
    return parser


def main() -> int:
    parser = construir_parser()
    args = parser.parse_args()

    if args.nome is None:
        config = modo_interativo()
    else:
        config = SiteConfig(nome=normalizar_slug(args.nome))
        if args.titulo:
            config.titulo = args.titulo
        if args.descricao:
            config.descricao = args.descricao
        if args.autor:
            config.autor = args.autor
        if args.email_contato:
            config.email_contato = args.email_contato
        if args.cor_primaria:
            config.cor_primaria = args.cor_primaria

    gerador = SiteGenerator(config, saida=Path(args.saida))

    try:
        caminho = gerador.gerar(forcar=args.forcar)
    except FileExistsError as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 1

    print(f"\nSite '{config.titulo}' criado em: {caminho}\n")
    print("Próximos passos:")
    print(f"  cd {caminho}")
    print("  python -m venv venv")
    print("  venv\\Scripts\\activate      (Windows)  ou  source venv/bin/activate  (Linux/Mac)")
    print("  pip install -r requirements.txt")
    print("  python app.py")
    print("\nDepois, veja DOCUMENTATION.md para publicar de graça no Heroku.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
