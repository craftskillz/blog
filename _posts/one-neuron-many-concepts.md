---
title: "Un neurone, plusieurs concepts"
excerpt: "Un LLM compte des millions de neurones et range ses mots dans des espaces à des milliers de dimensions. On imagine volontiers un neurone par concept, bien rangé dans son coin. La réalité est plus étonnante : le modèle range bien plus d'idées qu'il n'a de place."
coverImage: "/assets/blog/one-neuron-many-concepts/cover-v2.jpg"
date: "2026-12-10T10:00:00.000Z"
author:
  picture: "/assets/blog/authors/yma_logo.png"
ogImage:
  url: "/assets/blog/one-neuron-many-concepts/cover-v2.jpg"
video:
  url: "https://youtu.be/9ryJZnSh7uk"
  thumbnail: "/assets/blog/one-neuron-many-concepts/video.jpg"
---

Je suis en ce moment une formation sur les réseaux de neurones. Elle introduit beaucoup de concepts, et chacun d'eux soulève une question dans mon esprit. L'une d'elles, sur la façon dont les neurones se partagent les concepts, m'a suffisamment occupé pour que j'aie envie de la partager.

Les LLM stockent leurs poids dans des couches de neurones, notamment des **MLP** (pour *multilayer perceptron*, les blocs de neurones « classiques » de chaque couche). Et on sait que les vecteurs qui représentent les mots les placent dans des sortes d'« espaces conceptuels », où des mots de sens proche se retrouvent proches.

D'où ma question : est-ce qu'un groupe de neurones est dédié à un concept particulier ? Ou est-ce qu'un même neurone sert plusieurs concepts ? Et vu la taille de ces espaces, plusieurs milliers de dimensions, n'y a-t-il pas une disproportion quelque part ?

Je vous propose d'y répondre pas à pas, sans formule ou presque.

## Un neurone n'est qu'un calcul

Commençons par démystifier le mot. Un neurone de LLM n'a rien de physique : pas de puce, pas de composant dédié. Le terme vient d'une analogie lointaine avec le cerveau, mais concrètement, **un neurone, c'est un calcul**.

![Un neurone tel qu'on le dessine, avec ses entrées, ses poids et une somme, et ce qu'il calcule réellement : multiplier le vecteur du mot par ses poids, additionner, appliquer un seuil](/assets/blog/one-neuron-many-concepts/neurone_schema_et_calcul.svg)

Il reçoit le vecteur d'un mot, c'est-à-dire une liste de nombres, et fait trois choses :

1. il multiplie chaque nombre du vecteur par un **poids** qui lui est propre ;
2. il additionne le tout ;
3. il passe le résultat dans une petite fonction qui laisse passer les valeurs positives et écrase les négatives vers zéro, un peu comme un seuil.

Le nombre obtenu est son **activation** : à quel point il « réagit » à ce mot, dans ce contexte.

Prenons un vecteur à trois dimensions pour l'exemple. Le mot arrive sous la forme _[0,5 ; -1 ; 2]_, et notre neurone a pour poids _[2 ; 0,5 ; 1]_. Il calcule 0,5 × 2 + (-1) × 0,5 + 2 × 1 = 2,5. Le résultat est positif : le neurone s'active, à 2,5.

Regardez ce qui se passe géométriquement. Les poids d'un neurone forment eux aussi un vecteur, donc une **direction** dans l'espace. Le calcul mesure à quel point le vecteur du mot « pointe » dans cette direction : plus il est aligné, plus le neurone s'active [^1]. Le neurone est donc une sorte de détecteur de direction. Mais, nous le verrons, la direction qu'il détecte n'est presque jamais celle d'un concept unique.

