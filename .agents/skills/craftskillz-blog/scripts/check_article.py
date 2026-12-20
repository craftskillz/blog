#!/usr/bin/env python3
"""Vérifie qu'un article du blog Craftskillz sera correctement rendu et respecte ses conventions.

- Frontmatter : champs obligatoires, date ISO 8601, excerpt (longueur, une ligne,
  sans Markdown), couverture et avatar présents dans public/, couverture en
  paysage proche de 2:1.
- Fichier : slug en kebab-case, article dans _drafts/ ou _posts/.
- Corps : pas de titre de niveau 1, titres au-delà de ### signalés ; notes
  (appels, définitions, numérotation, préfixe « (n) », format des sources) ;
  images et liens locaux en chemins absolus existants ; encadrés de type connu ;
  aucun bloc Mermaid (non rendu) ni bloc de code jamais fermé.
- Ligne éditoriale : gras abondant, `<br/>`, lien externe qui ne s'ouvre pas
  dans un nouvel onglet.
- Avec --publication : aucune directive active ni repère en attente.

Sortie : `fichier:ligne: niveau: message`. Code de retour 1 si une erreur est
trouvée ; les avertissements n'échouent pas, mais chacun est corrigé ou voulu.
"""
import argparse
import re
import struct
import sys
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tags import FENCE, inventory, masked_lines  # noqa: E402

REQUIRED = ('title', 'excerpt', 'coverImage', 'date', 'author.picture', 'ogImage.url')
SLUG = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
ISO_DATE = re.compile(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:\d{2})$')
EXCERPT_MAX = 350
BOLD_MAX = 3
COVER_RATIO = (1.7, 2.2)
COVER_WEIGHT_MAX = 1024 * 1024
CALLOUTS = {'TIP', 'INFO', 'NOTE', 'IMPORTANT', 'WARNING', 'CAUTION'}
# Directives qui restent légitimement dans le fichier pendant la vérification de publication.
PUBLICATION_TAGS = {'check-publication', 'publish'}

DEFINITION = re.compile(r'^ {0,3}\[\^([^\]\s]+)\]:\s*(.*)$')
CALL = re.compile(r'\[\^([^\]\s]+)\](?!:)')
NUMBER_PREFIX = re.compile(r'^\(\d+\)\s*')
IMAGE = re.compile(r'!\[([^\]]*)\]\(\s*<?([^)\s>]+)>?(?:\s+"[^"]*")?\s*\)')
LINK = re.compile(r'(?<!!)\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+"[^"]*")?\s*\)')
HTML_SRC = re.compile(r'<(img|a|source|video|iframe)\b([^>]*)>', re.I)
ATTRIBUTE = re.compile(r'\b(src|href)\s*=\s*["\']([^"\']+)["\']', re.I)
SOURCED = re.compile(r'^\[[^\]]+\]\([^)\s]+\)\s*:\s*\S')
BARE_URL = re.compile(r'(?<![(<])https?://\S+')
HEADING = re.compile(r'^ {0,3}(#{1,6})\s')
CALLOUT = re.compile(r'^ {0,3}>\s*\[!(\w+)(\s+inline)?\]', re.I)
BOLD = re.compile(r'\*\*(?=\S)(.+?)(?<=\S)\*\*|__(?=\S)(.+?)(?<=\S)__')
BREAK = re.compile(r'<br\s*/?>', re.I)


class Report:
    def __init__(self, path):
        self.path = path
        self.items = []

    def add(self, line, level, message):
        self.items.append((line, level, message))

    @property
    def errors(self):
        return sum(1 for _, level, _ in self.items if level == 'erreur')

    def lines(self):
        return [f'{self.path}:{line}: {level}: {message}' for line, level, message in sorted(self.items)]


def remote(target):
    return re.match(r'^[a-z][a-z0-9+.-]*:', target, re.I) or target.startswith(('#', '//'))


