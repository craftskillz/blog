---
title: "Des tokens aux vecteurs"
excerpt: "Pour un LLM, « chat » n'est qu'une série de nombres. Comment des nombres peuvent-ils dire qu'un chat ressemble davantage à un chien qu'à un canapé ? Il suffit de les regarder autrement : comme des flèches dans l'espace."
coverImage: "/assets/blog/from-tokens-to-vectors/cover.jpg"
date: "2026-12-29T11:09:29.000Z"
author:
  picture: "/assets/blog/authors/yma_logo.png"
ogImage:
  url: "/assets/blog/from-tokens-to-vectors/cover.jpg"
video:
  url: "https://youtu.be/vnavKbiWkxw"
  thumbnail: "/assets/blog/from-tokens-to-vectors/video.jpg"
---

Dans l'article précédent, [Des mots aux tokens](/posts/from-words-to-tokens), nous avons vu que les mots que nous envoyons à un LLM sont découpés en tokens par un petit programme, le tokenizer. Chaque token reçoit un identifiant, puis une série de nombres. <br>
L'identifiant n'est qu'une étiquette. C'est la série de nombres, appelée **embedding**, que le LLM utilise vraiment.

Mais comment une série de nombres peut-elle dire quoi que ce soit d'un chat ? Et comment pourrait-elle dire qu'il ressemble davantage à un chien qu'à un canapé ?

Pour répondre, il faut cesser de voir ces nombres comme une liste, et commencer à les voir comme une **direction**.

## Une série de nombres est une flèche

Une série de nombres comme _[2 ; 3 ; 2]_ s'appelle un **vecteur**. Chaque nombre dit de combien avancer le long d'un axe : 2 sur le premier, 3 sur le deuxième, 2 sur le troisième. En partant de l'origine, on arrive à un point, et il ne reste plus qu'à tracer la flèche qui y mène.

