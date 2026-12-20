#!/usr/bin/env python3
"""Inventorie les directives actives d'articles Markdown.

Une directive est un `<# … #>` du texte source, sur une ligne, adressé à
l'agent : un nom du catalogue (`<# complete #>`, `<# rewrite-section: Titre #>`…)
ou une consigne en français (`<# complète avec un exemple concret #>`). Ne sont
pas des tâches : le code (blocs et inline), les commentaires HTML et un `<#`
échappé (`\<#`). Les repères `<# en-attente: … #>` sont listés à part : ils
attendent l'auteur.

Pour chaque directive : ligne, mode, périmètre (lignes couvertes) et précision.
Un dossier est parcouru sans les fichiers d'instructions, les skills ni le code
et la documentation du site.
Sortie texte, ou JSON avec --json. Code de retour 0.
"""
import argparse
import json
import re
import sys
from pathlib import Path

# Catalogue de SKILL.md : nom -> (mode, périmètre)
CATALOGUE = {
    'complete': ('rédaction', 'insertion'),
    'rewrite-section': ('rédaction', 'section'),
    'simplify-section': ('rédaction', 'section'),
    'add-example': ('rédaction', 'insertion'),
    'add footnote': ('rédaction', 'insertion'),
    'add-footnote': ('rédaction', 'insertion'),
    'add-callout': ('rédaction', 'insertion'),
    'generate-diagram': ('rédaction', 'insertion'),
    'generate-image': ('rédaction', 'insertion'),
    'generate-cover': ('rédaction', 'article'),
    'write-excerpt': ('rédaction', 'article'),
    'link-series': ('rédaction', 'article'),
    'verify-article-coherence': ('revue', 'article'),
    'verify-facts': ('revue', 'article'),
    'check-publication': ('revue', 'article'),
    'publish': ('rédaction', 'article'),
    'suggest-next-steps': ('conseil', 'article'),
    'craftskillz-help': ('conseil', 'aide'),
}
PENDING = 'en-attente'

IGNORED_FILES = {'AGENTS.md', 'CLAUDE.md', 'SKILL.md', 'entrypoint.md', 'CHANGELOG.md', 'CONTRIBUTING.md',
                 'README.md', 'README.fr.md'}
IGNORED_DIRS = {'.git', 'node_modules', '.next', '.claude', '.agents', '.codex', 'skills', '.venv', '__pycache__',
                'public', 'livingdoc', 'memory', 'src'}

FENCE = re.compile(r'^ {0,3}(`{3,}|~{3,})')
HEADING = re.compile(r'^ {0,3}(#{1,6})\s+(.*?)\s*#*\s*$')
TAG = re.compile(r'(?<!\\)<#([^\n]*?)#>')
INLINE_CODE = re.compile(r'(`+)(?:(?!\1).)+?\1')


def masked_lines(text):
    """Les lignes du texte, avec le code et les commentaires remplacés par des espaces.

    Chaque ligne garde sa longueur : une position reste une position du fichier.
    """
    lines = text.split('\n')
    result, fence, comment = [], None, False
    for line in lines:
        if fence:
            closing = line.strip()
            if len(closing) >= len(fence) and closing == fence[0] * len(closing):
                fence = None
            result.append(' ' * len(line))
            continue
        opening = FENCE.match(line)
        if opening and not comment:
            fence = opening[1]
            result.append(' ' * len(line))
            continue
        masked = line
        if comment:
            end = masked.find('-->')
            if end == -1:
                result.append(' ' * len(line))
                continue
            masked = ' ' * (end + 3) + masked[end + 3:]
            comment = False
        masked = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m[0]), masked)
        start = masked.find('<!--')
        if start != -1:
            masked = masked[:start] + ' ' * (len(masked) - start)
            comment = True
        masked = INLINE_CODE.sub(lambda m: ' ' * len(m[0]), masked)
        result.append(masked)
    return result


def headings(text):
    """(ligne, niveau, titre) des titres hors code."""
    found = []
    for number, line in enumerate(masked_lines(text), start=1):
        match = HEADING.match(line)
        if match and match[2]:
            title = TAG.sub(lambda m: '' if classify(m[1]) else m[0], match[2]).strip()
            found.append((number, len(match[1]), title))
    return found


