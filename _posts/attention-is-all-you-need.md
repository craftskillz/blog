---
title: "Attention is all you need"
excerpt: "Dans la table d'un LLM, « chat » évoque davantage une discussion qu'un félin. Pourtant, dès que vous parlez d'un chat qui dort, le modèle comprend. Entre les deux, les mots se sont regardés : c'est l'attention."
coverImage: "/assets/blog/attention-is-all-you-need/cover-v2.jpg"
date: "2026-12-29T15:12:37.000Z"
author:
  picture: "/assets/blog/authors/yma_logo.png"
ogImage:
  url: "/assets/blog/attention-is-all-you-need/cover-v2.jpg"
video:
  url: "https://youtu.be/mEloKhEydLQ"
  thumbnail: "/assets/blog/attention-is-all-you-need/video.jpg"
---

Dans l'article précédent, [Des tokens aux vecteurs](/posts/from-tokens-to-vectors), nous avons vu que chaque token reçoit un vecteur, une flèche dont la direction porte le sens. Ce vecteur est lu dans une table, et il est toujours le même, quelle que soit la phrase.

C'est gênant pour un mot comme _chat_.<br>
En français, c'est un animal tandis qu'en anglais, une discussion.<br>
Dans la table du petit modèle que nous avions examiné, c'est la discussion qui l'emporte.

Alors comment un LLM comprend-il que, dans la phrase _Sur le canapé dort le chat_, il est question de l'animal ?<br>
Il faut que la flèche de _chat_ **change de direction**, en fonction des mots qui l'entourent.<br>
Le mécanisme qui rend cela possible s'appelle l'**attention**.

## Comprendre un mot, c'est regarder les autres

Avant de voir comment fait la machine, observons ce que nous faisons nous-mêmes.<br>
Voici une phrase :

_Le chat que la souris que le chien poursuit regarde dort._

À première vue, elle semble incorrecte : trop de mots, trop de verbes.<br>
Pourtant elle est grammaticalement correcte !<br>
Ajoutons quelques virgules, pas forcément très académiques, je vous l'accorde :

_Le chat, que la souris, que le chien poursuit, regarde, dort._

Cette fois, le sens apparaît : un chien poursuit une souris, qui regarde un chat, qui dort.

![Un chat dort dans un fauteuil ; une souris le regarde, poursuivie par un chien](/assets/blog/attention-is-all-you-need/dog_mouse_cat.jpg)

Pour y arriver, il a fallu relier chaque verbe à son sujet et même s'aider des virgules pour éclaircir tout ça.<br>
Et pour _dort_, le bon sujet n'est ni le chien ni la souris, pourtant plus proches : c'est _chat_, tout au début de la phrase.

D'ailleurs, si je demande à Claude, il comprend bien ce dont je parle.<br>
Regardez notre échange :

```text
Moi :
Que veut dire cette phrase ?
Le chat que la souris que le chien poursuit regarde dort.

Claude :
Elle veut dire que le chat dort. Le reste précise de quel chat il s'agit :

- Le chat dort : c'est la phrase principale.
- La souris regarde le chat : « que la souris […] regarde » précise quel chat.
- Le chien poursuit la souris : « que le chien poursuit » précise quelle souris.

La structure est emboîtée, comme des parenthèses :

Le chat [que la souris [que le chien poursuit] regarde] dort.

En plus clair : un chien poursuit une souris, cette souris regarde un chat, et ce chat dort.

La phrase est grammaticalement correcte, mais difficile à comprendre, car il faut garder trois sujets en mémoire (chat, souris, chien) avant de rencontrer leurs verbes, qui arrivent dans l'ordre inverse (poursuit, regarde, dort). Les linguistes appellent cela un enchâssement central (center embedding), un exemple classique pour montrer qu'une phrase peut respecter la grammaire tout en dépassant notre mémoire de travail.
```

Tous les mots ne comptent donc pas autant les uns pour les autres, et la distance ne dit pas lesquels comptent.

![La phrase découpée en tokens, avec trois arcs : « dort » est relié à « chat », tout au début ; « regarde » à « souris » ; « poursuit » à « chien »](/assets/blog/attention-is-all-you-need/qui_fait_quoi.svg)

