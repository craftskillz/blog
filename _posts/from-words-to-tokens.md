---
title: "Des mots aux tokens"
excerpt: "On parle aux LLM en langage naturel, et pourtant ils ne comprennent pas les mots. Entre nos phrases et les nombres qu'ils manipulent, il y a une étape discrète, que l'on connaît surtout par la facture : les tokens."
coverImage: "/assets/blog/from-words-to-tokens/cover.jpg"
date: "2026-12-28T21:40:42.000Z"
author:
  picture: "/assets/blog/authors/yma_logo.png"
ogImage:
  url: "/assets/blog/from-words-to-tokens/cover.jpg"
---

Quand on parle à un LLM, on le fait en langage naturel le plus souvent via un chatbot comme ChatGPT, et il nous répond dans la même langue que celle que nous avons employée pour nous adresser à lui, que ce soit en français, en anglais, en arabe ou en japonais. <br>
Pourtant, aussi étrange que cela puisse vous paraître, il ne comprend pas les mots.

En effet, un LLM reste un programme, qui se base en réalité sur de longues séries de transformations mathématiques. <br>
Il a besoin qu'on lui parle sous la forme qui lui convient le mieux, et cette forme, ce sont des **nombres**.

Mais imaginez que vous deviez lui parler de cette façon, ça coincerait n'est-ce pas ?

![Ce qu'il faudrait écrire pour parler à un LLM en nombres : des lignes entières de valeurs positives et négatives, comme 0,241, −0,118 ou 0,532, qui continuent bien au-delà de l'image](/assets/blog/from-words-to-tokens/parler_en_nombres.svg)

On parle donc à notre chatbot (Claude, ChatGPT…) avec des mots, et c'est lui qui les transmet au LLM, ce cerveau qui se trouve derrière. <br>
En chemin, ces mots deviennent ce qu'on appelle des **tokens**.

