---
name: craftskillz-blog
description: Rédiger, relire et préparer la publication des articles du blog Craftskillz (dépôt Next.js avec `_posts/`, `_drafts/` et `public/assets/blog/`) selon sa ligne éditoriale et ses règles de rendu, à partir de demandes en français ou de directives écrites entre `<#` et `#>` (complete, rewrite-section, add footnote, generate-diagram, write-excerpt, generate-cover, check-publication, publish…). Utiliser pour créer un nouvel article, travailler un brouillon, produire un schéma ou un prompt de couverture, vérifier les faits ou la cohérence, préparer la mise en ligne d'un article de ce blog, ou guider l'auteur dans l'emploi des directives.
---

# Écrire pour le blog Craftskillz

Craftskillz est le blog personnel de l'auteur, publié sur www.craftskillz.com : « un blog de crafter qui s'intéresse à l'IA ». Les articles sont des fichiers Markdown en français, rendus par Next.js et déployés par Netlify à chaque push sur `main`. L'auteur écrit ; l'agent l'aide à rédiger, illustrer, relire et préparer la publication. Préserver sa voix, ses intentions et les nuances techniques ; vérifier les faits dans des sources primaires effectivement consultées.

Trois références complètent ce fichier ; les lire au moment indiqué :

- [Le blog](references/blog.md) : frontmatter, Markdown réellement rendu, assets, brouillons. **Avant toute écriture dans un article.**
- [La ligne éditoriale](references/ligne-editoriale.md) : public, voix, types d'articles, conventions. **Avant de rédiger ou de relire.**
- [La revue](references/revue.md), [les visuels](references/visuels.md) et [la publication](references/publication.md) : avant la tâche correspondante.

Dans les commandes ci-dessous, `<skill>` est le dossier de cette skill, celui qui contient ce fichier ; les lancer depuis la racine du blog, le dossier qui contient `_posts/`, `_drafts/` et `public/`.

## Le cycle d'un article

Un article naît dans `_drafts/<slug>.md`, que le site ignore, et ne passe dans `_posts/` qu'au moment de sa publication : **tout fichier de `_posts/` est mis en ligne au prochain push sur `main`**. Le push appartient à l'auteur ; l'agent ne pousse jamais, ne commite que sur demande explicite, et ne déplace un article vers `_posts/` que sur `<# publish #>` ou une demande équivalente.

## Choisir le mode

Trois modes ont des effets distincts :

- **Rédaction** : modifier directement le passage ou le fichier demandé, y compris pour insérer un visuel ou préparer la publication.
- **Revue** : présenter dans la conversation un diagnostic argumenté et des propositions. L'article, ses notes et ses directives restent intacts. L'auteur doit pouvoir considérer la revue avant de demander l'application des modifications. Appliquer ensuite seulement les changements demandés, sans solliciter une seconde confirmation pour ce périmètre.
- **Conseil** : expliquer les directives et suggérer des actions pertinentes, sans modifier l'article ni exécuter les actions seulement proposées.

Une demande explicite dans la conversation détermine le mode et le périmètre, même sans directive. Une demande de conseil ou de revue ne déclenche pas les directives de rédaction présentes dans l'article.

Lors d'une invocation sans autre demande, lister les brouillons de `_drafts/` et leurs directives avec `tags.py`, en donnant priorité à l'article en cours dans la conversation, puis proposer la suite et, en une ligne, la possibilité de commencer un nouvel article. Si plusieurs articles balisés restent des cibles plausibles, faire préciser la cible avant de les modifier. S'il n'existe aucune directive active, passer en **conseil** : cette absence est une occasion de proposer la suite, pas une erreur. Respecter un fichier explicitement désigné plutôt que d'élargir la recherche pour y trouver du travail. Les articles déjà publiés ne sont modifiés que sur demande explicite.

## Reconnaître les directives et leur périmètre

Une directive s'écrit `<# texte #>` : `<#`, une consigne sur une ligne, `#>`. Living Documentation l'affiche comme une pastille jaune. Seule cette forme est une directive : une balise `<complete>`, un chevron (`List<T>`) ou du HTML n'en sont pas.

Les noms du catalogue sont des raccourcis ; les demandes en français restent valides, par exemple `<# Je te laisse compléter #>` ou `<# complète avec un exemple concret #>`.

Une directive active est une instruction adressée à l'agent dans le texte source. Reconnaître les noms du catalogue, quelle que soit leur casse, et les consignes en langue naturelle ; une directive montrée en code, dans un commentaire ou échappée (`\<#`) n'est pas une tâche, sauf demande explicite de la traiter. Un passage laissé en attente porte le repère `<# en-attente: question pour l'auteur #>` ; ce repère ne permet pas d'inventer la réponse. En cas d'ambiguïté, demander une précision sur le seul segment concerné.

