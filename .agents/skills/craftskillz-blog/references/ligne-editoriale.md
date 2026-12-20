# Ligne éditoriale

À lire avant de rédiger, de retravailler ou de relire un article. Ces règles décrivent le blog tel que l'auteur le veut ; les articles déjà publiés n'y sont pas toujours conformes et ne sont corrigés que sur demande.

## Public et sujets

Des développeurs, du junior au tech lead, curieux d'IA et de software craftsmanship. Ils connaissent le code mais pas forcément le sujet de l'article : tout terme technique qui sort du quotidien d'un développeur est expliqué à sa première occurrence, dans le texte ou en note.

Les sujets : comprendre l'IA et les LLM de l'intérieur, la pratique du développement assisté par l'IA, le craft (documentation, tests, architecture, outillage), et les outils open source de l'auteur. Pas de contenu d'entreprise ni de contenu sponsorisé.

## Voix

- **En français**, y compris les titres de section. Un terme anglais d'usage courant chez les développeurs reste en anglais (prompt, framework, context window), en italique ou expliqué s'il est peu connu.
- **« Je » pour l'auteur, « vous » pour le lecteur.** Le « nous » sert à embarquer le lecteur dans une démonstration (« Regardons comment ça se passe… »).
- **Ton direct et chaleureux**, comme une explication entre collègues : on admet une simplification (« je vous l'accorde »), on ose une question au lecteur, sans familiarité forcée ni emphase marketing.
- **Honnêteté sur les limites** : signaler ce qui est simplifié, ce qui reste débattu, ce qui est une opinion.
- **L'expérience vient de l'auteur.** Les anecdotes, souvenirs, opinions et retours d'usage à la première personne ne sont jamais inventés : les demander à l'auteur ou laisser `<# en-attente: … #>`.

## Construction

- **Partir du concret** : une idée reçue, un problème vécu, un exemple volontairement simple ; puis construire l'intuition pas à pas, et seulement ensuite le mécanisme ou la solution.
- **Un paragraphe par idée.** Pas de `<br/>` pour découper un paragraphe, sauf effet voulu (une chute, une réplique).
- **Titres de section** en `##`, `###` au besoin ; des titres qui disent ce que la section apporte (« Prédire le mot suivant ») plutôt que des étiquettes (« Partie 2 »).
- **Fin d'article** : toujours une ouverture vers la suite : le prochain article d'une série, un appel à essayer l'outil, une question laissée au lecteur.

## Mise en forme

- **Gras** : réservé aux notions clés, une à trois par paragraphe au plus, jamais une suite de mots isolés pour rythmer la phrase. Une notion mise en gras à sa définition ne l'est plus ensuite.
- **Italique** : exemples cités, termes étrangers rares, phrases données en exemple.
- **Encadrés** : avec parcimonie, un ou deux par article. `NOTE` pour le contexte (« cet outil est le mien »), `TIP` pour un conseil pratique ou une démo, `INFO` pour un aparté, `WARNING` ou `CAUTION` pour un piège réel, `IMPORTANT` pour ce qu'il ne faut pas manquer.
- **Liens externes dans le corps** : `<a href="…" target="_blank">texte</a>`. Dans les notes, `[Titre](URL)`.
- **Code** : un bloc de code pour une commande à copier ; code en ligne pour un nom de fichier, de commande ou d'option.
- **Visuels** : un schéma quand un mécanisme, un flux ou une relation se comprend mieux vu que lu ; jamais un visuel décoratif dans le corps.

## Notes de bas de page

- Sources et précisions en notes `[^n]`, numérotées dans l'ordre des appels, sans trou, toutes définies en fin de fichier.
- Pas de préfixe « (1) » dans la définition : le site numérote déjà les notes.
- Une source s'écrit `[^n]: [Titre](URL) : ce qu'elle établit.` ; une note explicative est une phrase complète.
- Toute affirmation factuelle ajoutée renvoie à une source primaire effectivement consultée.

## Titre, excerpt, longueur

- **Titre** : en français, court, qui dit le sujet ou la promesse, sans titre racoleur. Un titre anglais est admis quand il cite une œuvre (« Attention is all you need »).
- **Excerpt** : deux à trois phrases, 350 caractères au plus, sans Markdown ni retour à la ligne. Il pose le problème ou l'idée reçue et donne envie de lire, sans résumer la conclusion.
- **Longueur** : pas de règle fixe. Repères : 500 à 1 500 mots pour un article outil, 1 500 à 2 500 pour une vulgarisation. Une série vaut mieux qu'un article qui déborde.

## Types d'articles

Deux squelettes servent de repères, pas de moule : les adapter au sujet.

### Vulgarisation

Modèle : « Attention is all you need ».

1. **Accroche** : une idée reçue ou une explication courante, et pourquoi elle ne suffit pas.
2. **Pourquoi comprendre** : ce que le lecteur gagne à voir sous le capot (une analogie avec ce qu'il connaît déjà aide).
3. **Exemple concret**, volontairement simple ou poussé à l'extrême pour qu'on sente le phénomène.
4. **Le mécanisme, pas à pas**, chaque étape illustrée quand c'est possible ; les ordres de grandeur rendus tangibles.
5. **Ce qu'il faut en retenir**, en une ou deux idées.
6. **Ouverture** vers le prochain article de la série.

### Outil

Modèles : « Une documentation qui vit avec votre code », « Restez productifs et en sécurité ».

1. **Le problème vécu**, que le lecteur reconnaît.
2. **Encadré `NOTE`** dès le début s'il s'agit d'un outil de l'auteur : le dire, et dire pourquoi il l'a créé.
3. **L'idée ou le parti pris** de la solution, avec ses références (livre, pratique, auteur).
4. **Démarrer** : la commande ou le lien pour essayer, dans un bloc de code ou une démo cliquable.
5. **Le contexte** : pourquoi c'est pertinent maintenant, ce qui change concrètement pour le lecteur.
6. **Licence et liens** : dépôt, paquet, licence.
7. **Ouverture** : essayer, contribuer, ou la suite prévue.

## Séries

Un article d'une série renvoie au précédent dès l'introduction et annonce le suivant en conclusion. Une promesse faite à la fin d'un article publié (par exemple « Attention is all you need » annonce un article sur le *Chain of Thought*) est un engagement : la signaler quand un brouillon la tient, ou quand elle tarde.