![Un neurone, détecteur de direction : le mot A, presque aligné avec les poids du neurone, l'active fortement ; le mot B, perpendiculaire, donne un résultat proche de zéro ; le mot C, opposé, donne un résultat négatif écrasé à zéro](/assets/blog/one-neuron-many-concepts/neurone_detecteur_de_direction.svg)

Dans la machine, personne ne calcule les neurones un par un. Les poids de tous les neurones d'une couche sont rangés dans un grand tableau de nombres, une **matrice**, et calculer tous les neurones d'un coup revient à faire une seule multiplication de matrices : exactement l'opération pour laquelle les GPU sont conçus.

Pour GPT-3, les vecteurs ont 12 288 dimensions, et chaque MLP compte quatre fois plus de neurones, soit 49 152 par couche, sur 96 couches [^2]. Ces MLP ne sont pas les seuls à porter des poids, les couches d'attention en ont aussi, mais ils en concentrent environ les deux tiers [^3]. Au total, physiquement, il n'y a que des nombres en mémoire : 175 milliards de poids, qui occupent environ 350 Go s'ils sont stockés sur 16 bits chacun.

## D'où vient ce vecteur ?

Mais de quels vecteurs parle-t-on, au juste ?

Un prompt contient plusieurs mots, et **chaque mot passe devant tous les neurones, en parallèle et indépendamment des autres** [^4]. Prenons le prompt _Le chat dort_. Juste avant le MLP, la couche d'attention a fait son travail : chacun des trois mots a toujours son propre vecteur, mais ce vecteur est désormais enrichi du contexte des mots qui le précèdent (j'explique pourquoi dans [Attention is all you need](/posts/attention-is-all-you-need)). Celui de « dort » ne représente plus une action quelconque, mais ce que fait le chat. Ensuite, les vecteurs de « Le », de « chat » et de « dort » traversent en même temps tous les neurones du MLP, mais chacun pour son propre compte : mêmes neurones, mêmes poids, trois calculs qui ne se mélangent pas.

Face à chaque vecteur qui le traverse, un neurone décide en quelque sorte de réagir ou non, selon des critères appris pendant l'entraînement : ses poids. Si le vecteur pointe dans la direction qu'il détecte, le neurone s'active, d'autant plus fort que l'alignement est grand. Sinon, le seuil le ramène à zéro et il reste muet.

![Une couche de Transformer pour le prompt « Le chat dort » : dans l'attention, chaque mot reçoit de l'information de ceux qui le précèdent ; dans le MLP, chaque vecteur enrichi traverse en parallèle les mêmes neurones, sans échange avec les autres, avec les mêmes poids](/assets/blog/one-neuron-many-concepts/chaque_mot_devant_tous_les_neurones.svg)

Retenez cette répartition des rôles : l'attention fait circuler l'information entre les mots, le MLP travaille sur chaque mot isolément. Et puisque tous les neurones reçoivent le même vecteur, ce qui les distingue, ce sont leurs poids, donc ce qu'ils détectent.

## Que deviennent les activations ?

Les activations servent à modifier le vecteur du mot : chaque neurone qui s'est activé y ajoute sa contribution, d'autant plus marquée que son activation est forte [^4]. Le vecteur ainsi complété repart vers la couche suivante, qui recommence : attention, puis MLP. Couche après couche, il s'enrichit.

Et tout ce travail a un but : choisir le mot suivant. Après la dernière couche, le vecteur du dernier mot du prompt porte en lui tout le contexte. Le modèle le transforme en un score pour chaque mot de son vocabulaire, puis en probabilités, et choisit le mot suivant parmi les plus probables [^5].

Ce mot est ajouté au prompt, et tout recommence pour trouver le suivant : chaque nouveau mot dépend de tous ceux qui le précèdent, y compris ceux que le modèle vient lui-même d'écrire. C'est ce qu'on appelle un modèle **autorégressif**. Les activations de millions de neurones, à chaque couche et pour chaque mot, sont donc autant de petites décisions qui, mises bout à bout, orientent le choix du prochain mot.

![Un mot après l'autre : « L'avocat est » ressort des couches du modèle avec « appelé », alors que « mûr » ou « vert » restaient possibles ; la phrase complétée repasse et ressort avec « à », puis « la », puis « barre », jusqu'à « L'avocat est appelé à la barre. » : mot après mot, le contexte fait lire « avocat » comme un métier et non comme un fruit](/assets/blog/one-neuron-many-concepts/autoregressif_avocat.svg)