- **Insertion** : remplacer la directive à son emplacement. Une précision après `:` peut décrire le contenu attendu, par exemple `<# add-example: montrer un chargement progressif #>`.
- **Section** : placer la directive juste avant son titre ou dans la section. Un titre explicite, comme `<# rewrite-section: Le mécanisme d'attention #>`, prime sur la position. Le périmètre s'arrête au prochain titre de niveau égal ou supérieur, ou à la fin du fichier. Les notes de fin restent des annexes.
- **Article** : concerne le fichier entier, frontmatter compris. Une cible explicite peut restreindre une revue, par exemple `<# verify-facts: Les mots dans l'espace #>`.

## Catalogue

| Balise | Mode et périmètre | Résultat attendu |
| --- | --- | --- |
| `<# complete #>` | Rédaction, insertion | Combler le manque en prolongeant le raisonnement environnant. |
| `<# rewrite-section #>` | Rédaction, section | Développer les notes, réorganiser les idées, reformuler et relier les paragraphes pour construire un passage cohérent, fidèle à l'intention de l'auteur. |
| `<# simplify-section #>` | Rédaction, section | Rendre le passage accessible au public du blog : expliquer le vocabulaire, décomposer le raisonnement, alléger les phrases en conservant les nuances nécessaires à l'exactitude. |
| `<# add-example #>` | Rédaction, insertion | Ajouter un exemple concret ou une analogie dont les limites sont expliquées si nécessaire ; identifier les situations inventées comme illustratives. |
| `<# add footnote #>` | Rédaction, insertion | Rédiger une note explicative ou sourcée, remplacer la directive par un appel `[^n]` et ajouter sa définition en fin de fichier. |
| `<# add-callout #>` | Rédaction, insertion | Transformer le paragraphe qui suit en encadré ; la précision donne le type (`tip`, `info`, `note`, `important`, `warning`, `caution`) et éventuellement `inline`, sinon le déduire du propos. |
| `<# generate-diagram #>` | Rédaction, insertion | Produire un schéma SVG dans les assets de l'article et l'insérer, selon la [référence des visuels](references/visuels.md). |
| `<# generate-image #>` | Rédaction, insertion | Produire une illustration dans les assets de l'article, ou à défaut un prompt et un repère en attente, selon la [référence des visuels](references/visuels.md). |
| `<# generate-cover #>` | Rédaction, article | Rédiger le prompt de la couverture ; une fois l'image déposée, la vérifier et la relier à `coverImage` et `ogImage`. |
| `<# write-excerpt #>` | Rédaction, article | Rédiger ou réécrire l'`excerpt` du frontmatter : l'accroche de la page d'accueil et la description des aperçus de partage. |
| `<# link-series #>` | Rédaction, article | Relier l'article aux autres articles de sa série : renvoi au précédent en introduction, ouverture vers le suivant en conclusion. |
| `<# verify-article-coherence #>` | Revue, article | Examiner la construction, la progression pédagogique et le respect de la ligne éditoriale selon la [référence de revue](references/revue.md). |
| `<# verify-facts #>` | Revue, article | Vérifier les affirmations factuelles et leurs sources ; distinguer faits étayés, simplifications trompeuses, erreurs, informations périmées et points invérifiables. |
| `<# check-publication #>` | Revue, article | Dire si l'article est prêt à publier, selon la [référence de publication](references/publication.md), sans rien modifier. |
| `<# publish #>` | Rédaction, article | Préparer la mise en ligne selon la [référence de publication](references/publication.md) : déplacement vers `_posts/`, date, vérifications et build ; ni commit ni push sans demande explicite. |
| `<# suggest-next-steps #>` | Conseil, article | Proposer les prochaines actions utiles d'après le texte, avec les directives à copier et leur emplacement. |
| `<# craftskillz-help #>` | Conseil, aide générale | Présenter le catalogue, expliquer les effets sur le fichier et montrer comment placer et préciser les directives. |

Placer `<# add footnote #>` immédiatement après le terme ou le passage à annoter. Une précision peut orienter la note, par exemple `<# add footnote: expliquer ce terme et citer sa source #>`. Déduire son contenu du contexte en vérifiant les faits et les sources nécessaires ; l'auteur n'a pas à rédiger la note.

## Commencer un nouvel article