Voilà exactement ce que l'attention permet à un modèle : **relier un token à un autre, même éloigné, et donner plus de poids à ceux qui l'éclairent**.

## L'attention, un mélange bien dosé

Revenons à notre canapé.<br>
Pour adapter le vecteur de _chat_ à la phrase, le modèle y ajoute un peu de chacun des tokens, _chat_ compris.<br>
Mais pas à parts égales : un pourcentage fixe le poids de chacun dans ce mélange.<br>
C'est ce poids qu'on appelle l'attention.

En mathématiques, additionner des vecteurs donne un nouveau vecteur, avec le même nombre de dimensions. _chat_ reste donc une flèche dans le même espace, mais cette flèche ne pointe plus dans la même direction.

Dans notre phrase, _dort_ compte pour 40 % du mélange, et _Sur_ pour 5 % seulement :

![La phrase « Sur le canapé dort le chat » : des flèches vont de chaque token vers « chat » ; « dort » apporte 40 % du mélange, « canapé » 20 %, « chat » lui-même 20 %, et les trois petits mots se partagent le reste](/assets/blog/attention-is-all-you-need/partage_attention.svg)

D'où viennent ces pourcentages ?

> [!NOTE]
> Attention, on passe en mode vulgarisation !<br>
> Je vais faire parler les mots, avec des questions et des étiquettes.<br>
> Dans la vraie vie, un modèle ne se demande rien et ne lit aucune étiquette : tout n'est que mathématiques et nombres.<br>
> Mais, par analogie, on peut considérer que cela fonctionne ainsi.<br>
> Même les formations de deep learning l'expliquent avec ces trois notions.<br>
> Elles les appellent _query_, _key_ et _value_, que je traduis ici par question, étiquette et contenu.

À partir de son vecteur, chaque token en calcule trois autres, qui jouent chacun un rôle [^1] :

- une **question** : ce que je cherche chez les autres ;
- une **étiquette** : ce que j'ai à proposer ;
- un **contenu** : ce que je transmets si l'on s'intéresse à moi.

Imaginons que chaque mot remplisse une petite fiche.<br>
_chat_ pose sa question, et chacun montre la sienne :

