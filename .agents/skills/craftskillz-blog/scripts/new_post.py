#!/usr/bin/env python3
"""Crée le brouillon d'un nouvel article du blog Craftskillz.

Crée `_drafts/<slug>.md` avec son frontmatter et le dossier d'assets
`public/assets/blog/<slug>/`. Refuse un slug invalide ou déjà pris dans
`_drafts/` ou `_posts/`. La date est provisoire : `publish` la fixe.
À lancer depuis la racine du blog, ou avec --root.
"""
import argparse
from datetime import datetime, timezone
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_article import SLUG  # noqa: E402

AVATAR = '/assets/blog/authors/yma_logo.png'
TEMPLATE = '''---
title: {title}
excerpt: ""
coverImage: "{cover}"
date: "{date}"
author:
  picture: "{avatar}"
ogImage:
  url: "{cover}"
---
'''


def is_blog(folder):
    return (folder / 'public').is_dir() and ((folder / '_posts').is_dir() or (folder / '_drafts').is_dir())


def create(root, slug, title='', now=None):
    """Chemins du brouillon et du dossier d'assets créés ; ValueError si c'est impossible."""
    if not is_blog(root):
        raise ValueError(f'{root} n\'est pas la racine du blog (public/ et _posts/ attendus)')
    if not SLUG.match(slug):
        raise ValueError(f'slug « {slug} » invalide : kebab-case, minuscules, chiffres et tirets')
    for folder in ('_drafts', '_posts'):
        if (root / folder / f'{slug}.md').exists():
            raise ValueError(f'slug « {slug} » déjà pris : {folder}/{slug}.md existe')
    date = (now or datetime.now(timezone.utc)).strftime('%Y-%m-%dT%H:%M:%S.000Z')
    draft = root / '_drafts' / f'{slug}.md'
    assets = root / 'public' / 'assets' / 'blog' / slug
    draft.parent.mkdir(exist_ok=True)
    assets.mkdir(parents=True, exist_ok=True)
    draft.write_text(TEMPLATE.format(title=json.dumps(title, ensure_ascii=False), date=date, avatar=AVATAR,
                                     cover=f'/assets/blog/{slug}/cover.jpg'), encoding='utf-8')
    return draft, assets


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('slug', help='Identifiant de l\'article en kebab-case anglais : il forme l\'URL')
    parser.add_argument('--title', default='', help='Titre en français')
    parser.add_argument('--root', type=Path, default=Path.cwd(), help='Racine du blog (par défaut : dossier courant)')
    args = parser.parse_args(argv)
    try:
        draft, assets = create(args.root, args.slug, args.title)
    except (ValueError, OSError) as exc:
        print(exc, file=sys.stderr)
        return 1
    root = args.root.resolve()
    print(f'Brouillon créé : {draft.resolve().relative_to(root)}')
    print(f'Dossier d\'assets : {assets.resolve().relative_to(root)}/')
    print('À compléter : titre, excerpt, plan ; couverture attendue en cover.jpg.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
