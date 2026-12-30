---
title: "Faire tenir un LLM sur son ordinateur"
excerpt: "Un LLM de 65 Go ne tient pas sur votre ordinateur. Le même, en 20 Go, oui. Il n'a pourtant perdu aucun de ses 32 milliards de poids. Que lui a-t-on retiré, et comment fait-il pour répondre presque aussi bien ?"
coverImage: "/assets/blog/shrinking-an-llm/cover.jpg"
date: "2026-12-26T10:00:00.000Z"
author:
  picture: "/assets/blog/authors/yma_logo.png"
ogImage:
  url: "/assets/blog/shrinking-an-llm/cover.jpg"
video:
  url: "https://youtu.be/MDJJ8iViCek"
  thumbnail: "/assets/blog/shrinking-an-llm/video.jpg"
---

Vous utilisez sans doute un LLM tous les jours, et il tourne sur les machines de quelqu'un d'autre. <br>
Pourtant, certains modèles se téléchargent librement. Sur votre propre ordinateur, vos données ne sortent pas de chez vous, il n'y a pas de facture au token, et cela marche même sans connexion.

Alors essayons.<br>
Qwen3-32B, un modèle ouvert d'Alibaba, pèse 65,5 Go.<br>
Avec un ordinateur de 32 Go de mémoire, c'est perdu d'avance !

Mais juste à côté, le même modèle est proposé dans une version de 19,8 Go [^1].<br>
Celle-là tient, et il reste même de la place.