![La question de « chat » : « Je peux avoir plusieurs sens. Qui peut m'aider à savoir lequel ? ». Quatre fiches y répondent. « Sur » : étiquette « je situe quelque chose », contenu « il est question d'un lieu », score 0, soit 5 %. « canapé » : « je suis un meuble », « on est sans doute dans une maison », score 1,4, soit 20 %. « dort » : « je dis ce que fait quelqu'un », « il s'agit d'un être vivant », score 2,1, soit 40 %. « chat » : « je suis le mot à préciser », « animal ou discussion », score 1,4, soit 20 %](/assets/blog/attention-is-all-you-need/question_etiquette_contenu.svg)

L'étiquette de _dort_ est celle qui répond le mieux à la question : _dort_ obtient le meilleur score, et c'est donc son contenu qui pèsera le plus lourd dans le mélange.

Revenons aux mathématiques. La question, l'étiquette et le contenu sont en réalité trois vecteurs, que l'on ne sait en général pas traduire aussi clairement en mots.<br>
La façon de les calculer est apprise pendant l'entraînement.

La question de _chat_ est donc une flèche, que le modèle compare à celle de chaque étiquette.<br>
Plus les deux s'accordent, plus le score est élevé, et ces scores sont ensuite convertis en pourcentages. C'est la même idée que dans l'article précédent : comparer des directions.

Comme tous les tokens d'une même phrase s'interrogent entre eux, on parle d'**auto-attention** (_self-attention_).

## Et la flèche tourne

Une fois les pourcentages connus, il reste à faire le mélange.<br>
Gardons pour l'exemple deux dimensions seulement, _animal_ et _conversation_, et deux opérations :

1. on **mélange** les contenus des tokens, chacun selon son pourcentage ;
2. on **ajoute** ce mélange au vecteur de départ.

![À gauche, le mélange : 20 % de « canapé », 40 % de « dort » et 20 % de « chat » donnent 0,48 en animal et 0,24 en conversation ; ajouté au vecteur de départ de « chat », 0,20 et 0,90, cela donne 0,68 et 1,14. À droite, la flèche de « chat » qui se tourne vers l'axe animal](/assets/blog/attention-is-all-you-need/fleche_qui_tourne.svg)

Pour l'axe _animal_, le mélange donne 0,2 × 0,4 + 0,4 × 0,9 + 0,2 × 0,2 = 0,48.<br>
C'est surtout _dort_ qui l'apporte, parce qu'il pèse le plus lourd dans le mélange, et qu'il s'emploie volontiers avec des êtres vivants.

La flèche de _chat_ s'est tournée vers l'animal.<br>
Pas complètement : elle penche encore du côté de la conversation, mais ce n'était qu'un seul passage, et un LLM en enchaîne beaucoup.

## Un token ne regarde qu'en arrière

Vous avez peut-être remarqué que j'ai écrit _Sur le canapé dort le chat_, et non _Le chat dort sur le canapé_. Ce n'est pas pour la poésie.

Dans les LLM qui génèrent du texte, comme GPT-3, **un token ne peut regarder que lui-même et ceux qui le précèdent** [^2].

![Un tableau pour la phrase « Le chat dort sur le canapé » : « Le » ne peut regarder que lui-même, « chat » regarde « Le » et lui-même, et ainsi de suite jusqu'à « canapé », qui peut regarder toute la phrase](/assets/blog/attention-is-all-you-need/regarder_en_arriere.svg)

La raison est simple : ces modèles apprennent à prédire la suite d'un texte. S'ils pouvaient la voir, il n'y aurait plus rien à prédire.

Dans _Le chat dort sur le canapé_, le vecteur de _chat_ n'est donc influencé ni par _dort_, ni par _canapé_. Il n'a que _Le_ pour s'orienter. L'information n'est pas perdue pour autant : c'est _dort_ qui regarde _chat_, puis _canapé_ qui peut regarder les deux. Le sens s'accumule vers la fin, et c'est **le vecteur du dernier token**, celui qui a pu tout regarder, qui sert à prédire la suite.

> [!INFO]
> Ce que je ne vous avais pas encore dit, c'est qu'on peut aussi comparer des textes entiers.<br>
> Certains modèles sont entraînés à résumer une question ou un paragraphe en **un seul vecteur**, par exemple celui du dernier token, ou la moyenne de tous.<br>
> Que le texte fasse cinq mots ou cinq pages, ce vecteur a toujours le même nombre de dimensions, et deux textes qui parlent de la même chose pointent dans des directions proches [^3].<br>
> Pour un livre, on le découpe plutôt en passages, avec un vecteur pour chacun.<br>
> Et oui, on peut alors comparer une question à tous ces passages, pour retrouver ceux qui ont le plus de chances d'y répondre !

## Et dans un vrai modèle ?

Peut-on voir cette flèche tourner ? Oui.<br>
Reprenons Qwen3-0.6B, le petit modèle de l'article précédent, et comparons le vecteur de _chat_ à deux repères : l'animal (_cat_, en anglais) et la conversation.<br>
D'abord dans la table, puis après 12 des 28 couches du modèle, dans trois phrases [^4].

![Similarités de « chat » avec l'animal et avec la conversation : dans la table, 0,10 et 0,41 ; dans « Le chat », 0,46 et 0,19 ; dans « Sur le canapé dort le chat », 0,64 et 0,15 ; dans « We had a long chat », 0,18 et 0,69](/assets/blog/attention-is-all-you-need/chat_selon_la_phrase.svg)

Au départ, _chat_ est du côté de la conversation. À l'arrivée, tout dépend de la phrase :
- avec _Sur le canapé dort le_ devant lui, il passe nettement du côté de l'animal
- avec _We had a long_, il s'ancre encore plus dans la conversation
- et un simple _Le_ suffit déjà à le faire basculer, sans doute parce qu'il signale que l'on parle français

C'est le même token et le même vecteur de départ, mais **l'arrivée dépend du contexte**.

## Plusieurs regards, couche après couche

Un seul mélange ne suffirait pas.<br>
Dans notre phrase tordue, _regarde_ doit trouver qui regarde, mais aussi qui est regardé.<br>
Le modèle prépare donc plusieurs mélanges en parallèle, chacun avec ses propres questions et étiquettes.<br>
On les appelle des **têtes d'attention** : GPT-3 en a 96 par couche [^5].

![Deux têtes d'attention pour le même token « regarde » : la tête 1 cherche qui regarde et puise dans « souris » ; la tête 2 cherche qui est regardé et puise dans « chat », au début de la phrase ; le vecteur de « regarde » est enrichi par toutes les têtes à la fois](/assets/blog/attention-is-all-you-need/tetes_attention.svg)

Que regarde chaque tête ? Personne ne le décide, mais on peut l'observer.<br>
En 2019, des chercheurs ont étudié celles de BERT, un modèle de Google : certaines reliaient surtout un verbe à son complément d'objet, d'autres un nom à son déterminant [^6].<br>
Beaucoup d'autres n'ont pas de rôle aussi lisible.

Et tout recommence à la couche suivante.<br>
L'attention y repart de vecteurs déjà enrichis : _dort_ n'y est plus un verbe isolé, mais un verbe qui a déjà regardé ses voisins.

Entre deux passages d'attention, chaque vecteur traverse aussi des neurones, ceux dont je vous parlais dans [Un neurone, plusieurs concepts](/posts/one-neuron-many-concepts).

Les rôles sont ainsi répartis :
- l'attention fait circuler l'information entre les tokens
- les neurones travaillent sur chaque token séparément

## De la dernière flèche au mot suivant

À la sortie des couches, le modèle dispose d'une flèche chargée de tout ce qui précède : celle du dernier token. Mais une flèche n'est pas un mot. Comment passe-t-il de l'une à l'autre ?

De la façon la plus simple qui soit : il la compare aux flèches de tous les tokens qu'il connaît. Plus un token s'accorde avec elle, plus son score est élevé, et ces scores sont convertis en pourcentages.<br>
Dans certains modèles, comme Qwen3-0.6B, ces flèches sont même celles de la table de départ [^7].

Donnons-lui **_Le chat dort sur le_**.<br>
Ses premiers choix sont _sol_ (9 %), _lit_ (6 %) et _dos_ (4 %) : rien d'absurde pour un chat qui dort.<br>
Il ne reste plus qu'à choisir un token, l'ajouter à la phrase, et recommencer pour le suivant.

Doit-il toujours prendre le premier de la liste ? Pas forcément, et c'est une autre histoire.

## Pourquoi « all you need » ?

L'attention n'est pas née avec les LLM.<br>
En 2014, elle servait déjà à la traduction automatique, en complément de réseaux dits récurrents, qui lisaient les phrases un mot après l'autre [^8].

En 2017, huit chercheurs, pour la plupart chez Google, proposent de se passer de cette lecture mot à mot et de bâtir leur modèle autour de la seule attention.<br>
Ils l'appellent le **Transformer**, et donnent à leur article un titre resté célèbre, que je leur emprunte ici : _Attention Is All You Need_ [^9].<br>
**Transformer**, c'est le « T » de GPT.

Le titre exagère un peu, puisque les neurones sont toujours là.<br>
Mais l'idée a tenu : tous les tokens d'un texte peuvent être traités en même temps pendant l'entraînement, au lieu d'attendre leur tour, et un mot peut en atteindre un autre directement, même très éloigné.

## Ce qu'il faut en retenir

![Le trajet dans le modèle : la table donne un vecteur par token ; dans chaque couche, l'attention fait échanger les tokens, puis les neurones traitent chacun séparément ; cette couche est répétée 28 fois dans Qwen3-0.6B et 96 fois dans GPT-3 ; le dernier vecteur sert à trouver le token suivant](/assets/blog/attention-is-all-you-need/attention_dans_le_modele.svg)

Le vecteur lu dans la table n'est qu'un point de départ.<br>
Grâce à l'attention, chaque token regarde ceux qui le précèdent, choisit lesquels comptent, et ajoute à son propre vecteur un mélange de ce qu'ils transmettent.<br>
Sa flèche tourne, couche après couche, jusqu'à porter un sens propre à cette phrase.

C'est ainsi que _chat_, qui évoquait une conversation, devient l'animal qui dort sur le canapé.

Et du premier vecteur jusqu'au mot suivant, le modèle n'aura fait que cela : comparer des flèches, et les faire tourner.

[^1]: Chacun des trois s'obtient en multipliant le vecteur du token par une matrice de poids apprise. Le score est le produit scalaire de la question et de l'étiquette, divisé par la racine carrée de leur nombre de dimensions ; une fonction appelée _softmax_ convertit ensuite les scores en pourcentages. Voir [Attention Is All You Need](https://arxiv.org/abs/1706.03762), Vaswani et al. (2017), section 3.2.

[^2]: On parle d'attention masquée, ou causale : les scores des tokens suivants sont remplacés par −∞ avant la conversion en pourcentages, ce qui leur donne un poids nul ([Vaswani et al.](https://arxiv.org/abs/1706.03762), section 3.2.3). D'autres modèles, comme [BERT](https://arxiv.org/abs/1810.04805) (Devlin et al., 2018), regardent dans les deux sens, mais ils ne sont pas conçus pour écrire un texte mot après mot.

[^3]: [Sentence-BERT](https://arxiv.org/abs/1908.10084) : Reimers et Gurevych (2019) font par défaut la moyenne des vecteurs de tous les tokens, et entraînent le modèle pour que les vecteurs de phrases se comparent par similarité cosinus. [Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) garde celui du dernier token, avec 1 024 dimensions au plus. La longueur du texte reste limitée : 32 000 tokens environ pour ce dernier.

[^4]: Mesures faites sur les poids publiés de [Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B). Chaque repère est la moyenne des vecteurs du dernier mot de trois courtes expressions anglaises (_The cat_, _My dog and my cat_, _She feeds the cat_ pour l'animal ; _The conversation_, _We had a long conversation_, _Join the discussion_ pour la conversation), prise à la même couche. Le vecteur moyen de quelques phrases sans rapport est retiré avant la comparaison, car les vecteurs penchent tous du même côté. Avec d'autres repères, d'autres phrases ou sans ce retrait, les valeurs changent, mais pas le sens dans lequel _chat_ bascule. Ce déplacement est l'effet des couches entières, attention et neurones ; mais seule l'attention peut y faire entrer les autres mots.

[^5]: [Language Models are Few-Shot Learners](https://arxiv.org/abs/2005.14165) : Brown et al. (2020), table 2.1, donnent pour GPT-3 96 couches de 96 têtes chacune.

[^6]: [What Does BERT Look At?](https://arxiv.org/abs/1906.04341) : Clark et al. (2019) trouvent des têtes qui repèrent les compléments d'objet direct, les déterminants des noms ou les objets des prépositions avec plus de 75 % de réussite, sans que le modèle ait reçu de leçon de grammaire. BERT regarde dans les deux sens, contrairement à GPT-3.

[^7]: C'est le cas quand le modèle partage ses poids entre l'entrée et la sortie (_tie_word_embeddings_ dans la [configuration de Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B/blob/main/config.json)) ; d'autres modèles ont une seconde table, réservée à la sortie. Le score est un produit scalaire, converti en pourcentage par la fonction _softmax_ ([Vaswani et al.](https://arxiv.org/abs/1706.03762), section 3.4). Les pourcentages cités sont mesurés sur Qwen3-0.6B.

[^8]: [Neural Machine Translation by Jointly Learning to Align and Translate](https://arxiv.org/abs/1409.0473) : Bahdanau, Cho et Bengio (2014) laissent leur traducteur chercher, pour chaque mot à produire, les parties utiles de la phrase d'origine.

[^9]: [Attention Is All You Need](https://arxiv.org/abs/1706.03762) : dès le résumé, Vaswani et al. (2017) présentent une architecture fondée uniquement sur des mécanismes d'attention, sans récurrence ni convolution. Elle visait d'abord la traduction.