1. **Cadrer avec l'auteur** : le sujet, le type d'article (vulgarisation ou outil, voir la [ligne éditoriale](references/ligne-editoriale.md)), l'angle, ce que le lecteur doit savoir faire ou comprendre à la fin, et ce que l'auteur apporte : notes, expérience, outil, liens. Poser une à trois questions à la fois, pas un interrogatoire.
2. **Choisir le slug** : court, en kebab-case anglais, définitif une fois l'article publié puisqu'il forme l'URL `/posts/<slug>`.
3. **Créer le brouillon** :

   ```sh
   python3 <skill>/scripts/new_post.py <slug> --title "Titre en français"
   ```

   Le script crée `_drafts/<slug>.md` avec son frontmatter et le dossier `public/assets/blog/<slug>/`, et refuse un slug déjà pris dans `_drafts/` ou `_posts/`.
4. **Proposer un plan** suivant le squelette du type retenu, en titres `##`, avec sous chaque titre l'intention du passage ou les notes de l'auteur. Rédiger ensuite les sections que l'auteur confie, comme pour `<# rewrite-section #>`.

## Travailler le texte

1. **Lire l'article entier, la [référence du blog](references/blog.md) et la [ligne éditoriale](references/ligne-editoriale.md)** avant une intervention ou une revue. Pour une simple demande d'aide sur les directives, le catalogue suffit.
2. **Inventorier les directives actives** avec leur emplacement, leur mode et leur périmètre :

   ```sh
   python3 <skill>/scripts/tags.py _drafts/<slug>.md   # ou _drafts/ pour tous les brouillons
   ```

   Lorsqu'une même section comporte plusieurs directives, traiter ensemble les demandes compatibles. Si rédaction et revue sont demandées ensemble, effectuer la revue sur le texte résultant des modifications et le préciser dans le bilan.
3. **Clarifier l'intention lorsque nécessaire**, surtout pour retravailler une section : une à trois questions ciblées si l'angle, le message ou la place du passage restent ambigus, avec des options quand cela aide. Continuer les passages indépendants en attendant.
4. **Ne jamais inventer la voix personnelle de l'auteur.** Une anecdote, une expérience vécue, une opinion ou un choix d'outil écrit à la première personne vient de l'auteur. Si un passage en a besoin, lui poser la question ou laisser `<# en-attente: … #>`.
5. **Vérifier les faits avant de rédiger.** Chaque affirmation factuelle ajoutée s'appuie sur une source primaire effectivement consultée : spécification, documentation officielle, publication originale. L'idée de l'auteur est à examiner, pas à valider par défaut. En rédaction, corriger une erreur établie qui préserve son intention et la signaler au bilan ; si la correction impose une autre position ou reste invérifiable, laisser ce seul passage en attente avec `<# en-attente: … #>`. En revue, présenter les corrections sans les appliquer.
6. **Rédiger dans le périmètre retenu**, selon la ligne éditoriale : partir d'un exemple concret, construire l'intuition, expliquer les termes techniques à leur première occurrence, garder le gras pour les notions clés. Retirer les directives de rédaction traitées ; conserver un repère `<# en-attente: … #>` pour les seuls passages en attente. Les directives de revue et de conseil restent dans le fichier.
7. **Vérifier.** Citer les sources en notes `[^n]` définies en fin de fichier, au format `[^n]: [Titre](URL) : ce qu'elle établit.`, en poursuivant la numérotation existante. Puis :

   ```sh
   python3 <skill>/scripts/check_article.py _drafts/<slug>.md
   ```

   La rédaction est finie quand il ne rapporte aucune erreur, que chaque avertissement est corrigé ou voulu, et que `tags.py` ne liste plus aucune directive de rédaction traitée.

## Conseiller la suite

En mode conseil, proposer une à trois actions classées par utilité pour l'article actuel. Pour chaque proposition : observation précise, directive exacte à copier, emplacement et résultat attendu, en indiquant s'il s'agit d'une modification ou d'une revue. Sans article identifiable, lister les brouillons, présenter quelques possibilités du catalogue et proposer de commencer un nouvel article.

Après une rédaction ou une revue, ajouter au besoin une courte suggestion contextuelle : « À propos, tu peux utiliser… ». Ne pas répéter une proposition déjà écartée. Une suggestion ne déclenche ni l'insertion de sa directive ni l'exécution de la tâche : les directives sont lues lors d'un appel à la skill, rien ne surveille les fichiers.

## Compte rendu

Rendre compte de chaque directive inventoriée : traitée, partiellement traitée, en attente ou hors du périmètre de la demande. Distinguer modifications effectuées, diagnostics rendus et simples suggestions. Signaler les corrections factuelles et les sources consultées ; pour les visuels, le fichier produit et les limites de vérification ; pour une publication, ce qui reste à faire par l'auteur (relecture, commit, push).
