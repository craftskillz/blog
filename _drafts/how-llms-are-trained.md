---
title: "Comment un LLM apprend"
excerpt: "Avant de répondre à vos questions, un LLM a passé le plus clair de son entraînement à deviner la suite de textes venus du web. Cette étape coûte une fortune, et on l'appelle pourtant « pré-entraînement ». Le modèle qui en sort a un drôle de défaut : il ne sait pas encore répondre."
coverImage: "/assets/blog/how-llms-are-trained/cover.jpg"
date: "2026-12-31T00:13:15.000Z"
author:
  picture: "/assets/blog/authors/yma_logo.png"
ogImage:
  url: "/assets/blog/how-llms-are-trained/cover.jpg"
---

Dans [Faire tenir un LLM sur son ordinateur](/posts/shrinking-an-llm), nous avons vu qu'un modèle se résume à des milliards de nombres, ses poids, ajustés pendant l'entraînement.<br>
Mais comment les ajuste-t-on ?

La première s'appelle le **pré-entraînement**.<br>
On dirait un échauffement, une formalité avant les choses sérieuses. C'est pourtant elle qui coûte une fortune !

La seconde s'appelle le **fine-tuning**, le « réglage fin », on dirait une retouche.<br>
Je pensais d'ailleurs que la première faisait tout, et voilà que la seconde se révèle indispensable pour que le modèle fonctionne bien.

Alors, que fait vraiment chacune des deux ?

## Un modèle qui ne répond pas aux questions

Le plus simple est de regarder un modèle entre les deux phases.<br>
Les éditeurs publient parfois cette version brute, juste après le pré-entraînement.<br>
C'est le cas de Qwen3-0.6B, un petit modèle d'Alibaba.

Posons la même question au modèle brut et au modèle fini [^1] :