![Vous écrivez « Le chat dort sur le canapé » au chatbot, comme Claude ou ChatGPT ; le chatbot transmet la phrase au LLM, le cerveau derrière, sous forme de tokens : des morceaux de texte surlignés chacun d'une couleur ; dans le LLM, ces tokens deviennent des nombres](/assets/blog/from-words-to-tokens/vous_chatbot_llm.svg)

> [!TIP]
> Vous préférez regarder plutôt que lire ? Cet article existe aussi <a href="https://youtu.be/gt9R4bBsNoQ" target="_blank">en vidéo sur YouTube</a>.

## C'est quoi exactement un token ?

Vous avez sûrement déjà entendu ce terme, puisque c'est généralement sur cette base que votre facture d'IA est calculée 😄 [^1].<br>
Mais en plus d'être une unité de facturation servant à mesurer ce qu'OpenAI, Anthropic, DeepSeek ou Mistral nous facturent, les tokens sont avant tout une représentation **intermédiaire**, entre **nos mots** et **les nombres du LLM** qu'il va utiliser pour nous comprendre puis pour nous répondre.

Nos phrases, et donc **nos mots**, sont découpés en tokens, mais pas n'importe comment : il y a une logique derrière ce découpage, confié à un petit programme, le **tokenizer**.

Dans notre exemple, chaque mot a donné un token. Alors pourquoi un token n'est-il pas tout simplement un mot ?

Prenons _fruit_, _fruits_, _fruité_ et _fruitier_.<br>
Pour nous **homo sapiens**, ces mots sont de la même famille.<br>
Un **LLM**, lui, n'en saurait rien : si chaque mot était un token, il recevrait quatre tokens différents, sans aucun indice qu'ils ont un rapport entre eux.<br>

Il faudrait aussi une liste gigantesque, avec tous les mots de toutes les langues, leurs pluriels et leurs conjugaisons. Et malgré cela, un mot nouveau, un nom propre ou une simple faute de frappe lui resterait inconnu.

Il est bien plus intéressant d'avoir des tokens que plusieurs mots **partagent**, et qui portent avec eux un peu de sens :

![Trois familles de mots découpés en tokens : « fleur », « fleuriste » et « fleurir » partagent le token « fleur » ; « fleuriste » et « dentiste » partagent « iste » ; « lavable », « jouable » et l'anglais « drinkable » partagent « able »](/assets/blog/from-words-to-tokens/tokens_partages.svg)

Avec _fleur_ et _iste_, on retrouve la fleur d'un côté, le métier de l'autre. Et ce même _iste_ ressert dans _dentiste_. L'anglais fonctionne pareil : _tokenization_ se découpe en _token_ et _ization_, _modernized_ en _modern_ et _ized_ [^2].<br>
Un token est donc un **morceau de texte** : parfois un mot entier, parfois une racine, un préfixe ou une terminaison.

> [!INFO]
> Vous croiserez peut-être des tokens précédés de deux dièses, comme _token_ + _##ization_. C'est la notation de BERT, un modèle de Google : `##` signifie « ce morceau se colle au précédent », ce qui permet de reconstituer le mot [^3]. Les tokenizers d'OpenAI font l'inverse : ils gardent l'espace au début du token, et un morceau sans espace se colle donc à ce qui le précède.

## Qui découpe les tokens ?

Personne n'écrit la liste des tokens à la main. Ils sont trouvés par le BPE, un algorithme imaginé en 1994 pour compresser des données, puis adapté au découpage des mots [^4].<br>
Son principe tient en une phrase : **repérer les deux morceaux voisins les plus fréquents, les fusionner, et recommencer**.

Faisons-le à la main. Imaginons que tous les textes du monde se résument à quatre mots : _chat_, _chaton_, _chant_ et _chien_. Au départ, chaque lettre est un token.

1. La paire la plus fréquente est _c_ + _h_, présente dans les quatre mots. On la fusionne : _ch_ devient un token.
2. C'est maintenant _ch_ + _a_ qui revient le plus, trois fois. On obtient _cha_.
3. Puis _cha_ + _t_, deux fois. Et voilà le token _chat_.

![Quatre étapes de l'algorithme BPE sur les mots chat, chaton, chant et chien : on part des lettres, puis on fusionne c et h, ch et a, cha et t, jusqu'à obtenir le token « chat » ; un mot jamais vu, « achat », se découpe alors en « a » et « chat »](/assets/blog/from-words-to-tokens/fusions_bpe.svg)

Personne n'a dit à l'algorithme que « chat » était un mot : il est apparu parce qu'il revient souvent. Et si on lui présente maintenant « achat », qu'il n'a jamais vu, il sait le découper : _a_ + _chat_.<br>
Vous voyez au passage qu'il ne comprend rien à ce qu'il découpe : il n'y a pas de chat dans un achat ! Mais ce n'est pas bien grave. Le LLM apprendra pendant son entraînement ce que veut dire _a_ suivi de _chat_, et à grande échelle, réutiliser des morceaux fréquents reste largement gagnant.

Un vrai tokenizer fait la même chose sur d'énormes quantités de textes, avec environ 50 000 fusions pour GPT-2 [^5].
Les humains choisissent les textes et le nombre de tokens à garder, la fréquence fait le reste. Tout cela a lieu avant l'entraînement du LLM, et ne bouge plus ensuite.

Et c'est là que ça devient particulièrement intéressant : on part de quelque chose de purement algorithmique, qui ne fait que compter des séquences de lettres voisines, et on voit émerger des **tokens** qui correspondent souvent à des morceaux **porteurs de sens**, comme une fleur, un métier…

## Des tokens même pour les émojis

Dans notre exemple, nous sommes partis des lettres.<br>
Les vrais tokenizers, comme celui de GPT-2, partent d'encore plus bas : des **octets**, c'est-à-dire de la façon dont un ordinateur enregistre n'importe quel texte [^5].<br>
On change alors d'échelle : le même principe ne s'applique plus seulement à nos mots, mais à tout ce qui peut s'écrire sur un ordinateur :

![Trois exemples de découpage : une ligne de code JavaScript où « const », « => » et « ; » sont des tokens ; des émojis et des notes de musique qui tiennent chacun en un seul token ; deux émojis de chat dont les octets F0 9F 90 forment un token commun, seul le dernier octet changeant](/assets/blog/from-words-to-tokens/tokens_code_emojis_musique.svg)

**Le code**, d'abord. Les mots-clés d'un langage de programmation et ses symboles reviennent sans cesse, ils deviennent donc des tokens comme les autres : `const`, `=>`, `</`, et même les espaces de l'indentation.<br>
Pour un LLM, apprendre le Python ou le JavaScript, c'est apprendre une langue de plus.<br>
Et de là à ce que beaucoup de développeurs n'écrivent presque plus leur code eux-mêmes, il n'y a qu'un pas (hélas, ou pas hélas).

**Les émojis**, ensuite. Les plus courants, comme 😀, 😂 ou 👍, ont leur propre token. D'autres sont découpés, et l'on retrouve alors le même partage qu'avec _fleur_ et _fleuriste_.<br>
Rendez-vous compte, 🐱 et 🐈 ont leur premier token en commun, seul le second les distingue [^2] !<br>
À force de les croiser dans des phrases, le LLM apprend ce qu'ils veulent dire, exactement comme pour un mot.

**La musique**, enfin : ♪ et ♫ sont des tokens, et une partition écrite sous forme de texte se découpe comme le reste.

Tout cela, on le doit à une invention bien plus ancienne que les LLM : **UTF-8**, imaginé en 1992, trente ans avant ChatGPT [^6].<br>
Il suffisait au BPE de partir de ces briques pour que plus aucun texte ne lui soit inconnu.

## Des tokens vers des nombres

L'ensemble des tokens que connaît un LLM s'appelle son… **vocabulaire** (c'est logique). Celui de GPT-2 en comptait 50 257 [^5]. Les modèles récents voient plus grand : environ 130 000 tokens pour certains modèles de DeepSeek ou de Mistral, et 200 000 pour ceux d'OpenAI [^2].

Le vocabulaire d'un LLM, c'est donc une grande liste de tous les tokens qu'il connaît, où chacun porte un **identifiant**, un simple numéro. Et à chaque identifiant, le LLM associe une série de nombres, celles que nous avons vues au début :

![Un extrait de la table d'un LLM : à chaque identifiant correspondent un token et une série de nombres ; par exemple 7 999 pour « chat », 84 083 pour l'émoji 😀 et 110 603 pour « fleur »](/assets/blog/from-words-to-tokens/table_tokens_nombres.svg)

Cette table se lit dans les deux sens. À l'aller, vos mots deviennent des tokens, et chaque token donne sa série de nombres. Le LLM peut alors « réfléchir », c'est-à-dire enchaîner ses calculs. Au retour, il produit de nouveaux nombres, cherche dans la table le token qui leur correspond le mieux, et ce token redevient du texte :

![L'aller-retour complet en six étapes : vos mots « Le chat dort sur le canapé », leurs tokens, leurs nombres, le LLM qui réfléchit, puis les nombres qu'il produit, les tokens retrouvés et les mots de sa réponse, « Il a bien raison ! »](/assets/blog/from-words-to-tokens/aller_retour_mots_nombres.svg)

Tout cela se passe à chaque message, sans que vous en voyiez rien.

## Ni le mot, ni la lettre

Nous avons maintenant de quoi répondre à la question : quelle est la bonne taille pour un token ?

**Le mot est trop grand.** Nous l'avons vu avec _fruit_ et _fruitier_ : chaque pluriel, chaque conjugaison, chaque mot d'une même famille deviendrait un token à part, sans rien pour rappeler la racine et l'idée qu'ils partagent. Le vocabulaire serait gigantesque, et il y manquerait toujours des mots.

**La lettre est trop petite.** Le vocabulaire, cette fois, serait minuscule, mais ce sont les textes qui deviendraient interminables : _Le chat dort sur le canapé_ passerait de 6 tokens à 26, espaces compris [^4]. Et le lien avec les concepts serait encore plus difficile à faire : si _fleur_ évoque quelque chose, _f_ n'évoque rien du tout. Le LLM devrait reconstituer chaque mot, lettre après lettre, avant de pouvoir en tirer un sens.

![« fleur » et « fleuriste » découpés de trois façons : par mots, ce sont deux tokens sans rien en commun ; par lettres, une suite de lettres qui n'ont pas de sens ; par tokens, « fleuriste » devient « fleur » et « iste », et les deux mots partagent « fleur »](/assets/blog/from-words-to-tokens/fleuriste_mot_lettres_tokens.svg)

Le bon découpage se trouve entre les deux : des morceaux **assez grands pour porter du sens, assez petits pour être partagés**.<br>
Et le plus beau, c'est que cet équilibre apparaît « naturellement », à la lecture des textes : un mot fréquent comme _chat_ reste entier, un mot plus rare comme _fleuriste_ se construit à partir de morceaux déjà connus.

## Ce qu'il faut en retenir

Un LLM ne lit pas nos mots. Un tokenizer les découpe d'abord en morceaux, les tokens, choisis parce qu'ils reviennent souvent, puis donne à chaque morceau son identifiant.

Mais un identifiant n'est qu'une étiquette. Savoir que « chat » porte le 7 999 ne dit rien des chats, ni qu'ils ressemblent davantage à un chien qu'à un canapé. Tout se joue dans la série de nombres qui lui est associée, comme _[-0,134 ; 0,250 ; 0,127 ; …]_. Ces séries, les nombres que le LLM comprend vraiment, s'appellent des **embeddings**, et ce sera le sujet du prochain article.

[^1]: Les quatre fournisseurs cités affichent leurs prix par million de tokens : [Anthropic](https://platform.claude.com/docs/en/about-claude/pricing), [OpenAI](https://openai.com/api/pricing/), [Mistral](https://mistral.ai/pricing) et [DeepSeek](https://api-docs.deepseek.com/quick_start/pricing). Il s'agit de l'usage par API ; un abonnement à un chatbot se paie en général au mois.

[^2]: Découpages obtenus avec [tiktoken](https://github.com/openai/tiktoken), la bibliothèque de tokenizers publiée par OpenAI, avec le vocabulaire `o200k_base`, qui compte 200 019 tokens et sert, d'après la bibliothèque, à GPT-4o et GPT-5. Les tailles des autres viennent de la configuration publiée des modèles : 129 280 pour [DeepSeek-V3](https://huggingface.co/deepseek-ai/DeepSeek-V3/blob/main/config.json) et 131 072 pour [Mistral Nemo](https://huggingface.co/mistralai/Mistral-Nemo-Instruct-2407/blob/main/config.json).

[^3]: [BERT, section *Tokenization*](https://github.com/google-research/bert#tokenization) : la documentation de Google montre _johanson_ découpé en _johan_ et _##son_ par son tokenizer, WordPiece. _token_ et _##ization_ figurent tous deux dans le <a href="https://huggingface.co/google-bert/bert-base-uncased/blob/main/vocab.txt" target="_blank">vocabulaire de BERT</a>, qui compte 30 522 tokens.

[^4]: [Neural Machine Translation of Rare Words with Subword Units](https://arxiv.org/abs/1508.07909) : Sennrich et al. (2016), section 3.2, adaptent au découpage des mots l'algorithme de compression de Gage (1994). Ils y expliquent le compromis entre la taille du vocabulaire et la longueur du texte, qui réduit l'efficacité et allonge les distances sur lesquelles le modèle doit transmettre l'information.

[^5]: [Language Models are Unsupervised Multitask Learners](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf) : Radford et al. (2019), sections 2.2 et 2.3, décrivent pour GPT-2 un vocabulaire de 50 257 tokens et un BPE qui part non pas des lettres, mais des 256 valeurs possibles d'un octet, ce qui permet de représenter n'importe quel texte. Le reste du vocabulaire vient des fusions, plus un token spécial qui marque la fin d'un texte.

[^6]: [RFC 3629, *UTF-8, a transformation format of ISO 10646*](https://www.rfc-editor.org/rfc/rfc3629) : la norme rappelle qu'UTF-8 a été conçu en septembre 1992 par Ken Thompson, d'après des critères de Rob Pike. Elle code chaque caractère Unicode sur un à quatre octets.
