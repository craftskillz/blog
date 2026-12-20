# Visuels

À lire pour `<# generate-diagram #>`, `<# generate-image #>`, `<# generate-cover #>` ou toute demande de visuel.

Partir de ce que le lecteur doit comprendre. Utiliser les indications de la directive ; clarifier une intention visuelle seulement si le contexte ne permet pas de la déterminer. Tout fichier va dans `public/assets/blog/<slug>/`, avec un nom descriptif en kebab-case ou snake_case, et s'insère par un chemin absolu : `![Texte alternatif utile](/assets/blog/<slug>/fichier.svg)`.

## Schémas

Le blog ne rend pas Mermaid : un schéma est toujours un **fichier SVG**.

- **Par défaut, écrire le SVG directement**, comme les schémas de l'article « Attention is all you need » : `viewBox` sans dimensions fixes (`width="100%"`), police système (`system-ui, -apple-system, sans-serif`), libellés en français, peu de couleurs et une signification pour chacune.
- **Pour un flux complexe**, écrire du Mermaid dans un fichier temporaire, le convertir avec `mmdc -i schema.mmd -o public/assets/blog/<slug>/schema.svg -b white` (`npm install -g @mermaid-js/mermaid-cli`), puis supprimer le fichier temporaire. Le code Mermaid ne va jamais dans l'article.
- **Fond clair obligatoire** : un rectangle de fond blanc ou très clair couvrant tout le `viewBox`, pour rester lisible en thème sombre.
- **Exactitude** : sourcer les mécanismes et données représentés, distinguer illustration conceptuelle et observation réelle (le dire dans la légende ou le texte), vérifier que chaque libellé correspond au texte de l'article. Ouvrir ou rendre le SVG pour contrôler qu'il s'affiche sans chevauchement ; sinon dire que la vérification se limite au code.

## Illustrations

Une illustration raster (photo, rendu 3D, scène) ne se produit que si un outil de génération d'images est réellement disponible dans la session. Sinon, rédiger le prompt comme pour une couverture et laisser `<# en-attente: illustration à générer, prompt ci-dessous #>` à l'emplacement, sans annoncer un fichier inexistant.

## Couverture

`<# generate-cover #>` ne produit pas l'image : l'auteur la génère dans son outil.

1. **Rédiger un prompt** en anglais, prêt à copier, qui suit le style des couvertures du blog : composition abstraite en 3D, **dominante blanche et très claire**, matières translucides (verre, papier, résine) ou formes sculptées, lumière douce et diffuse, accents pastel discrets, beaucoup d'espace vide, pas de texte lisible, pas de logo, **format paysage 2:1**. Le sujet de l'article y est évoqué par une métaphore visuelle simple (pour « Attention » : trois blocs de verre que la lumière traverse en se transformant), pas par une représentation littérale.
2. **Laisser la directive en attente** tant que l'image n'est pas déposée : remplacer `<# generate-cover #>` par `<# en-attente: couverture à déposer dans public/assets/blog/<slug>/cover.jpg #>` et donner le prompt dans le compte rendu.
3. **Une fois l'image déposée**, vérifier qu'elle existe, qu'elle est en paysage proche de 2:1 (2000×1000 ou 1200×630 conviennent) et pèse raisonnablement (moins de 500 Ko de préférence), puis renseigner `coverImage` et `ogImage.url` et retirer le repère. `check_article.py` contrôle le chemin et le format.