![À la question « Où se trouve la tour Eiffel ? », le modèle brut continue avec d'autres questions, « Quelle est sa hauteur ? Quelle est la distance entre la tour Eiffel et… », alors que le modèle fini répond « La tour Eiffel se trouve à Paris, France. »](/assets/blog/how-llms-are-trained/modele_brut_modele_fini.svg)

Le modèle brut n'est pas en panne et pourtant demandez-lui _Comment faire cuire des pâtes ?_ et il enchaîne avec _Quelle est la meilleure façon de cuire les pâtes ?_, puis _Quelle est la meilleure pâte pour cuire les pâtes ?_

Il fait ce qu'il a appris à faire : **continuer un texte**.<br>
Or sur le web, une question est souvent suivie d'une autre question, dans un quiz ou une foire aux questions.<br>
Sa suite est donc plausible mais elle ne nous sert simplement à rien.

Voilà toute la différence : le pré-entraînement apprend au modèle à continuer un texte, le fine-tuning lui apprend à **répondre**.

## Lire le web, mais pas n'importe quoi

Pour apprendre à continuer des textes, il faut des textes, et beaucoup de textes !<br>
Llama 3, le grand modèle de Meta sorti en 2024, a été pré-entraîné sur 15 600 milliards de tokens [^2].<br>
À raison de cinq tokens par seconde, sans jamais dormir, il vous faudrait près de **100 000 ans** pour les lire.

Une grande partie de ces textes vient du web.<br>
Mais le web brut est plein de menus, de messages d'erreur, de publicités et de pages copiées les unes sur les autres.<br>
Il faut donc trier, et le tri est sévère.

Des chercheurs ont publié le détail du leur, pour un jeu de données nommé DCLM [^3] :

![Sur 250 carrés représentant 240 000 milliards de tokens récupérés sur le web, quatre seulement sont colorés : les 3 800 milliards de tokens gardés, soit 1,6 %](/assets/blog/how-llms-are-trained/tri_du_web.svg)

Pour trier, personne ne relit ces pages une par une : il y en a bien trop.<br>
**Les humains décident des règles, les ordinateurs les appliquent.**

Des programmes retirent d'abord les pages inutilisables, puis les doublons.<br>
Un autre donne ensuite une note à chaque page restante, et seuls les 10 % les mieux notés sont conservés.<br>
Ce correcteur n'est pas un LLM, mais un petit programme proche d'un filtre anti-spam.<br>
Il a appris son métier en comparant les mots de 200 000 pages prises au hasard à ceux de 200 000 textes de référence.

Les chercheurs ont aussi essayé avec un LLM : c'était plus coûteux, et moins bon !

Et comment savoir qu'un tri est meilleur qu'un autre ?<br>
En entraînant de petits modèles sur chaque version, puis en comparant leurs résultats.

Même automatique, ce tri n'a donc rien de neutre : il **dépend** des **textes** que des humains ont pris pour **référence**.<br>
Ici dans notre exemple, ce sont en partie des explications pour débutants, tirées d'un forum.<br>
Avec des articles scientifiques, le programme aurait gardé d'autres pages.

Mais ce tri ne règle pas tout non plus.<br>
En effet, le modèle apprend aussi les **biais** présents dans ce qu'il lit, et les auteurs de DCLM en retrouvent dans le leur, comme dans les modèles comparables.

## Deviner la suite, encore et encore

Maintenant que les textes sont prêts, que fait-on avec ?<br>
Toujours le même exercice : cacher la suite, demander au modèle de la deviner, puis lui montrer la vraie.<br>
Là encore, tout est automatique.<br>
Pas besoin d'un humain pour corriger : **la bonne réponse est déjà dans le texte**.

Mais à quoi sert de deviner, si c'est pour se tromper ?<br>
À apprendre de ses erreurs !<br>
Tout ce qu'un modèle sait tient dans ses poids : pour lui, **apprendre, c'est modifier ses poids**, et chaque erreur indique dans quel sens le faire.

Au départ, les poids du modèle sont tirés au hasard, et ses réponses aussi.<br>
Puis, à chaque erreur, un algorithme, la **rétropropagation**, part de la réponse et remonte tout le modèle pour calculer dans quel sens modifier chaque poids.<br>
Tous bougent alors très légèrement, et le bon token devient un peu plus probable.

Prenons un exemple avec notre modèle brut et la phrase _Le chat dort sur le canapé du salon._<br>
On lui montre seulement le début, _Le chat dort_, et il donne une probabilité à chaque suite possible. Puis on le corrige, et on recommence [^4] :

![Trois étapes pour compléter « Le chat dort ». 1 : le modèle devine, « dans » à 8,5 %, « en » à 5,4 % et « sur » à 2,9 % seulement. 2 : on le corrige trois fois, la vraie suite était « sur » et ses poids bougent. 3 : il devine à nouveau, « sur » passe en tête avec 73 %, devant « dans » à 11,6 % et « en » à 0,7 %](/assets/blog/how-llms-are-trained/deviner_corriger.svg)

Pourtant, _dans_, _en_ et _sur_ étaient tous corrects : un chat peut dormir dans un panier, en boule ou sur un canapé.<br>
Le modèle n'avait pas vraiment tort mais il n'avait simplement pas deviné le mot de cette phrase-là.

Alors pourquoi le corriger ?<br>
Parce qu'il lira des **milliards** d'autres phrases.<br>
L'une le poussera vers _sur_, une autre vers _dans_, une autre vers _en_.<br>
À la longue, ses probabilités se rapprochent de la fréquence réelle de chaque suite : c'est de la **statistique**.

Personne ne lui a expliqué où dorment les chats, ses poids ont bougé, voilà tout.

## Deviner, est-ce apprendre ?

Imaginez un élève à qui l'on donne des milliards d'additions à compléter. Il ne peut pas toutes les retenir par cœur.<br>
Mais s'il comprend comment on additionne, cette seule règle lui suffit, même pour celles qu'il n'a jamais vues.<br>
C'est ce qu'on appelle la **généralisation**.

Des chercheurs l'ont observée sur un tout petit modèle, avec des additions de nombres de 0 à 112.<br>
Ils ne lui en ont montré que 30 %, et il a fini par réussir aussi toutes les autres.<br>
Il avait d'abord appris les réponses par cœur.<br>
Puis il a bricolé une règle à lui : placer les nombres sur un cercle, et avancer de l'un à l'autre [^5].

![Par cœur, le modèle ne réussit que les calculs qu'il a vus : il connaît 3 + 4 = 7, mais ne sait pas faire 20 + 30. Avec sa règle, il part de 20 sur un cercle de nombres, avance de 30 et arrive à 50 : il réussit tous les calculs de l'exercice, même jamais vus](/assets/blog/how-llms-are-trained/par_coeur_puis_regle.svg)

Sa règle a ses limites : elle ne vaut que pour les nombres de l'exercice, et 245 + 120 lui reste impossible. Mais elle fonctionne là où il n'avait rien vu.<br>
Comment a-t-il fait, et comment a-t-on pu le voir ? Nous en parlerons dans un prochain article.

Et un LLM ? Lui non plus ne peut pas tout apprendre par cœur : il lit bien plus de textes que ses poids ne peuvent en retenir mot pour mot.<br>
Il est trop gros pour qu'on ait décodé toutes ses règles, mais on peut en voir les effets.<br>
Voici ce que devine notre modèle brut :

![Après « Le chat de mes voisins », le modèle donne 20 % à « est » et 0,2 % à « sont ». Après « Les chats de mon voisin », il donne 21 % à « sont » et 0,2 % à « est » : il accorde le verbe avec « chat », pas avec « voisin »](/assets/blog/how-llms-are-trained/accorder_le_verbe.svg)

Le mot juste avant le verbe est un piège, et il ne tombe pas dedans : il accorde avec _chat_, pas avec _voisins_.<br>
Personne ne lui a enseigné cette règle. Il l'a retenue parce qu'elle l'aide à deviner la suite.

Il a aussi retenu des faits : après _La capitale de la France est_, il propose d'abord _Paris_.<br>
Pour le raisonnement, c'est une autre histoire. Si _Paul est plus petit que Marc_, le plus petit des deux est, selon lui, _Marc_ [^6] !

Tout cela finit dans ses **poids** : ceux des neurones, mais aussi ceux de l'attention et de la table des vecteurs.

## Pourquoi cela coûte une fortune

Notre phrase ne contient pas un seul exercice, mais un par token : deviner la suite de _Le_, puis de _Le chat_, puis de _Le chat dort_, et ainsi de suite.<br>
Et le modèle les fait **tous en même temps**.

C'est ce qu'a changé le Transformer, l'architecture dont je parle dans [Attention is all you need](/posts/attention-is-all-you-need).<br>
Avant lui, les réseaux récurrents lisaient un texte mot après mot, et chaque étape devait attendre la précédente [^7].<br>
Le Transformer ne fait pas forcément moins de calculs, mais il peut les faire **en parallèle**.<br>
Et le calcul en parallèle, c'est la spécialité des GPU.

> [!INFO]
> Cela ne vaut que pour **l'entraînement**, où la suite du texte est déjà connue.<br>
> Quand le modèle vous répond, il doit l'inventer, et il avance bien un token après l'autre.

Un seul GPU n'y suffirait pas pour autant.<br>
On en réunit donc des milliers, et on se partage les textes [^8] :

![Trois GPU portent le même modèle et lisent chacun des textes différents ; leurs corrections sont réunies en une moyenne, appliquée partout pour que tous gardent les mêmes poids, puis on recommence avec d'autres textes](/assets/blog/how-llms-are-trained/repartir_entre_gpu.svg)

Pour son plus grand modèle, Meta en a utilisé jusqu'à 16 000 à la fois [^2].<br>
**Mon ordinateur portable**, lui, mettrait près de **80 000 ans** à faire les mêmes calculs, si toutefois le modèle tenait dans sa mémoire [^9].

Voilà pourquoi il faut des centres de données entiers : les GPU doivent mettre leurs corrections en commun à chaque étape, donc être reliés par un réseau très rapide, alimentés et refroidis.

À ce prix, mieux vaut ne pas se tromper de taille.<br>
En 2022, des chercheurs de DeepMind ont montré que beaucoup de grands modèles étaient trop gros pour ce qu'on leur avait donné à lire. Avec le même budget de calcul, leur modèle Chinchilla, quatre fois plus petit que le précédent mais nourri de quatre fois plus de textes, faisait mieux [^10].

Et le fine-tuning, à côté ?<br>
Pour InstructGPT, l'ancêtre de ChatGPT, OpenAI a publié ses chiffres : le pré-entraînement représente environ **98 % du calcul** [^11].

Drôle de « pré » Finalement !

Reste à comprendre comment les 2 % restants peuvent tout changer.

## Apprendre à répondre

<# en-attente: section à rédiger à partir du draft que l'auteur enverra après sa formation, complété par ces notes. Notes : des humains écrivent de bonnes réponses, le modèle s'entraîne à les continuer ; même exercice que le pré-entraînement, seuls les textes changent. Idée validée : montrer les balises que le chatbot ajoute autour de la question (<|im_start|>user … <|im_start|>assistant pour Qwen3) ; le modèle fini continue toujours un texte, mais il a appris qu'après « assistant » vient une réponse. Autres idées : la quantité de textes, sans commune mesure avec les 300 milliards de tokens du pré-entraînement de GPT-3 ; le petit modèle fini répond avec aplomb mais se trompe souvent (capitale de l'Italie : Rimini), il a appris la forme d'une réponse, pas la vérité ; une image, courte section. InstructGPT : environ 13 000 prompts, une équipe d'environ 40 personnes. Source : arxiv.org/abs/2203.02155 #>

## Apprendre ce que les gens préfèrent

<# en-attente: section à rédiger à partir du draft que l'auteur enverra après sa formation, complété par ces notes. Notes : des humains classent plusieurs réponses, un second modèle apprend à noter comme eux, le LLM est ajusté pour obtenir de bonnes notes (RLHF). InstructGPT à 1,3 milliard de poids préféré à GPT-3 et ses 175 milliards. Nuance : la part de cette phase augmente, plus de 10 % du coût du pré-entraînement pour DeepSeek-V3.2 (arxiv.org/abs/2512.02556). Vocabulaire : on parle aussi de post-training #>

## Ce qu'il faut en retenir

<# en-attente: à écrire avec les deux sections précédentes. Revenir sur la surprise de l'introduction : les noms « pré-entraînement » et « fine-tuning ». Idée : le pré-entraînement donne les connaissances, le fine-tuning apprend à s'en servir pour répondre #>

[^1]: Réponses obtenues avec [Qwen3-0.6B-Base](https://huggingface.co/Qwen/Qwen3-0.6B-Base) et [Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B), sans le mode raisonnement, en prenant à chaque fois le token le plus probable. Avec une part de hasard, le modèle brut propose d'autres suites, parfois un questionnaire à choix multiples. Et à la question _What is the capital of France?_, posée en anglais, il répond correctement. Savoir continuer un texte suffit donc parfois pour répondre, mais on ne peut pas compter dessus. Le modèle fini, lui, répond toujours, mais il est si petit qu'il se trompe souvent : pour lui, la capitale de l'Italie est Rimini.

[^2]: [The Llama 3 Herd of Models](https://arxiv.org/abs/2407.21783) : Meta (2024) décrit l'entraînement de son modèle à 405 milliards de poids. Les 100 000 ans sont un calcul de ma part.

[^3]: [DataComp-LM](https://arxiv.org/abs/2406.11794) : Li et al. (2024) partent des pages collectées par Common Crawl, une archive publique du web. Le forum est _Explain Like I'm Five_ (« explique-moi comme si j'avais cinq ans »), sur Reddit ; ses messages les mieux notés servent d'exemples, avec un jeu de questions et réponses. Le programme qui note les pages est un classifieur fastText, qui s'appuie sur les mots et les paires de mots. La part gardée varie d'un jeu de données à l'autre.

[^4]: Mesures faites sur Qwen3-0.6B-Base, avec trois pas de descente de gradient (taux d'apprentissage de 0,0001) sur cette seule phrase. Ces corrections sont volontairement trop fortes, pour que l'effet se voie : le modèle apprend la phrase presque par cœur. Il est aussi minuscule, avec 0,6 milliard de poids contre 405 pour le plus grand Llama 3 : l'expérience montre le principe, pas l'échelle. La rétropropagation calcule le sens de chaque correction, et la descente de gradient l'applique. J'en parle aussi dans [Un neurone, plusieurs concepts](/posts/one-neuron-many-concepts).

[^5]: [Progress measures for grokking via mechanistic interpretability](https://arxiv.org/abs/2301.05217) : Nanda et al. (2023) étudient un Transformer d'une seule couche. Le modèle ne connaît que 113 nombres, un choix des chercheurs, et l'exercice veut qu'après 112 on reparte de zéro, comme sur un cadran : 12 + 5 donne bien 17, mais 100 + 20 donne 7. Cela fait 12 769 calculs possibles. Le passage tardif du par cœur à la règle s'appelle le _grokking_. Rien ne garantit qu'un grand LLM apprenne tout de cette façon.

[^6]: Mesures faites sur Qwen3-0.6B-Base, un très petit modèle ; les plus grands raisonnent bien mieux. Un modèle retient aussi certains passages par cœur : dans [Quantifying Memorization Across Neural Language Models](https://arxiv.org/abs/2202.07646), Carlini et al. (2022) montrent que c'est d'autant plus fréquent que le modèle est gros et que le passage revient souvent dans les textes d'entraînement. Jusqu'où va sa « compréhension » reste débattu.

[^7]: [Attention Is All You Need](https://arxiv.org/abs/1706.03762) : Vaswani et al. (2017) expliquent que la lecture étape par étape des réseaux récurrents empêche de paralléliser le traitement d'un même texte.

[^8]: C'est le parallélisme de données. Dans sa forme simple, chaque GPU garde une copie complète du modèle, ce qui devient impossible quand le modèle est trop gros. [ZeRO](https://arxiv.org/abs/1910.02054), de Rajbhandari et al. (2019), répartit donc aussi entre les GPU ce qui était copié partout.

[^9]: Meta annonce 3,8 × 10²⁵ opérations pour ce pré-entraînement. J'ai mesuré environ 15 000 milliards d'opérations par seconde sur un MacBook Pro M5, en multipliant de grandes matrices en BF16. C'est une estimation optimiste : un vrai entraînement n'atteint jamais cette vitesse en continu.

[^10]: [Training Compute-Optimal Large Language Models](https://arxiv.org/abs/2203.15556) : Hoffmann et al. (2022) comparent Chinchilla, 70 milliards de poids et 1 400 milliards de tokens, à Gopher, 280 milliards de poids et 300 milliards de tokens environ. Leur règle : à chaque doublement de la taille du modèle, doubler aussi la quantité de textes.

[^11]: [Training language models to follow instructions with human feedback](https://arxiv.org/abs/2203.02155) : Ouyang et al. (2022) donnent 3 640 pétaflops/s-jours pour le pré-entraînement de GPT-3, contre 4,9 et 60 pour les deux étapes suivantes, dans la version à 175 milliards de poids. Ce calcul ne compte ni les essais, ni le travail des personnes qui ont écrit et classé les réponses.