Reste une question : d'où viennent les poids qui guident ces décisions ? C'est là qu'intervient l'entraînement.

## Personne ne programme les concepts

Comment ces neurones « naissent »-ils ? C'est sans doute la partie la plus surprenante.

Les ingénieurs ne choisissent que la **forme** du modèle : le nombre de couches, la taille des vecteurs, le nombre de neurones par MLP. Quelques lignes de configuration.

Au départ, les poids sont des petits nombres tirés **au hasard**. À sa naissance, aucun neurone ne « sait » rien.

C'est l'entraînement qui les sculpte. On montre au modèle des milliards de textes en lui demandant de prédire le mot suivant. À chaque erreur, un algorithme, la **rétropropagation**, calcule dans quel sens modifier chacun des poids pour que l'erreur diminue un peu, et les ajuste très légèrement. Puis on recommence, des milliards de fois.

![L'entraînement en quatre temps : les ingénieurs fixent la forme du modèle ; les poids partent du hasard ; une boucle répétée des milliards de fois lit un texte, prédit la suite, la compare au vrai mot et ajuste un peu tous les poids ; à la fin, des poids ajustés d'où des concepts ont émergé sans que personne ne les range](/assets/blog/one-neuron-many-concepts/entrainement_sculpte_les_poids.svg)

Personne ne décide donc que tel neurone s'occupera de tel concept. Les concepts **émergent**, parce qu'ils aident à prédire le mot suivant. Et rien n'oblige l'entraînement à produire un rangement lisible pour un humain : il produit le rangement qui marche le mieux. Nous allons voir que ce n'est pas du tout celui qu'on imagine.

## Plus de concepts que de neurones

Un espace de plusieurs milliers de dimensions paraît immense, et pourtant il y a **beaucoup plus de concepts que de neurones**. Faisons le compte pour GPT-3 : 49 152 neurones par couche, 96 couches, soit environ 4,7 millions de neurones de MLP. Cela semble énorme, jusqu'à ce qu'on pense à tout ce qu'un modèle « sait » : des dizaines de langues, des personnes, des lieux, des œuvres, des styles d'écriture, des notions de grammaire, de code, d'ironie… Un neurone par concept n'y suffirait pas.

Le modèle s'en sort par ce que les chercheurs appellent la **superposition** : il stocke plus de concepts qu'il n'a de dimensions, en faisant correspondre chacun à une direction plutôt qu'à un neurone [^6]. Deux propriétés rendent cela possible :

- **en grande dimension, la place ne manque pas** : on peut y tracer bien plus de directions presque perpendiculaires entre elles qu'il n'y a de dimensions, donc des concepts qui se gênent très peu ;
- **les concepts sont rares** : dans une phrase donnée, seule une infime partie d'entre eux est présente. Deux concepts qui partagent des neurones ne sont presque jamais actifs en même temps, et le partage coûte peu.

Je vous l'accorde, c'est contre-intuitif : on aurait plutôt tendance à imaginer qu'un espace aussi vaste laisse de la place libre. C'est l'inverse, il est occupé bien au-delà de ce que son nombre de dimensions laisserait croire.

Cette compression a une conséquence directe : la plupart des neurones sont **polysémantiques**. Ils réagissent à plusieurs concepts sans rapport entre eux, parce que plusieurs directions passent par eux. C'est le prix que le modèle paie pour stocker plus qu'il n'a de place [^6].

![La superposition : avec un neurone par concept, 2 neurones ne représentent que 2 concepts ; en superposition, 2 neurones en représentent 5, et le neurone 1 réagit à la fois à « chat » et à « HTML », il est polysémantique](/assets/blog/one-neuron-many-concepts/superposition_concepts_neurones.svg)

C'est aussi l'une des principales raisons pour lesquelles les modèles sont si difficiles à interpréter : regarder ce qui active un neurone ne suffit pas à savoir ce qu'il représente, puisqu'il mêle plusieurs concepts. Difficile, mais pas impossible, comme nous le verrons plus loin.