![À gauche, une série de trois nombres : x vaut 2, y vaut 3, z vaut 2 ; à droite, la flèche correspondante dans un espace à trois axes, qui part de l'origine et arrive au point situé à 2, 3 et 2](/assets/blog/from-tokens-to-vectors/vecteur_nombres_fleche.svg)

La liste et la flèche sont deux façons de dire la même chose. En général, on peut dessiner un vecteur où l'on veut, mais pour **comparer** des tokens, on **fait partir** toutes les flèches **de l'origine**.

Trois nombres, trois **dimensions**. Les vrais embeddings en ont bien plus, des centaines ou des milliers, et là, notre imagination abandonne : nous vivons dans un espace à trois dimensions, et nous ne savons pas en visualiser davantage. <br>
On s'en sort en raisonnant en trois dimensions, puis en transposant. Cela s'appelle l'**analogie dimensionnelle**, et même les spécialistes en sont là. Geoffrey Hinton, l'un des pères des réseaux de neurones, donnait ce conseil à ses étudiants :

> Pour manipuler des hyperplans dans un espace à 14 dimensions, visualisez un espace en 3D et dites-vous « quatorze » très fort. Tout le monde fait ça. [^1]

Faisons donc comme tout le monde, et restons en trois dimensions pour l'instant.

## Perpendiculaires, donc rien en commun

Prenons trois tokens, _chat_, _guitare_ et _mardi_, et donnons à chacun son propre axe :

![Trois flèches partant du même point : « chat » vers le haut, « guitare » vers la droite et « mardi » vers l'avant ; elles forment des angles droits entre elles](/assets/blog/from-tokens-to-vectors/trois_tokens_perpendiculaires.svg)

Les trois flèches sont **perpendiculaires** : avancer dans la direction de _chat_ ne fait avancer ni vers _guitare_, ni vers _mardi_. Dans cette représentation, les trois tokens n'ont rien en commun.

Pour mesurer cela, on utilise souvent la **similarité cosinus**, un nombre qui ne dépend que de l'angle entre deux flèches [^2] :

- **1** : elles pointent dans la même direction ;
- **0** : elles sont perpendiculaires, sans rapport l'une avec l'autre ;
- **-1** : elles pointent dans des directions opposées.

Ce rangement a pourtant un gros défaut. Où mettre _chien_ ? Il faudrait lui ajouter un quatrième axe, perpendiculaire aux trois autres, et il n'aurait alors pas plus de rapport avec _chat_ qu'avec _mardi_.
Avec un axe par token, nous n'aurions rien gagné par rapport à de simples identifiants.

## Quand les directions prennent un sens

Changeons de méthode. Au lieu de réserver un axe à chaque token, donnons un sens aux axes : le premier dira à quel point un token évoque un **animal**, le deuxième un **meuble**, le troisième la **musique**.

![Cinq tokens placés selon trois axes, animal, meuble et musique : « chat » et « chien » pointent presque dans la même direction, « canapé » part vers l'axe meuble, « guitare » vers l'axe musique, et « piano » se place entre musique et meuble ; un tableau donne les trois nombres de chaque token](/assets/blog/from-tokens-to-vectors/directions_qui_ont_un_sens.svg)

Cette fois, il se passe quelque chose :

- _chat_ et _chien_ pointent presque dans la même direction : leur similarité est de 0,99 ;
- _chat_ et _canapé_ s'écartent nettement : 0,33 ;
- _piano_ est proche de _guitare_ (0,90), mais il garde aussi un lien avec _canapé_ (0,62), parce qu'un piano est un instrument qui trône dans un salon, et que généralement dans un salon se trouve également un canapé.

Trois nombres suffisent donc pour exprimer des nuances qu'un identifiant ne peut pas porter. <br>
C'est toute l'idée des embeddings : **des tokens au sens proche pointent dans des directions proches**.

> [!IMPORTANT]
> Ces axes ont été choisis pour que l'exemple soit lisible. Dans un vrai modèle, personne ne les choisit et ils n'ont pas de nom : en général, on ne peut pas dire « le 42ᵉ nombre mesure le côté animal ». Le sens se trouve dans les directions, qui mélangent un grand nombre d'axes à la fois.

## Et dans un vrai modèle ?

Tout cela serait une jolie théorie si on ne pouvait pas le vérifier. Or la table d'embeddings de GPT-2 est publique : 50 257 tokens, avec 768 nombres pour chacun dans sa plus petite version (donc **768 dimensions**).<br>
On peut donc en extraire quelques lignes et les comparer, avec des mots anglais, car GPT-2 a été entraîné presque uniquement sur des textes dans cette langue [^3].

![Similarités mesurées dans GPT-2 : Monday et Tuesday 0,89 ; couch et sofa 0,77 ; guitar et piano 0,67 ; cat et dog 0,55 ; cat et couch 0,34 ; cat et Tuesday 0,20 ; deux tokens pris au hasard obtiennent 0,27 en moyenne](/assets/blog/from-tokens-to-vectors/similarites_gpt2.svg)

Le chat est bien plus proche du chien que du canapé, et plus proche du canapé que du mardi.<br>
Mais ces vraies valeurs réservent deux surprises.

**Le zéro n'est pas là où on l'attend.** Dans GPT-2, deux tokens pris au hasard ont une similarité moyenne de 0,27, et non de 0. Les flèches penchent toutes un peu du même côté. Une similarité ne se lit donc pas dans l'absolu, mais en comparaison avec les autres, au sein d'un même modèle.

**Proche ne veut pas dire synonyme.** Le couple le plus proche n'est pas _couch_ et _sofa_, qui désignent le même objet, mais _Monday_ et _Tuesday_, qui désignent deux jours différents. Pour comprendre pourquoi, il faut regarder d'où viennent ces nombres.

## Personne ne place les flèches

Au départ, les nombres de la table sont tirés au hasard : les flèches partent dans tous les sens, et ne veulent rien dire.

Puis vient l'entraînement. Le modèle lit des textes et essaie de prédire la suite. À chaque erreur, ses poids sont très légèrement corrigés, et **les nombres de la table font partie de ces poids** [^4].

Prenons ces deux phrases :

- _Le chat dort sur le canapé._
- _Le chien dort sur le canapé._

Ce qui suit _chat_ peut souvent suivre _chien_ : l'un comme l'autre dort, mange, court ou réclame à sortir. Pour bien prédire la suite, le modèle a donc intérêt à les traiter de façon semblable, et les corrections tendent à rapprocher leurs flèches. Yoshua Bengio et ses collègues décrivaient déjà cette idée en 2003, avec un chat et un chien eux aussi [^5].

Voilà qui explique nos jours de la semaine. _La réunion est lundi_, _la réunion est mardi_ : les deux mots s'emploient presque partout de la même façon. Ce que la table capture, ce n'est pas une définition de dictionnaire, c'est **la façon dont les mots sont employés**. Même des contraires peuvent se retrouver proches : dans GPT-2, _hot_ (chaud) est plus proche de _cold_ (froid), à 0,57, que de _warm_ (tiède), à 0,52.

## Pourquoi des milliers de dimensions ?

Avec nos trois axes, nous avons su placer un chat, un canapé et une guitare. Mais où mettre _mardi_, _Paris_, _courir_, _hélas_ ou `const` ? Il faudrait aussi pouvoir dire qu'un mot est au pluriel, qu'il est familier, qu'il est en anglais… Trois dimensions n'y suffisent pas, et les modèles en utilisent beaucoup plus :

![Nombre de dimensions des vecteurs de cinq modèles : 768 pour le plus petit GPT-2 en 2019, 2 880 pour gpt-oss-120b en 2025, 5 120 pour Mistral Nemo en 2024, 7 168 pour DeepSeek-V3 en 2024 et 12 288 pour GPT-3 en 2020](/assets/blog/from-tokens-to-vectors/dimensions_des_modeles.svg)

Ces chiffres viennent de modèles dont la configuration est publique [^6].

**Plus de dimensions, c'est plus de place.** En trois dimensions, deux flèches tirées au hasard ont peu de chances d'être presque perpendiculaires : moins d'une sur dix, à 5 degrés près. Avec 768 dimensions, c'est le cas de 98 % d'entre elles [^7]. Un grand espace offre donc une foule de directions qui ne se gênent presque pas, et le modèle peut y ranger beaucoup de nuances distinctes. C'est ce qui lui permet de représenter plus de concepts qu'il n'a de dimensions, comme nous l'avons vu dans [Un neurone, plusieurs concepts](/posts/one-neuron-many-concepts).

**Mais chaque dimension se paie.** La table de DeepSeek-V3 compte 129 280 tokens de 7 168 nombres chacun, soit environ 927 millions de nombres, avant même le premier calcul. Et cette taille se répercute dans tout le modèle, puisque ces vecteurs en traversent toutes les couches.

Le nombre de dimensions est donc un compromis, fixé par les concepteurs du modèle avant l'entraînement. Plus n'est pas toujours mieux : gpt-oss-120b, sorti cinq ans après GPT-3, en a quatre fois moins.

## Une seule flèche par token

Il reste une limite, et elle est de taille : dans la table, chaque token n'a **qu'un seul vecteur**, quelle que soit la phrase où il se trouve.

Or _chat_ est un animal en français, mais en anglais _chat_ signifie discussion.<br>
Regardons ses voisins dans Qwen3-0.6B, un petit modèle multilingue.<br>
À côté de variantes comme _Chat_ ou _chats_, on y trouve _chatting_, _conversation_ et 聊天, « discuter » en chinois : c'est la conversation qui l'emporte, pas le félin. D'ailleurs, sa similarité avec l'anglais _cat_ n'est que de 0,09, pas plus que pour deux tokens pris au hasard [^8].

Et pourtant, écrivez _Le chat dort sur le canapé_, et un LLM comprendra très bien qu'il s'agit de l'animal. C'est que l'embedding n'est qu'un **point de départ**. En traversant les couches du modèle, ce vecteur se modifie au contact des autres mots de la phrase, et sa flèche change de direction.

Ces vecteurs internes, que le modèle construit lui-même et dont les nombres n'ont pas de signification évidente pour nous, sont ce qu'on appelle des **représentations latentes**, du latin _latens_, « caché » [^9]. Et l'espace dans lequel vivent toutes ces flèches s'appelle l'**espace latent**.

## Ce qu'il faut en retenir

Voici tout le trajet d'un message, de vos mots aux vecteurs, puis des vecteurs à la réponse que vous lisez :

![Le trajet complet en six étapes : vous écrivez « Le chat dort sur le canapé » au chatbot ; la phrase est découpée en tokens ; dans le LLM, chaque token devient un vecteur lu dans la table, puis ses couches modifient ce vecteur, et la flèche de « chat » change de direction ; de nouveaux tokens en sortent, que le chatbot vous affiche sous forme de mots, « Il a bien raison ! »](/assets/blog/from-tokens-to-vectors/trajet_complet_mots_vecteurs.svg)

Un embedding est une série de nombres associée à un token, que l'on peut voir comme une flèche dans un espace à plusieurs centaines ou milliers de dimensions. Sa direction porte le sens : des tokens employés de façon semblable pointent dans des directions proches.

Personne ne range ces flèches à la main. Elles partent du hasard, et c'est en apprenant à prédire la suite des textes que le modèle les met en ordre.

Mais cette table ne connaît que des tokens isolés, hors de toute phrase. Pour que _chat_ devienne le chat qui dort sur le canapé, il faut que les mots se regardent entre eux : c'est le rôle de l'attention, que je vous explique dans [Attention is all you need](/posts/attention-is-all-you-need).

[^1]: [Neural Networks for Machine Learning, cours 2c](https://www.cs.toronto.edu/~hinton/coursera/lecture2/lec2.pdf) : Hinton y écrit, « _To deal with hyper-planes in a 14-dimensional space, visualize a 3-D space and say “fourteen” to yourself very loudly. Everyone does it._ » (traduction libre). Un hyperplan est l'équivalent d'un plan dans un espace de plus de trois dimensions.

[^2]: C'est le cosinus de l'angle entre les deux vecteurs. On multiplie leurs nombres deux à deux, on additionne le tout, puis on divise par le produit de leurs longueurs. Pour _chat_ [0,9 ; 0,2 ; 0,1] et _chien_ [0,9 ; 0,1 ; 0,2], dans l'exemple de la section suivante, cela donne 0,85 ÷ 0,86, soit environ 0,99.

[^3]: Mesures faites sur les poids publiés de [GPT-2](https://huggingface.co/openai-community/gpt2), dans sa version à 768 dimensions. Chaque mot y est précédé d'une espace et tient en un seul token. La moyenne de 0,27 est calculée sur 20 000 paires de tokens tirées au hasard. La [publication de GPT-2](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf) (Radford et al., 2019) indique que les pages dans d'autres langues ont été volontairement retirées des textes d'entraînement ; quelques-unes y ont échappé.

[^4]: [Attention Is All You Need](https://arxiv.org/abs/1706.03762) : Vaswani et al. (2017), section 3.4, utilisent des embeddings appris (_learned embeddings_) pour convertir les tokens en vecteurs.

[^5]: [A Neural Probabilistic Language Model](https://www.jmlr.org/papers/volume3/bengio03a/bengio03a.pdf) : Bengio et al. (2003), section 1.1, associent à chaque mot un vecteur appris en même temps que le reste du modèle. Leur exemple : avoir lu _The cat is walking in the bedroom_ doit aider à juger probable _A dog was running in a room_. Dans leurs expériences, les vecteurs sont initialisés au hasard.

[^6]: Configurations publiées de [GPT-2](https://huggingface.co/openai-community/gpt2/blob/main/config.json), [gpt-oss-120b](https://huggingface.co/openai/gpt-oss-120b/blob/main/config.json), [Mistral Nemo](https://huggingface.co/mistralai/Mistral-Nemo-Instruct-2407/blob/main/config.json) et [DeepSeek-V3](https://huggingface.co/deepseek-ai/DeepSeek-V3/blob/main/config.json) ; pour GPT-3, table 2.1 de [Language Models are Few-Shot Learners](https://arxiv.org/abs/2005.14165) (Brown et al., 2020).

[^7]: Simulation sur 4 000 paires de vecteurs tirés au hasard : l'angle est compris entre 85 et 95 degrés pour environ 9 % des paires en 3 dimensions, 98 % en 768 dimensions, et toutes en 12 288 dimensions.

[^8]: Mesures faites sur les poids publiés de [Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B), avec les tokens _chat_ et _cat_ précédés d'une espace. Deux tokens pris au hasard y ont une similarité moyenne de 0,11.

[^9]: L'usage du terme varie. Au sens large, l'embedding lu dans la table est lui aussi une représentation latente, puisqu'il est appris ; au sens strict, on pense plutôt aux vecteurs calculés dans les couches, aussi appelés « états cachés » (_hidden states_). Le manuel [Deep Learning](https://www.deeplearningbook.org/contents/representation.html) (Goodfellow et al., 2016), chapitre 15, parle de représentations latentes apprises par un modèle ; [Eliciting Latent Predictions from Transformers with the Tuned Lens](https://arxiv.org/abs/2303.08112) (Belrose et al., 2023) montre comment les états cachés d'un LLM s'affinent couche après couche.