def classify(content):
    """(type, nom, précision) du texte d'une directive `<# … #>`, ou None s'il est vide."""
    inner = re.sub(r'[ \t]+', ' ', content.strip())
    if not inner:
        return None
    name, _, precision = inner.partition(':')
    key = re.sub(r'\s+', ' ', name.strip().lower())
    if key in CATALOGUE:
        return 'catalogue', key, precision.strip()
    if key == PENDING:
        return 'en attente', key, precision.strip()
    return 'langue naturelle', inner, ''


def section_of(heads, line, total, title=None, before_heading=False):
    """(titre, début, fin) de la section visée par une directive de section placée à `line`, ou None.

    Un titre explicite prime ; sinon une directive seule juste avant un titre vise cette section,
    et une directive dans un titre ou dans une section vise celle-ci.
    """
    if title:
        wanted = title.strip().lower()
        target = next((h for h in heads if h[2].strip().lower() == wanted), None)
        if target is None:
            return None
    elif before_heading:
        target = next(h for h in heads if h[0] > line)
    else:
        target = next((h for h in reversed(heads) if h[0] <= line), None)
    if target is None:
        return ('(avant le premier titre)', 1, (heads[0][0] - 1) if heads else total)
    end = next((h[0] - 1 for h in heads if h[0] > target[0] and h[1] <= target[1]), total)
    return target[2], target[0], end


def inventory(text):
    """Les directives actives et repères d'un texte : liste de dict."""
    raw_lines = text.split('\n')
    lines = masked_lines(text)
    heads = headings(text)
    total = len(raw_lines)
    tags = []
    for number, line in enumerate(lines, start=1):
        for match in TAG.finditer(line):
            kind = classify(match[1])
            if not kind:
                continue
            category, name, precision = kind
            mode, scope = CATALOGUE.get(name, ('à déterminer', 'à déterminer'))
            if category == 'en attente':
                mode, scope = 'attente', 'repère'
            tag = {'ligne': number, 'directive': text_of(raw_lines[number - 1], match), 'type': category, 'nom': name,
                   'mode': mode, 'périmètre': scope, 'précision': precision}
            alone = not line[:match.start()].strip() and not line[match.end():].strip()
            if scope == 'section':
                following = next((h for h in heads if h[0] > number), None)
                before = bool(following) and alone and all(not raw_lines[i].strip()
                                                            for i in range(number, following[0] - 1))
                found = section_of(heads, number, total, precision or None, before)
                if found is None:
                    tag['problème'] = f'aucun titre « {precision} » dans l\'article'
                else:
                    tag['section'], tag['début'], tag['fin'] = found
            elif scope == 'article':
                tag['début'], tag['fin'] = 1, total
            tags.append(tag)
    return tags


def text_of(raw, match):
    """La directive telle qu'écrite dans le fichier (la ligne masquée garde les positions)."""
    return raw[match.start():match.end()]


def describe(tag):
    text = f"ligne {tag['ligne']} : {tag['directive']} — "
    if tag['type'] == 'en attente':
        return text + 'repère en attente de l\'auteur'
    if tag['type'] != 'catalogue':
        return text + "consigne en langue naturelle, mode et périmètre à en déduire"
    text += f"{tag['mode']}, {tag['périmètre']}"
    if 'problème' in tag:
        text += f" ; {tag['problème']}"
    elif 'section' in tag:
        text += f" « {tag['section']} » (lignes {tag['début']}–{tag['fin']})"
    elif tag['précision']:
        text += f" ; précision : {tag['précision']}"
    return text


def articles(paths):
    for path in paths:
        if path.is_dir():
            for found in sorted(path.rglob('*.md')):
                parts = set(found.relative_to(path).parts[:-1])
                if found.name not in IGNORED_FILES and not parts & IGNORED_DIRS:
                    yield found
        else:
            yield path


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('paths', nargs='+', type=Path, help='Articles Markdown ou dossiers')
    parser.add_argument('--json', action='store_true', help='Sortie JSON')
    args = parser.parse_args(argv)
    report = {}
    for path in articles(args.paths):
        tags = inventory(path.read_text(encoding='utf-8'))
        if tags or not any(p.is_dir() for p in args.paths):
            report[str(path)] = tags
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0
    for path, tags in report.items():
        active = [t for t in tags if t['type'] != 'en attente']
        pending = len(tags) - len(active)
        print(f'{path} : {len(active)} directive(s) active(s)' + (f', {pending} repère(s) en attente' if pending else ''))
        for tag in tags:
            print('  ' + describe(tag))
    if not report:
        print('Aucune directive active : passer en mode conseil.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