Il faut tout de même nuancer. Quelques neurones semblent n'avoir qu'un seul rôle, mais ils sont l'exception. Et certains faits précis, comme _la tour Eiffel est à Paris_, se localisent assez bien : une étude de 2022 les retrouve dans les MLP des couches intermédiaires, au point de pouvoir les modifier un par un [^7]. Mais cette localisation se fait à l'échelle d'une couche, pas d'un neurone dédié.

## Démêler les concepts

Si les concepts sont des directions qui traversent des neurones partagés, peut-on les retrouver ? En partie, oui.

En 2023, des chercheurs d'Anthropic ont appliqué au problème une technique appelée **dictionary learning**, à l'aide d'un *sparse autoencoder* : un petit réseau entraîné à réécrire les activations d'une couche comme une combinaison d'un petit nombre de directions, choisies dans un « dictionnaire » beaucoup plus grand que le nombre de neurones. Sur un petit modèle, une couche de 512 neurones a ainsi été décomposée en plus de 4 000 directions lisibles, qui représentaient séparément des séquences d'ADN, du langage juridique, des requêtes HTTP ou du texte en hébreu [^8].

En 2024, la même équipe a passé la méthode à l'échelle d'un vrai modèle de production, Claude 3 Sonnet, et en a extrait des millions de concepts [^9]. L'un d'eux est devenu célèbre : une direction qui s'active quand il est question du Golden Gate Bridge, que la mention soit en anglais, en japonais, en russe, ou même sur une image. En amplifiant artificiellement cette direction, le modèle s'est mis à ramener le pont dans presque toutes ses réponses. Demandez-lui comment dépenser dix dollars, et il vous conseillera de traverser le Golden Gate Bridge pour payer le péage [^10].