# --- Frontmatter -----------------------------------------------------------------------------------

def split_frontmatter(raw):
    """Nombre de lignes du frontmatter (délimiteurs compris), 0 s'il n'y en a pas, -1 s'il n'est pas fermé."""
    if not raw or raw[0].strip() != '---':
        return 0
    for index, line in enumerate(raw[1:], start=1):
        if line.strip() == '---':
            return index + 1
    return -1


def scalar(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in '"\'':
        inner = value[1:-1]
        return inner.replace('\\"', '"') if value[0] == '"' else inner.replace("''", "'")
    return value


def parse_frontmatter(lines):
    """{clé: (valeur, ligne)} des champs simples et imbriqués d'un niveau (`author.picture`).

    Gère les chaînes entre guillemets sur plusieurs lignes, comme dans les articles existants.
    """
    fields, parent, index = {}, None, 0
    while index < len(lines):
        line = lines[index]
        number = index + 2
        index += 1
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        match = re.match(r'^(\s*)([A-Za-z_][\w-]*)\s*:\s?(.*)$', line)
        if not match:
            raise ValueError(f'ligne {number} illisible : {line.strip()}')
        indent, key, value = match[1], match[2], match[3]
        if indent and parent is None:
            raise ValueError(f'ligne {number} indentée sans clé parente : {line.strip()}')
        name = f'{parent}.{key}' if indent else key
        if not indent:
            parent = key if not value.strip() else None
        quote = value.strip()[:1]
        if quote in ('"', "'"):
            while not (len(value.strip()) >= 2 and value.rstrip().endswith(quote)
                       and not value.rstrip().endswith('\\' + quote)) and index < len(lines):
                value += '\n' + lines[index].strip()
                index += 1
        if value.strip() or indent:
            fields[name] = (scalar(value), number)
    return fields


def image_size(path):
    """(largeur, hauteur) d'un PNG ou d'un JPEG, None pour un autre format."""
    data = path.read_bytes()
    if data[:8] == b'\x89PNG\r\n\x1a\n' and len(data) >= 24:
        return struct.unpack('>II', data[16:24])
    if data[:2] == b'\xff\xd8':
        index = 2
        while index + 9 < len(data):
            if data[index] != 0xFF:
                index += 1
                continue
            marker = data[index + 1]
            if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                index += 2
                continue
            length = struct.unpack('>H', data[index + 2:index + 4])[0]
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                height, width = struct.unpack('>HH', data[index + 5:index + 9])
                return width, height
            index += 2 + length
    return None


def public_file(root, target):
    return root / 'public' / unquote(target.split('#')[0].split('?')[0]).lstrip('/')


def check_frontmatter(report, raw, root, slug):
    size = split_frontmatter(raw)
    if size == 0:
        report.add(1, 'erreur', 'frontmatter absent : l\'article ne serait pas lisible par le site')
        return 0
    if size == -1:
        report.add(1, 'erreur', 'frontmatter jamais fermé par ---')
        return len(raw)
    try:
        fields = parse_frontmatter(raw[1:size - 1])
    except ValueError as exc:
        report.add(1, 'erreur', f'frontmatter : {exc}')
        return size
    for name in REQUIRED:
        if not fields.get(name, ('', 0))[0].strip():
            report.add(fields.get(name, ('', 1))[1], 'erreur', f'champ « {name} » absent ou vide')

    if 'date' in fields and fields['date'][0] and not ISO_DATE.match(fields['date'][0]):
        report.add(fields['date'][1], 'erreur', f'date « {fields["date"][0]} » : format ISO 8601 attendu, '
                                                'par exemple 2026-03-22T10:00:00.000Z')
    if fields.get('excerpt', ('',))[0]:
        excerpt, number = fields['excerpt']
        if len(excerpt) > EXCERPT_MAX:
            report.add(number, 'avertissement', f'excerpt de {len(excerpt)} caractères : {EXCERPT_MAX} au plus')
        if '\n' in excerpt:
            report.add(number, 'avertissement', 'excerpt sur plusieurs lignes : l\'écrire sur une seule')
        if re.search(r'\*\*|__|\]\(|`', excerpt):
            report.add(number, 'avertissement', 'excerpt avec du Markdown : il est affiché en texte brut')

    for name in ('coverImage', 'ogImage.url', 'author.picture'):
        value, number = fields.get(name, ('', 0))
        if not value or remote(value):
            continue
        if not value.startswith('/'):
            report.add(number, 'erreur', f'{name} « {value} » : chemin absolu depuis public/ attendu (/assets/…)')
            continue
        if name != 'author.picture' and slug and not value.startswith(f'/assets/blog/{slug}/'):
            report.add(number, 'avertissement', f'{name} hors du dossier de l\'article (/assets/blog/{slug}/)')
        if root is None:
            continue
        path = public_file(root, value)
        if not path.is_file():
            report.add(number, 'erreur', f'{name} introuvable : public{value}')
        elif name == 'coverImage':
            dimensions = image_size(path)
            if dimensions and dimensions[1]:
                ratio = dimensions[0] / dimensions[1]
                if not COVER_RATIO[0] <= ratio <= COVER_RATIO[1]:
                    report.add(number, 'avertissement', f'couverture en {dimensions[0]}×{dimensions[1]} : '
                                                        'format paysage proche de 2:1 attendu')
            if path.stat().st_size > COVER_WEIGHT_MAX:
                report.add(number, 'avertissement', f'couverture de {path.stat().st_size // 1024} Ko : l\'alléger')
    return size


# --- Corps -----------------------------------------------------------------------------------------

def check_footnotes(report, raw, masked):
    definitions, calls = {}, []
    for number, (line, visible) in enumerate(zip(raw, masked), start=1):
        definition = DEFINITION.match(visible)
        if definition:
            name = definition[1]
            if name in definitions:
                report.add(number, 'erreur', f'note [^{name}] définie deux fois (première définition ligne {definitions[name]})')
            else:
                definitions[name] = number
            body = line[definition.start(2):].strip() if definition[2] else ''
            if NUMBER_PREFIX.match(body):
                report.add(number, 'avertissement', f'note [^{name}] : retirer le préfixe « {NUMBER_PREFIX.match(body)[0].strip()} », '
                                                    'le site numérote déjà les notes')
                body = NUMBER_PREFIX.sub('', body)
            if BARE_URL.search(body) and not SOURCED.match(body):
                report.add(number, 'avertissement', f'note [^{name}] : citer la source sous la forme '
                                                    '« [Titre](URL) : ce qu\'elle établit. »')
            visible = visible[definition.end(1) + 2:]
        calls.extend((number, m[1]) for m in CALL.finditer(visible))

    order = []
    for number, name in calls:
        if name not in definitions:
            report.add(number, 'erreur', f'appel [^{name}] sans définition')
        if name not in order:
            order.append(name)
    for name, number in definitions.items():
        if name not in order:
            report.add(number, 'avertissement', f'note [^{name}] définie mais jamais appelée')

    numeric = [name for name in order if name.isdigit()]
    expected = [str(i) for i in range(1, len(numeric) + 1)]
    if numeric and numeric != expected:
        name = next(a for a, b in zip(numeric, expected) if a != b)
        where = next(n for n, called in calls if called == name)
        report.add(where, 'avertissement', f'numérotation des notes dans l\'ordre des appels : {", ".join(numeric)} '
                                           f'au lieu de {", ".join(expected)}')

    if definitions:
        first = min(definitions.values())
        content_after = [n for n, line in enumerate(masked[first - 1:], start=first)
                         if line.strip() and not DEFINITION.match(line) and not line.startswith(('    ', '\t'))
                         and n not in definitions.values()]
        if content_after:
            report.add(first, 'avertissement', f'définitions de notes avant du contenu (ligne {content_after[0]}) : '
                                               'les regrouper en fin de fichier')


def check_local_target(report, number, target, root, kind):
    if remote(target) or target.startswith('^'):
        return
    if not target.startswith('/'):
        report.add(number, 'erreur', f'{kind} « {target} » en chemin relatif : il ne fonctionne pas sous /posts/<slug>, '
                                     'écrire /assets/blog/<slug>/…')
        return
    if root is None:
        return
    clean = unquote(target.split('#')[0].split('?')[0])
    if clean.startswith('/posts/'):
        slug = clean[len('/posts/'):].strip('/')
        if not (root / '_posts' / f'{slug}.md').is_file():
            report.add(number, 'avertissement', f'lien vers un article non publié : {target}')
    elif clean != '/' and not public_file(root, clean).exists():
        level = 'erreur' if kind == 'image' else 'avertissement'
        report.add(number, level, f'{kind} introuvable : public{clean}')


def check_links_and_images(report, masked, root, definition_lines):
    same_tab = []
    for number, visible in enumerate(masked, start=1):
        for alt, target in IMAGE.findall(visible):
            if not alt.strip():
                report.add(number, 'avertissement', f'image « {target} » sans texte alternatif')
            check_local_target(report, number, target, root, 'image')
        for target in LINK.findall(visible):
            if target.startswith(('http://', 'https://')):
                if number not in definition_lines:
                    same_tab.append(number)
                continue
            check_local_target(report, number, target, root, 'lien')
        for tag, attributes in HTML_SRC.findall(visible):
            for attribute, target in ATTRIBUTE.findall(attributes):
                kind = 'image' if tag.lower() == 'img' else 'lien'
                if tag.lower() == 'a' and target.startswith(('http://', 'https://')) and '_blank' not in attributes:
                    report.add(number, 'avertissement', f'lien externe « {target} » sans target="_blank"')
                check_local_target(report, number, target, root, kind)
            if tag.lower() == 'img' and not re.search(r'\balt\s*=\s*["\'][^"\']+', attributes):
                report.add(number, 'avertissement', 'balise <img> sans texte alternatif')
    if same_tab:
        report.add(same_tab[0], 'avertissement', f'{len(same_tab)} lien(s) externe(s) en Markdown dans le corps : '
                                                 'ils s\'ouvrent dans le même onglet, écrire <a href="…" target="_blank">')


def code_blocks(raw, start=0):
    """(ligne, langage) de chaque bloc de code fermé, et la ligne d'un bloc jamais fermé."""
    blocks, fence, opened, language = [], None, 0, ''
    for number, line in enumerate(raw, start=1):
        if number <= start:
            continue
        if fence:
            closing = line.strip()
            if len(closing) >= len(fence) and closing == fence[0] * len(closing):
                blocks.append((opened, language))
                fence = None
            continue
        opening = FENCE.match(line)
        if opening:
            fence, opened = opening[1], number
            language = line.strip()[len(fence):].strip().split(' ')[0].lower()
    return blocks, (opened if fence else None)


def check_structure(report, raw, masked, start):
    blocks, unclosed = code_blocks(raw, start)
    if unclosed:
        report.add(unclosed, 'erreur', 'bloc de code jamais fermé : la suite de l\'article serait affichée comme du code')
    for number, language in blocks:
        if language == 'mermaid':
            report.add(number, 'erreur', 'bloc Mermaid : le blog ne le rend pas, le convertir en SVG dans les assets')

    for number, visible in enumerate(masked, start=1):
        heading = HEADING.match(visible)
        if heading and len(heading[1]) == 1:
            report.add(number, 'erreur', 'titre de niveau 1 dans le corps : le titre vient du frontmatter, commencer à ##')
        elif heading and len(heading[1]) >= 4:
            report.add(number, 'avertissement', f'titre de niveau {len(heading[1])} : seuls ## et ### ont un style')

        callout = CALLOUT.match(visible)
        if callout:
            if callout[1].upper() not in CALLOUTS:
                report.add(number, 'erreur', f'encadré [!{callout[1]}] inconnu : il resterait une citation ordinaire '
                                             f'({", ".join(sorted(CALLOUTS))})')
            elif callout[2]:
                following = []
                for line in masked[number:]:
                    if not line.lstrip().startswith('>'):
                        break
                    following.append(line.lstrip()[1:].strip())
                if '' in following and any(following[following.index(''):]):
                    report.add(number, 'avertissement', 'encadré inline : seul son premier paragraphe est affiché')

    breaks = [number for number, visible in enumerate(masked, start=1) if BREAK.search(visible)]
    if breaks:
        report.add(breaks[0], 'avertissement', f'{len(breaks)} ligne(s) avec <br/> : préférer un paragraphe par idée, '
                                               'sauf effet voulu')

    paragraph, first = [], None
    for number, visible in enumerate(masked + [''], start=1):
        if visible.strip():
            first = first or number
            paragraph.append(visible)
            continue
        if paragraph:
            count = len(BOLD.findall(' '.join(paragraph)))
            if count > BOLD_MAX:
                report.add(first, 'avertissement', f'{count} passages en gras dans ce paragraphe : '
                                                   f'{BOLD_MAX} notions clés au plus')
        paragraph, first = [], None


def check_directives(report, text):
    for tag in inventory(text):
        if tag['nom'] in PUBLICATION_TAGS:
            continue
        what = 'repère en attente' if tag['type'] == 'en attente' else 'directive active'
        report.add(tag['ligne'], 'erreur', f'{what} : {tag["directive"]}')


# --- Entrée ----------------------------------------------------------------------------------------

def find_root(path):
    for folder in path.resolve().parents:
        if (folder / 'public').is_dir() and ((folder / '_posts').is_dir() or (folder / '_drafts').is_dir()):
            return folder
    return None


def check_text(text, path='article.md', root=None, slug=None, publication=False):
    report = Report(path)
    raw = text.split('\n')
    size = check_frontmatter(report, raw, root, slug)
    masked = masked_lines(text)
    masked = [' ' * len(line) if number <= size else line for number, line in enumerate(masked, start=1)]
    definition_lines = {number for number, line in enumerate(masked, start=1) if DEFINITION.match(line)}
    check_footnotes(report, raw, masked)
    check_links_and_images(report, masked, root, definition_lines)
    check_structure(report, raw, masked, size)
    if publication:
        check_directives(report, text)
    return report


def check_file(path, root=None, publication=False):
    root = root or find_root(path)
    report = check_text(path.read_text(encoding='utf-8'), str(path), root, path.stem, publication)
    if not SLUG.match(path.stem):
        report.add(1, 'erreur', f'slug « {path.stem} » : minuscules, chiffres et tirets uniquement (il forme l\'URL)')
    if path.resolve().parent.name not in ('_drafts', '_posts'):
        report.add(1, 'info', 'article hors de _drafts/ et _posts/ : le site ne le verra pas')
    if root is None:
        report.add(1, 'info', 'racine du blog introuvable (dossier avec public/ et _posts/) : assets non vérifiés')
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('files', nargs='+', type=Path, help='Articles Markdown à vérifier')
    parser.add_argument('--root', type=Path, help='Racine du blog, si elle ne se déduit pas du chemin')
    parser.add_argument('--publication', action='store_true',
                        help='Refuser toute directive active ou repère en attente')
    args = parser.parse_args(argv)
    errors = 0
    for path in args.files:
        report = check_file(path, args.root, args.publication)
        for line in report.lines():
            print(line)
        errors += report.errors
    if errors == 0:
        print(f'Aucune erreur dans {len(args.files)} article(s), hors avertissements ci-dessus.')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