![La taille de Qwen3-32B selon le nombre de bits par poids : 131 Go en 32 bits, 65,5 Go en 16 bits, 34,8 Go en 8 bits et 19,8 Go en 4 bits ; seule la version en 4 bits passe sous la ligne des 32 Go de mémoire d'un ordinateur](/assets/blog/shrinking-an-llm/tailles_qwen3_32b.svg)

Même modèle, même nombre de poids, plus de trois fois plus léger.<br>
Mais où sont passés les 46 Go manquants ?

## Un LLM pèse le poids de ses nombres

Dans [Attention is all you need](/posts/attention-is-all-you-need), nous avons vu un modèle transformer des vecteurs, couche après couche.<br>
Il le fait à l'aide de ses **poids**, des nombres ajustés pendant l'entraînement.<br>
Le fichier que l'on télécharge ne contient presque que cela.

Qwen3-32B en compte 32,8 milliards, sa taille se calcule donc ainsi : le nombre de poids, multiplié par la place que prend chacun.

| Place par poids | Pour 1 milliard de poids | Pour Qwen3-32B |
| --- | --- | --- |
| 32 bits, soit 4 octets | 4 Go | 131 Go |
| 16 bits, soit 2 octets | 2 Go | 65,5 Go |
| 8 bits, soit 1 octet | 1 Go | 32,8 Go |
| 4 bits, soit un demi-octet | 0,5 Go | 16,4 Go |

Les fichiers réels en 8 et 4 bits sont un peu plus gros que ce calcul, et nous verrons pourquoi.

Ce qu'il faut comprendre, c'est que pour alléger un modèle sans lui retirer de poids (les fameux milliards de paramètres), on doit écrire chaque nombre avec moins de bits.<br>
C'est le principe de la **quantization**.

Mais comme disent les Anglais, *there is no such thing as a free lunch* : rien n'est jamais gratuit.<br>
Alors, que perd-on en route ?

## Comment écrire un nombre avec 32 bits ?

Prenons un nombre que tout le monde connaît, π, ou plutôt ses premières décimales : 3,141592.

Le format de départ s'appelle **FP32**, pour *floating point*, « virgule flottante », sur 32 bits. Son principe est celui de la notation scientifique.<br>
Au lieu d'écrire 31 400, on peut écrire 3,14 × 10⁴ : d'un côté les chiffres, de l'autre l'ordre de grandeur. L'ordinateur fait pareil, mais avec des puissances de 2.

![Les 32 bits de 3,141592 en FP32, en trois morceaux : le signe, 1 bit à 0, donne (−1)⁰, soit +1 ; l'exposant, 8 bits qui valent 128, donne 128 − 127 = 1, donc 2¹, soit 2 ; la mantisse, 23 bits qui valent 4 788 184, donne 1 + 4 788 184 ÷ 2²³, soit 1,570796 ; et 1 × 2 × 1,570796 = 3,141592, dont la valeur exacte est 3,1415920257568359375](/assets/blog/shrinking-an-llm/anatomie_fp32.svg)

Les 32 bits se partagent en trois morceaux. Décodons-les un par un.

### Le signe : plus ou moins

Un seul bit suffit : 0 pour un nombre positif, 1 pour un nombre négatif.<br>
On peut le voir comme une puissance de −1 : (−1)⁰ = 1, et (−1)¹ = −1. Ici le bit vaut 0, notre nombre est donc positif.

### L'exposant : l'ordre de grandeur

L'**exposant** dit par quelle puissance de 2 multiplier. S'il est positif, on obtient de grands nombres : 2³ = 8. S'il est négatif, de petits nombres : 2⁻³ = 0,125.

Il faut donc pouvoir enregistrer 3, mais aussi −3. Or 8 bits ne donnent que des entiers de 0 à 255, sans signe moins.<br>
L'astuce est de tout décaler : on **ajoute 127** avant d'enregistrer, et on **retire 127** à la lecture [^2].

| Exposant voulu | Ce qu'on enregistre | En bits |
| --- | --- | --- |
| −3 | −3 + 127 = 124 | `01111100` |
| 0 | 0 + 127 = 127 | `01111111` |
| 1 | 1 + 127 = 128 | `10000000` |

Pourquoi 127 ? Parce que c'est le milieu : il reste à peu près autant de place pour les exposants négatifs que pour les positifs.<br>
Dans notre exemple, on lit `10000000`, soit 128. L'exposant est donc 128 − 127 = 1, et on multipliera par 2¹, c'est-à-dire par 2.

### La mantisse : les chiffres du nombre

La **mantisse** contient ce qui se trouve après la virgule.

En décimal, 0,57 s'écrit avec deux chiffres après la virgule, et vaut 57 ÷ 10². En binaire, c'est pareil avec des puissances de 2 : la mantisse a 23 bits après la virgule, on lit donc ces bits comme un entier ordinaire, puis on divise par 2²³.<br>
Les nôtres donnent 4 788 184, et 4 788 184 ÷ 2²³ = 0,570796.

Et ce qui se trouve avant la virgule ? C'est toujours un 1.<br>
En notation scientifique, on garde un seul chiffre devant la virgule, et il n'est jamais nul.<br>
En décimal, il va de 1 à 9, en binaire, il n'y a que des 0 et des 1 : ce ne peut être qu'un 1.<br>
Inutile de l'enregistrer, puisqu'on le connaît d'avance !<br>
On **gagne ainsi un bit**, et on rajoute ce 1 à la lecture [^3] : 1 + 0,570796 = 1,570796.

### On rassemble

Il ne reste qu'à multiplier les trois morceaux : 1 × 2 × 1,570796 = 3,141592. Nous avons retrouvé notre nombre.

Ou presque ! La valeur exacte de ces 32 bits est 3,1415920257568359375.<br>
Même en FP32, un nombre est déjà un arrondi, simplement très fin [^4].

**Si vous ne deviez retenir qu'une chose : l'exposant donne la portée, la mantisse donne la finesse.<br>
 C'est là que tout va se jouer.**

## Couper en deux, mais pas n'importe où

Pour passer à 16 bits, il faut en abandonner la moitié. Lesquels ?

Le format **BF16** répond simplement : on garde tout l'exposant, et on coupe dans la mantisse, qui passe de 23 bits à 7 [^5].

![Le passage de FP32 à BF16 : le signe, les 8 bits d'exposant et les 7 premiers bits de la mantisse sont conservés, les 16 derniers bits sont abandonnés ; 3,1415920257568359375 devient 3,140625](/assets/blog/shrinking-an-llm/fp32_vers_bf16.svg)

Notre 3,141592 devient 3,140625. Le résultat surprend : on s'attendrait à un arrondi comme 3,14 ou 3,1416. <br>
Mais l'ordinateur arrondit des bits, pas des décimales.<br>
Avec 7 bits de mantisse, les nombres disponibles sont espacés comme les graduations d'une règle, et 3,1416 tombe entre deux graduations.

![Une règle graduée avec les seuls nombres que BF16 connaît autour de 3,14 : 3,125, puis 3,140625, puis 3,15625 ; 3,141592 tombe juste après 3,140625, la graduation la plus proche](/assets/blog/shrinking-an-llm/regle_graduee_bf16.svg)

Et ne vous fiez pas aux six décimales de 3,140625 : seules les deux premières sont justes. BF16 ne garde que deux à trois chiffres significatifs.

Pour un calcul de trajectoire, ce serait inquiétant.<br>
Pour un LLM, c'est devenu courant : les 65,5 Go de Qwen3-32B sont déjà en BF16.

Aujourd'hui, on n'utilise **presque plus FP32** pour **stocker** les **poids** des grands modèles.<br>
Il reste réservé à quelques calculs où les **imprécisions s'accumulent**. C'est le cas des longues additions, où des milliers de petits arrondis finiraient par compter. C'est aussi le cas de l'entraînement : on y ajoute sans cesse aux poids des corrections minuscules, qu'un format trop grossier effacerait.<br>
En BF16, 1 + 0,001 donne toujours 1 [^6].

## Descendre à 8, puis à 4 bits

Avec 8 bits, on ne peut plus écrire que 256 valeurs différentes, et 16 seulement avec 4 bits. Il ne reste presque plus de place pour un exposant et une mantisse. On change donc de méthode, et on passe à des **entiers** : INT8 sur 8 bits, INT4 sur 4 bits.

Arrondi à l'entier, notre nombre perd toutes ses décimales :

| Format | Place | 3,141592 devient |
| --- | --- | --- |
| FP32 | 32 bits | 3,1415920257568359375 |
| FP16, l'autre format sur 16 bits | 16 bits | 3,140625 |
| BF16 | 16 bits | 3,140625 |
| INT8, sans échelle | 8 bits | 3 |

Passer de 3,14 à 3, c'est déjà rude. Mais les poids d'un LLM sont le plus souvent très proches de 0 : arrondis ainsi, 0,052 et −0,115 deviendraient tous les deux 0, et il ne resterait presque rien du modèle.

On ajoute donc une **échelle** : un nombre, noté à part, qui étire les poids avant l'arrondi, et permet de revenir aux valeurs de départ ensuite.

Prenons le token *chat*, déjà croisé dans les articles précédents. Voici les premiers nombres de son vecteur dans GPT-2, un modèle publié en FP32 :

![Huit nombres du token « chat » : 0,052, −0,115, 0,185, −0,123, 0,038, 0,057, −0,314 et −0,170 ; divisés par 0,0449 et arrondis, ils deviennent 1, −3, 4, −3, 1, 1, −7 et −4 ; multipliés par 0,0449, ils redonnent des valeurs proches, comme 0,045 au lieu de 0,052](/assets/blog/shrinking-an-llm/quantization_int4.svg)

Le plus grand, 0,314, doit devenir 7, le plus grand entier que l'on s'autorise ici avec 4 bits.<br>
L'échelle vaut donc 0,314 ÷ 7, soit 0,0449.<br>
On divise tous les autres par cette échelle, puis on arrondit.

À la relecture, on retrouve presque les nombres de départ.<br>
Presque, car 0,038, 0,052 et 0,057 sont tous les trois devenus 0,045.<br>
Ce qui les distinguait est **définitivement perdu**.

Pour limiter les dégâts, on ne prend pas une seule échelle pour tout le modèle, mais une par petit groupe de poids, 32 par exemple [^7].<br>
Ces échelles prennent de la place, et les outils gardent aussi plus de bits pour certains poids sensibles. Voilà pourquoi notre fichier « 4 bits » pèse 19,8 Go, et non 16,4.

## Et le modèle s'en remet ?

Le mieux est de mesurer.<br>
J'ai fait arrondir les poids de GPT-2, puis comparer ses réponses à celles de l'original [^8].<br>
D'abord sur une phrase, *The cat is sleeping on the…*, puis sur un long extrait d'*Alice au pays des merveilles*, en regardant combien de fois la version allégée place le même token en tête.

| Poids | *floor* (« sol ») | Même premier choix que l'original |
| --- | --- | --- |
| FP32, l'original (eh oui, GPT-2 était en FP32 !) | 18 % | |
| BF16 | 20 % | 95 % |
| 8 bits | 23 % | 92 % |
| 4 bits, sauf la table des embeddings | 16 % | 78 % |
| 4 bits partout | moins de 4 % | 30 % |

En 16 et en 8 bits, le modèle change à peine.<br>
En 4 bits, il s'écarte davantage, mais le chat dort toujours par terre. <br>
La dernière ligne est la plus instructive : en arrondissant aussi la table des embeddings, le modèle s'effondre.<br>
Tous les poids ne supportent pas le même traitement, et bien **quantizer**, c'est **savoir lesquels ménager**.

GPT-2 est d'ailleurs un cas difficile, avec ses 124 millions de poids et ma méthode rudimentaire.<br>
Des chercheurs ont observé que **les grands modèles supportent généralement mieux la quantization que les petits**, et qu'avec une méthode plus soignée, un modèle de 175 milliards de poids passe à 4 bits presque sans perte [^9]. <br>
Ça tombe bien : ce sont justement eux que l'on a besoin d'alléger.

Pourquoi un modèle est-il si tolérant ?<br>
L'intuition est la suivante : aucun poids ne décide seul.<br>
Chaque résultat additionne des centaines ou des milliers de produits, et les petites erreurs, tantôt vers le haut, tantôt vers le bas, se compensent en partie.

## Choisir sa version

La plupart des modèles ouverts se téléchargent sur Hugging Face, mais leurs versions quantizées sont faciles à manquer : elles sont souvent publiées à part, par l'éditeur ou par d'autres utilisateurs.<br>
Pour les trouver, ouvrez la page du modèle d'origine, repérez l'encadré *Model tree*, puis cliquez sur *Quantizations*.<br>
Pour <a href="https://huggingface.co/Qwen/Qwen3-32B" target="_blank">Qwen3-32B</a>, il y en a plus de 200 fin 2026 !

> [!WARNING]
> N'importe qui peut publier une version quantizée, y compris une version piégée. Préférez celle de l'éditeur du modèle, ou à défaut celle d'un compte reconnu, et choisissez un fichier GGUF ou safetensors : contrairement à d'autres formats, ils ne sont pas conçus pour exécuter du code [^10].

Vous savez maintenant lire les noms étranges des fichiers à télécharger.<br>
Dans `Qwen3-32B-Q4_K_M.gguf`, `32B` annonce 32 milliards de poids (*billion*, en anglais), et `Q4` une quantization à 4 bits environ.<br>
Le reste désigne la variante de la méthode.

> [!TIP]
> Pour savoir si un modèle tient sur votre machine, multipliez ses milliards de poids par 0,6 : vous obtenez à peu près sa taille en Go dans une version `Q4_K_M`. Gardez ensuite quelques Go de marge pour le système et pour la conversation elle-même, qui occupe aussi de la mémoire.

Si vous avez de la place pour du 8 bits, prenez-le : vous serez plus près de l'original.<br>
Sinon, le 4 bits est un bon compromis.<br>
Une étude portant sur de nombreux modèles conclut même qu'à taille de fichier égale, mieux vaut presque toujours un grand modèle en 4 bits qu'un modèle deux fois plus petit en 8 bits.<br>
En dessous de 4 bits, l'avantage s'inverse [^11].

## Ce qu'il faut en retenir

Un LLM est une immense collection de nombres, et sa taille dépend autant de leur quantité que de la place accordée à chacun.

La **quantization** ne retire aucun poids : elle les écrit tous avec moins de précision.<br>
BF16 raccourcit la mantisse et garde l'ordre de grandeur.<br>
En 8 ou 4 bits, on passe à de petits entiers, accompagnés d'une échelle.

L'arrondi est définitif, mais un LLM ne tient pas à la sixième décimale de ses poids.<br>
C'est grâce à cette tolérance qu'un modèle de 32 milliards de poids peut quitter son centre de données et s'installer sur votre bureau.

Et sur votre ordinateur, avec sa mémoire à lui, quel est le plus grand modèle que vous pourriez faire tourner ?

[^1]: Tailles des fichiers publiés pour [Qwen3-32B](https://huggingface.co/Qwen/Qwen3-32B/tree/main), en BF16, et pour ses [versions quantizées](https://huggingface.co/Qwen/Qwen3-32B-GGUF/tree/main) : 34,8 Go en `Q8_0` et 19,8 Go en `Q4_K_M`. La taille en 32 bits est calculée.

[^2]: [What Every Computer Scientist Should Know About Floating-Point Arithmetic](https://docs.oracle.com/cd/E19957-01/806-3568/ncg_goldberg.html) : Goldberg (1991) décrit ce décalage, appelé « biais » (_bias_). Les valeurs 0 et 255 sont réservées à des cas particuliers, comme zéro et l'infini : les exposants vont donc de −126 à 127.

[^3]: [Goldberg](https://docs.oracle.com/cd/E19957-01/806-3568/ncg_goldberg.html) l'appelle le « bit caché » (_hidden bit_). Seule exception : zéro et les nombres les plus minuscules, signalés par un exposant enregistré à 0, n'ont pas ce 1. Dans la machine, personne ne fait vraiment la division par 2²³ : la place de la virgule est fixée d'avance, et les circuits calculent directement sur les bits.

[^4]: C'est la valeur de 3,141592, pas celle de π. Le nombre FP32 le plus proche de π lui-même est 3,1415927410125732421875 : ses trois derniers bits sont `011` au lieu de `000`.

[^5]: [A Study of BFLOAT16 for Deep Learning Training](https://arxiv.org/abs/1905.12322) : Kalamkar et al. (2019) soulignent que BF16 couvre la même étendue de valeurs que FP32, et obtiennent les mêmes résultats d'entraînement sur des modèles variés. La conversion arrondit en général au plus proche ; pour notre nombre, cela revient à couper.

[^6]: [Mixed Precision Training](https://arxiv.org/abs/1710.03740) : Micikevicius et al. (2017) entraînent des modèles en FP16, mais additionnent les produits en FP32 et gardent une copie des poids en FP32, pour que les petites corrections ne se perdent pas. Même principe pour BF16 sur les [TPU de Google](https://cloud.google.com/tpu/docs/bfloat16) : multiplications en BF16, additions en FP32.

[^7]: C'est le cas du format `Q4_0` de [llama.cpp](https://github.com/ggml-org/llama.cpp/blob/master/ggml/src/ggml-common.h), un outil très utilisé pour faire tourner des LLM en local : 32 poids de 4 bits et une échelle de 16 bits, soit 4,5 bits par poids. `Q4_K_M` est plus élaboré, et revient à [4,9 bits par poids](https://github.com/ggml-org/llama.cpp/blob/master/tools/quantize/README.md) environ dans l'exemple donné par sa documentation.

[^8]: Mesures faites sur les poids publiés de [GPT-2](https://huggingface.co/openai-community/gpt2), dans sa version à 124 millions de poids, avec 10 230 tokens du [texte anglais](https://www.gutenberg.org/ebooks/11). En 8 et 4 bits : une échelle par groupe de 32 poids, fixée par le plus grand d'entre eux ; les vecteurs de position et les biais ne sont pas arrondis. Dans GPT-2, la table des embeddings sert aussi à choisir le token de sortie, ce qui peut expliquer sa fragilité. Un premier choix différent n'est pas forcément une erreur : souvent, plusieurs suites se valent.

[^9]: [GPTQ](https://arxiv.org/abs/2210.17323) : Frantar et al. (2022), table 3. Sur OPT-175B, la perplexité, qui mesure la difficulté du modèle à prédire un texte (plus elle est basse, mieux c'est), passe de 8,34 en 16 bits à 8,37 en 4 bits.

[^10]: [Pickle Scanning](https://huggingface.co/docs/hub/security-pickle) : Hugging Face explique que le format pickle, longtemps utilisé par défaut pour les modèles PyTorch, peut exécuter du code dès le chargement. Un GGUF n'est pas sans risque pour autant : en 2024, une faille de `llama-cpp-python` permettait à un fichier piégé d'exécuter du code ([CVE-2024-34359](https://nvd.nist.gov/vuln/detail/CVE-2024-34359)). Gardez donc vos outils à jour.

[^11]: [The case for 4-bit precision](https://arxiv.org/abs/2212.09720) : Dettmers et Zettlemoyer (2022), sur des modèles de 19 millions à 176 milliards de paramètres.
