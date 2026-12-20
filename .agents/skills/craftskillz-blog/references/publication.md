# Publication

À lire pour `<# check-publication #>`, `<# publish #>` ou toute demande de mise en ligne. Publier, c'est déplacer l'article dans `_posts/` puis pousser sur `main` : Netlify déploie alors le site. L'agent prépare tout jusqu'au build ; **le commit et le push appartiennent à l'auteur**, et ne sont faits par l'agent que sur demande explicite, au moment où elle est faite.

## Prêt à publier ? (`check-publication`)

Mode revue : ne rien modifier. Rendre une liste de contrôle avec, pour chaque point, ✅ ou ce qui manque :

1. **Aucune directive active ni repère en attente** : `python3 <skill>/scripts/tags.py <article>` ne liste rien (les directives `check-publication` et `publish` elles-mêmes exceptées).
2. **Contrôles automatiques** : `python3 <skill>/scripts/check_article.py <article> --publication` sans erreur, chaque avertissement corrigé ou voulu.
3. **Frontmatter** : titre et excerpt conformes à la [ligne éditoriale](ligne-editoriale.md), couverture déposée.
4. **Contenu** : faits sourcés, ouverture finale présente, liens externes vérifiés (ouvrir chaque URL citée si l'outil le permet, sinon dire qu'ils ne l'ont pas été).
5. **Relecture humaine** : rappeler que l'auteur relit le rendu avec `npm run dev` sur `http://localhost:3000/posts/<slug>` — une fois l'article dans `_posts/`.

## Publier (`publish`)

1. Faire les contrôles de `check-publication`. S'il reste une erreur, une directive ou un repère en attente, s'arrêter et les lister : on ne publie pas un article incomplet.
2. Déplacer le fichier : `git mv _drafts/<slug>.md _posts/<slug>.md` si le brouillon est suivi par git, sinon `mv`.
3. Fixer `date` à l'instant présent en UTC, au format `2026-03-22T10:00:00.000Z`, sauf date demandée par l'auteur. Cette date place l'article en tête de la page d'accueil.
4. Retirer la directive `<# publish #>`, relancer `check_article.py <article> --publication`, puis `npm run build` ; un échec de build se diagnostique et se corrige avant toute autre chose.
5. Rendre compte : fichiers déplacés et modifiés, résultat du build, et les gestes restants pour l'auteur — relire le rendu avec `npm run dev`, commiter (proposer un message au format du dépôt, par exemple `feat(Blog Post <titre court>):`), pousser sur `main`.

Pour dépublier, l'auteur redéplace l'article dans `_drafts/` et pousse : l'URL disparaît alors du site.