![Un pont pour les relier tous : avec le concept « Golden Gate Bridge » amplifié au maximum, Claude conseille de dépenser dix dollars au péage du pont, raconte l'histoire d'amour d'une voiture et de son pont, et affirme être lui-même le Golden Gate Bridge](/assets/blog/one-neuron-many-concepts/golden_gate_claude.svg)

> [!INFO]
> Les auteurs restent prudents : les concepts trouvés ne représentent qu'une petite partie de tout ce que le modèle a appris, et les extraire tous coûterait, avec les techniques actuelles, bien plus de calcul que l'entraînement du modèle lui-même [^9].

C'est un domaine de recherche jeune. On sait aujourd'hui lire certaines directions, mais on est encore loin d'une carte complète.

## Ce qu'il faut en retenir

Un neurone n'est pas un concept. C'est un simple calcul, une direction parmi d'autres, et il sert en général plusieurs concepts à la fois.

Un concept, lui, est une direction dans l'espace, qui traverse plusieurs neurones. Le modèle range ainsi beaucoup plus d'idées qu'il n'a de place, et c'est précisément ce qui rend ses neurones si difficiles à lire.

Retenez enfin que le modèle écrit un mot après l'autre, et que chacun de ces mots repasse dans ses couches pour orienter les suivants. Autrement dit, ce qu'il écrit nourrit ce qu'il va écrire ensuite. Que se passe-t-il, alors, si on lui laisse le temps d'écrire son raisonnement, étape par étape, avant de répondre ? C'est toute l'idée du *Chain of Thought*, qui améliore nettement ses performances sur les problèmes complexes [^11]. Nous la regarderons de près dans un prochain article.

[^1]: Ce calcul s'appelle un produit scalaire : il vaut la longueur des deux vecteurs multipliée par le cosinus de l'angle qui les sépare. L'alignement n'est donc pas seul en jeu, la longueur du vecteur compte aussi ; mais GPT-2 et GPT-3 normalisent les vecteurs avant chaque bloc (la *pre-normalization* mentionnée dans la [publication de GPT-3](https://arxiv.org/abs/2005.14165), section 2.1), ce qui ramène leurs longueurs à une échelle comparable. Un neurone ajoute en général à ce calcul un biais, un nombre qui lui est propre et décale le seuil à partir duquel il s'active.

[^2]: [Language Models are Few-Shot Learners](https://arxiv.org/abs/2005.14165) : Brown et al. (2020) décrivent GPT-3 175B avec 96 couches et des vecteurs de 12 288 dimensions (table 2.1), et une couche *feed-forward* quatre fois plus large que ces vecteurs (section 2.1).

[^3]: [Transformer Feed-Forward Layers Are Key-Value Memories](https://arxiv.org/abs/2012.14913) : Geva et al. (2021) rappellent que les couches *feed-forward* représentent les deux tiers des paramètres d'un Transformer, et montrent qu'elles fonctionnent comme des mémoires clé-valeur.

[^4]: [Attention Is All You Need](https://arxiv.org/abs/1706.03762) : Vaswani et al. (2017), section 3.3, décrivent le réseau *feed-forward* de chaque couche comme appliqué « à chaque position séparément et de façon identique », avec des paramètres différents d'une couche à l'autre ; ce réseau enchaîne deux transformations linéaires séparées par une fonction d'activation, la seconde combinant les réactions des neurones. La section 3.1 précise que le résultat de chaque bloc, attention comme *feed-forward*, s'ajoute au vecteur qui y est entré (une connexion dite résiduelle). Une précision de vocabulaire : un modèle ne découpe pas le texte en mots mais en *tokens*, des morceaux de mots ; je garde « mot » pour simplifier.

[^5]: [Attention Is All You Need](https://arxiv.org/abs/1706.03762) : Vaswani et al. (2017), section 3.4, convertissent la sortie du modèle en probabilités pour le prochain *token* par une transformation linéaire suivie d'une fonction *softmax*, et partagent cette matrice de poids avec celle des vecteurs d'entrée des mots : le score d'un mot mesure ainsi l'alignement entre le vecteur de sortie et le vecteur de ce mot.

[^6]: [Toy Models of Superposition](https://arxiv.org/abs/2209.10652) : Elhage et al. (2022) observent que les réseaux de neurones regroupent souvent des concepts sans rapport dans un même neurone (la polysémanticité), ce qui rend l'interprétabilité « beaucoup plus difficile », et l'expliquent par le stockage de concepts rares en superposition.

[^7]: [Locating and Editing Factual Associations in GPT](https://arxiv.org/abs/2202.05262) : Meng et al. (2022) montrent le rôle des modules *feed-forward* des couches intermédiaires dans le stockage des faits, et les modifient avec la méthode ROME (*Rank-One Model Editing*).

[^8]: [Towards Monosemanticity: Decomposing Language Models With Dictionary Learning](https://transformer-circuits.pub/2023/monosemantic-features/index.html) : Bricken et al. (2023) décomposent une couche de 512 neurones d'un petit Transformer en plus de 4 000 concepts interprétables ; présentation sur le [blog d'Anthropic](https://www.anthropic.com/research/towards-monosemanticity-decomposing-language-models-with-dictionary-learning).

[^9]: [Mapping the Mind of a Large Language Model](https://www.anthropic.com/research/mapping-mind-language-model) : Anthropic (mai 2024) présente l'extraction de millions de concepts dans la couche intermédiaire de Claude 3 Sonnet, détaillée dans [Scaling Monosemanticity](https://transformer-circuits.pub/2024/scaling-monosemanticity/index.html), ainsi que ses limites.

[^10]: [Golden Gate Claude](https://www.anthropic.com/news/golden-gate-claude) : Anthropic (mai 2024) décrit la démonstration où l'amplification du concept « Golden Gate Bridge » amène Claude à l'évoquer dans presque toutes ses réponses.

[^11]: [Chain-of-Thought Prompting Elicits Reasoning in Large Language Models](https://arxiv.org/abs/2201.11903) : Wei et al. (2022) montrent que faire générer au modèle une suite d'étapes de raisonnement intermédiaires améliore nettement sa capacité à résoudre des problèmes complexes.
