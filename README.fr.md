# Blog Craftskillz

[Read in English](./README.md)

> Blog personnel de Craftskillz, construit avec Next.js, Markdown, TypeScript et Tailwind CSS.

Le site est publié sur [www.craftskillz.com](https://www.craftskillz.com). Les articles sont stockés sous forme de fichiers Markdown dans le dépôt, rendus par Next.js pendant le build, puis déployés automatiquement par Netlify lorsque des changements sont poussés sur `main`.

## Stack

| Domaine | Outil |
| --- | --- |
| Framework | Next.js |
| UI | React, Tailwind CSS |
| Contenu | Fichiers Markdown avec front matter |
| Pipeline Markdown | `gray-matter`, `remark`, `remark-gfm`, `remark-html` |
| Hébergement et déploiement | Netlify |
| DNS | AWS Route 53 |

## Hébergement et DNS

Ce projet n'est pas déployé via Cloudflare actuellement.

Le flux de production est :

```mermaid
flowchart LR
    dev["Changements locaux"] --> push["git push origin main"]
    push --> github["Dépôt GitHub<br/>craftskillz/blog"]
    github --> netlify["Netlify<br/>build et hébergement"]
    route53["AWS Route 53<br/>enregistrements DNS"] --> domain["www.craftskillz.com"]
    netlify --> domain
    domain --> visitor["Navigateur visiteur"]
```

AWS Route 53 gère les enregistrements DNS du domaine. Netlify construit, héberge et sert le site Next.js. L'enregistrement `www.craftskillz.com` pointe vers Netlify, tandis que le domaine racine redirige vers `https://www.craftskillz.com/`.

Il n'y a pas de `netlify.toml` dans ce dépôt, donc les réglages de build Netlify sont probablement configurés dans le dashboard Netlify.

## Développement local

Installer les dépendances :

```bash
npm install
```

Lancer le serveur de développement :

```bash
npm run dev
```

Ouvrir [http://localhost:3000](http://localhost:3000).

## Build

Créer un build de production :

```bash
npm run build
```

Lancer le serveur de production localement :

```bash
npm run start
```

## Publication

Pour publier un changement :

```bash
npm run build
git status
git add .
git commit -m "Update blog"
git push origin main
```

Netlify devrait ensuite détecter le push sur `main`, exécuter le build configuré, puis déployer le site mis à jour.

## Contenu

Les articles sont stockés dans [`_posts`](./_posts). Chaque fichier Markdown représente un article et contient du front matter pour les métadonnées comme le titre, l'extrait, l'image de couverture, l'auteur et la date.

Les assets statiques vivent dans [`public`](./public), notamment les images d'articles, les images d'auteurs, les images Open Graph et les favicons.

## Structure du projet

```text
.
├── _posts/                 # Articles Markdown
├── public/                 # Assets statiques servis à la racine du site
├── src/app/                # Pages et composants Next.js App Router
├── src/interfaces/         # Types TypeScript du contenu
├── src/lib/                # Helpers de chargement des articles et Markdown
├── package.json            # Scripts npm et dépendances
└── README.md               # README anglais
```

## Commandes utiles

| Commande | Rôle |
| --- | --- |
| `npm run dev` | Lance le serveur de développement local |
| `npm run build` | Génère le site de production |
| `npm run start` | Lance le site builde localement |

## Notes

- La branche par défaut est `main`.
- Le remote Git est `git@github.com:craftskillz/blog.git`.
- Le domaine est géré par AWS Route 53.
- Le site est hébergé et déployé par Netlify.
