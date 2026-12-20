# Le blog : ce qu'un article doit respecter

À lire avant toute écriture dans un article. Ce fichier décrit le contrat entre un article et le site : ce qui est rendu, ce qui ne l'est pas, où vont les fichiers. Le fonctionnement interne du site (composants, déploiement) est documenté dans le dépôt du blog lui-même ; en cas de doute sur un rendu, lire `src/lib/markdownToHtml.ts` et `src/app/_components/post-body.tsx` plutôt que supposer.

## Fichiers et dossiers

| Emplacement | Rôle |
| --- | --- |
| `_drafts/<slug>.md` | Brouillon. Le site ne lit jamais ce dossier. |
| `_posts/<slug>.md` | Article publié. **Tout fichier de ce dossier est mis en ligne au prochain push sur `main`**, et ce dossier ne doit contenir que des `.md` : le site les lit tous. |
| `public/assets/blog/<slug>/` | Couverture, schémas, images et démos de l'article, servis sous `/assets/blog/<slug>/…`. |
| `public/assets/blog/authors/yma_logo.png` | Avatar de l'auteur, commun à tous les articles. |

Le nom du fichier est le slug, et le slug forme l'URL `/posts/<slug>` : kebab-case anglais, minuscules, chiffres et tirets. Ne plus le changer une fois l'article publié.

## Frontmatter

```yaml
---
title: "Titre en français"
excerpt: "Deux à trois phrases d'accroche."
coverImage: "/assets/blog/<slug>/cover.jpg"
date: "2026-03-22T10:00:00.000Z"
author:
  picture: "/assets/blog/authors/yma_logo.png"
ogImage:
  url: "/assets/blog/<slug>/cover.jpg"
---
```

- `title` : affiché en tête de l'article (c'est le seul titre de niveau 1) et dans le titre de la page.
- `excerpt` : accroche de la carte sur la page d'accueil, **et** description de la page et des aperçus de partage (Open Graph). Une seule chaîne, sans Markdown : le gras n'y est pas rendu.
- `coverImage` : image affichée en tête de l'article et sur la carte d'accueil, au format paysage d'environ 2:1.
- `ogImage.url` : image des aperçus de partage ; par défaut la même que `coverImage`.
- `date` : ISO 8601 en UTC. Elle détermine l'ordre de la page d'accueil, où l'article le plus récent est mis en avant, et s'affiche en anglais (« March 22, 2026 »). Dans un brouillon elle est provisoire ; `publish` la fixe.
- `author.picture` : toujours l'avatar ci-dessus. Les articles existants n'ont pas de `author.name` ; ne pas en ajouter sans demande.

## Markdown rendu

Le pipeline est `remark` + `remark-gfm` + `remark-html` sans assainissement, puis un post-traitement React. Concrètement :

- **Titres** : le corps commence au niveau `##`. Seuls `##` et `###` ont un style ; un `####` s'affiche comme du texte à peine plus gras. Ne jamais utiliser `#` dans le corps.
- **GFM** : tableaux, texte barré, listes de tâches, liens automatiques sur les URL nues, et notes de bas de page `[^n]`, regroupées en fin d'article sous un filet, en petit.
- **HTML brut** : rendu tel quel (`<a>`, `<img>`, `<br/>`, `<details>`, SVG en ligne). Le Markdown n'est pas interprété à l'intérieur d'un bloc HTML.
- **Liens** : chaque lien textuel devient un lien « arc-en-ciel » animé. Un lien Markdown `[texte](url)` s'ouvre dans le même onglet ; pour un lien externe dans le corps, écrire `<a href="https://…" target="_blank">texte</a>`. Un lien qui contient une image garde son rendu normal.
- **Encadrés** (callouts) : une citation dont la première ligne est `[!TIP]`, `[!INFO]`, `[!NOTE]`, `[!IMPORTANT]`, `[!WARNING]` ou `[!CAUTION]` devient un encadré coloré avec une icône et un libellé en anglais (« Tip », « Info »…). Avec ` inline` (`> [!INFO inline]`), l'encadré tient sur une ligne, sans libellé, et **seul son premier paragraphe est affiché**. Tout autre type reste une citation ordinaire, en italique gris.

  ```md
  > [!NOTE]
  > Ce post parle d'un outil open source que j'ai créé.
  ```

- **Code** : code en ligne sur fond gris ; blocs de code sans coloration syntaxique.
- **Mermaid : non rendu.** Un bloc ```` ```mermaid ```` s'affiche comme du code brut. Tout schéma est un fichier SVG (voir la [référence des visuels](visuels.md)).
- **Images** : chemins absolus depuis `public/`, par exemple `![Texte alternatif](/assets/blog/<slug>/schema.svg)`. Un chemin relatif ne fonctionne pas, la page étant servie sous `/posts/<slug>`.
- **Démos** : un fichier HTML autonome déposé dans les assets peut être lié avec `<a href="/assets/blog/<slug>/demo.html" target="_blank">`, comme dans l'article « Restez productifs et en sécurité ».

## Mode sombre

Le site propose un thème sombre (fond ardoise foncé, texte gris clair). Une image ou un SVG à fond transparent avec du texte sombre y devient illisible : tout visuel a son propre fond clair. Les encadrés gardent leur fond clair dans les deux thèmes.

## Vérifier

`python3 <skill>/scripts/check_article.py <article>` contrôle le frontmatter, le slug, l'existence des images et assets, les notes, les encadrés, l'absence de Mermaid et les conventions éditoriales vérifiables. `npm run build` reste la seule preuve que le site se construit avec l'article.
