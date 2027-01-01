---
title: "Un LLM dans votre terminal, en quelques lignes de Python"
excerpt: "Backend, frontend, bases de données, microservices : nous savons faire. Mais appeler un LLM depuis son propre code, sur son propre Mac, sans clé d'API ? Quelques lignes de Python suffisent, et c'est une excellente façon de comprendre ce qu'il fait."
coverImage: "/assets/blog/mlx-lm-on-mac/cover.jpg"
date: "2026-12-31T10:00:00.000Z"
author:
  picture: "/assets/blog/authors/yma_logo.png"
ogImage:
  url: "/assets/blog/mlx-lm-on-mac/cover.jpg"
video:
  url: "https://youtu.be/s7KP2Jyy_t4"
  thumbnail: "/assets/blog/mlx-lm-on-mac/video.jpg"
---

Nous sommes nombreux à avoir passé des années entre le backend, le frontend, les bases de données et les microservices.<br>
Un LLM, dans ce paysage, ressemble à un intrus : on lui parle dans une fenêtre de chat, ou on paie une API pour l'appeler.

On peut pourtant le traiter comme le reste : une dépendance à installer, une fonction à appeler, un résultat à examiner.<br>
C'est ce que je vous propose de faire ici, sur un Mac, avec une petite bibliothèque Python : **mlx-lm**.

Nous allons regarder un modèle deviner, refaire quelques expériences des articles précédents, puis construire un vrai petit outil : il proposera nos messages de commit.

## Un modèle, vu par un développeur

Un LLM en local, ce sont deux choses : un **gros fichier de nombres**, les poids, et un **programme** qui sait s'en servir.

MLX est la bibliothèque de calcul créée par Apple pour ses propres puces, et mlx-lm s'en sert pour faire tourner des LLM [^1].<br>
LM Studio, que vous connaissez peut-être, peut d'ailleurs utiliser MLX lui aussi.<br>
Il y ajoute une interface, un catalogue et des réglages.<br>
Ici, nous passons sous le capot.

Il vous faut un Mac avec une puce Apple (M1 ou plus récente) et Python 3.11 au minimum.<br>
Celui que macOS fournit est souvent trop ancien.

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install mlx-lm
```

## Premier programme

```python
from mlx_lm import load, generate

modele, tokenizer = load("Qwen/Qwen3-0.6B-Base")
print(generate(modele, tokenizer, prompt="Comment faire cuire des pâtes ?", max_tokens=40))
```

Au premier lancement, `load` télécharge le modèle depuis Hugging Face, 1,5 Go environ. Ensuite, il est sur votre disque.<br>
Et voici sa réponse :

> Quelle est la meilleure façon de cuire les pâtes ? Quelle est la meilleure pâte pour cuire les pâtes ? Quelle est la meilleure pâte pour cuire les

Non, ce n'est pas un bug !<br>
Le nom du modèle finit par `Base` : c'est une version brute, qui n'a appris qu'une chose, **continuer un texte**. Après une question, elle a trouvé plausible d'en poser d'autres.

Pour obtenir une réponse, il faut un modèle entraîné à dialoguer, et lui présenter la question dans le format qu'il a appris :

```python
from mlx_lm import load, generate

modele, tokenizer = load("mlx-community/Qwen3-4B-4bit")
question = [{"role": "user", "content": "Comment faire cuire des pâtes ? Réponds en une phrase."}]
prompt = tokenizer.apply_chat_template(
    question, add_generation_prompt=True, enable_thinking=False
)
print(generate(modele, tokenizer, prompt=prompt, max_tokens=100))
```

> Cuire des pâtes consiste à les faire bouillir dans de l'eau salée jusqu'à ce qu'elles soient al dure, en suivant les instructions du paquet.

« Al dure » ! C'est un petit modèle, il faudra s'y faire.

La nouveauté, c'est `apply_chat_template`. Affichez `tokenizer.decode(prompt)`, et vous verrez votre question entourée de balises :

```text
<|im_start|>user
Comment faire cuire des pâtes ? Réponds en une phrase.<|im_end|>
<|im_start|>assistant
<think>

</think>
```

Le bloc `<think>` est la place du raisonnement. Il est vide, car nous l'avons coupé avec `enable_thinking=False`.

Le modèle continue donc toujours un texte. Il a simplement appris qu'après `assistant` vient une réponse.<br>
Les applications de chat font cela pour vous, sans le montrer.

## Regarder le modèle deviner

`generate` cache l'essentiel. Appelons le modèle nous-mêmes :

```python
import mlx.core as mx
from mlx_lm import load

modele, tokenizer = load("Qwen/Qwen3-0.6B-Base")

def deviner(texte):
    tokens = mx.array([tokenizer.encode(texte)])
    scores = modele(tokens)[0, -1]          # un score par token du vocabulaire
    probas = mx.softmax(scores.astype(mx.float32))
    for token in mx.argsort(-probas)[:5].tolist():
        print(f"{probas[token].item():6.1%}  {tokenizer.decode([token])!r}")

deviner("La capitale de la France est")
```

Le modèle est une **fonction** : des tokens entrent, un score sort pour chacun des 151 936 tokens possibles [^2].<br>
`softmax` transforme ces scores en probabilités, et nous affichons les cinq premières :

![Le texte « La capitale de la France est » entre dans le modèle, qui donne une probabilité à chaque suite : Paris 13,8 %, un blanc à remplir 12,2 %, « le » 9,5 %, « la » 6,5 %, un autre blanc 5,7 % ; le token choisi est ajouté au texte et on recommence](/assets/blog/mlx-lm-on-mac/texte_probabilites_boucle.svg)

« Paris » arrive en tête, mais de peu.<br>
Juste derrière, le modèle propose `____`, un blanc à remplir : il a manifestement lu beaucoup d'exercices à trous !

Essayez avec du code : après `def bonjour(nom):` et `return`, il parie à 56 % sur un guillemet.

Voilà tout ce que fait `generate` : appeler cette fonction, choisir un token, l'ajouter au texte, et **recommencer**.

> [!INFO]
> Par défaut, `generate` prend toujours le token le plus probable : le même prompt redonne donc en principe la même réponse. Si votre chatbot varie les siennes, c'est qu'il ajoute volontairement une part de hasard.

## Refaire les expériences du blog

Les articles précédents parlaient de vecteurs et de quantization. Avec le modèle sous la main, on peut vérifier.

**Les mots proches ont-ils des vecteurs proches ?** C'est ce que racontait [Des tokens aux vecteurs](/posts/from-tokens-to-vectors). La table est un simple tableau, que l'on peut lire :

```python
import mlx.core as mx
from mlx_lm import load

modele, tokenizer = load("Qwen/Qwen3-0.6B-Base")
table = modele.model.embed_tokens.weight

def vecteur(mot):
    return table[tokenizer.encode(mot)[0]].astype(mx.float32)

def ressemblance(a, b):
    a, b = vecteur(a), vecteur(b)
    return (a @ b / (mx.linalg.norm(a) * mx.linalg.norm(b))).item()

print(ressemblance(" Java", " Python"))
print(ressemblance(" Java", " cat"))
```

J'obtiens 0,52 pour _Java_ et _Python_, et 0,05 pour _Java_ et _cat_.<br>
Plus le nombre est proche de 1, plus les deux flèches pointent dans la même direction.

**Peut-on alléger un modèle soi-même ?** Dans [Faire tenir un LLM sur son ordinateur](/posts/shrinking-an-llm), nous avons vu comment passer ses poids de 16 à 4 bits. Une commande suffit :

```sh
mlx_lm.convert --hf-path Qwen/Qwen3-0.6B --mlx-path qwen-4bit -q --q-bits 4
```

Moins de deux secondes plus tard, sur mon MacBook Pro M5 [^3] :

| | 16 bits | 4 bits |
| --- | --- | --- |
| Taille des poids | 1,5 Go | 335 Mo |
| Mémoire utilisée | 1,4 Go | 0,5 Go |
| Vitesse | 97 tokens/s | 274 tokens/s |

Plus petit, et presque trois fois plus rapide : à chaque token, il y a bien moins de données à lire en mémoire.

## Un petit outil : proposer un message de commit

Passons à quelque chose d'utile. Nous avons un diff, nous voulons une phrase :

```python
import subprocess
from mlx_lm import load, generate

MODELE = "mlx-community/Qwen3-4B-4bit"

CONSIGNE = """Écris le message de commit de ce diff, en français, sur une seule ligne.
Exemples de messages :
fix(panier): corriger le total quand une remise est appliquée
feat(login): ajouter la connexion avec Google
docs(readme): expliquer comment lancer les tests
Réponds uniquement par le message.

"""

def proposer(diff, modele, tokenizer):
    question = [{"role": "user", "content": CONSIGNE + diff[:12000]}]
    prompt = tokenizer.apply_chat_template(
        question, add_generation_prompt=True, enable_thinking=False
    )
    return generate(modele, tokenizer, prompt=prompt, max_tokens=60).strip()

if __name__ == "__main__":
    diff = subprocess.run(
        ["git", "diff", "--cached"], capture_output=True, text=True
    ).stdout
    if not diff:
        raise SystemExit("Rien à commiter : lancez d'abord git add.")
    print(proposer(diff, *load(MODELE)))
```

Enregistrez-le dans `commit_msg.py`, puis, dans un projet où vous avez des modifications en cours :

```sh
git add panier.py        # choisir ce qui ira dans le commit
python commit_msg.py     # lire ce diff et proposer un message
git commit -m "..."      # commiter, avec ce message ou le vôtre
```

Le script demande à git ce que vous avez préparé avec `git add`, grâce à `git diff --cached`, puis donne ce texte au modèle.

Il lit le dépôt du dossier où vous vous trouvez. Pour l'utiliser dans n'importe quel projet, créez un raccourci avec les chemins complets, à adapter :

```sh
alias commit-msg="$HOME/mlx/.venv/bin/python $HOME/mlx/commit_msg.py"
```

Le diff ne quitte pas votre machine : le modèle, lui, a été téléchargé une fois pour toutes.

Est-ce que ça marche ?<br>
Impossible de répondre avec un `assertEquals` : il existe plusieurs bons messages pour un même diff. Il faut essayer sur de vrais cas, et lire.<br>
J'ai donc repris 14 commits de ce blog, avec deux modèles et exactement le même code.

Voici ce qu'ils proposent pour l'un d'eux, un lien de vidéo remplacé dans un article :

| | Message proposé |
| --- | --- |
| Qwen3-0.6B | `diff --git a/livingdoc/WORKLOG/current-task.md b/livingdoc/…` |
| Qwen3-4B, en 4 bits | `fix(video): mettre à jour la vidéo du article sur le quantization` |

Le petit modèle **recopie le diff**, et il le fait 13 fois sur 14. Continuer un texte, toujours !<br>
J'ai voulu l'aider en plaçant la consigne après le diff. Il m'a alors répondu 12 fois `fix(panier): corriger le total quand une remise est appliquée`, l'exemple de ma propre consigne.

Le second, avec 4 milliards de poids, s'en sort bien mieux, en une à quatre secondes. Dix messages sur 14 respectent le format demandé.<br>
Mais il se trompe parfois de type, avec un `fix` pour un ajout, et son français trébuche. C'est une proposition à relire, pas un pilote automatique.

La leçon vaut pour tout ce que vous construirez avec un LLM : **même code, autre modèle, autre résultat**. Le modèle est une dépendance dont le comportement se teste, sur vos propres exemples, à chaque changement.

## Et comme un microservice

Recharger le modèle à chaque commit est un peu lourd. Et si votre application n'est pas en Python ?<br>
Il y a une solution que nous connaissons bien : le mettre derrière une API.

```sh
mlx_lm.server --model mlx-community/Qwen3-4B-4bit
```

![Dans votre Mac, votre backend, un script ou votre éditeur appellent en HTTP le serveur mlx_lm.server, sur localhost:8080, qui interroge le modèle](/assets/blog/mlx-lm-on-mac/modele_microservice.svg)

```sh
curl localhost:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{
      "role": "user",
      "content": "En une phrase : à quoi sert un index dans une base de données ?"
    }],
    "chat_template_kwargs": {"enable_thinking": false}
  }'
```

La réponse arrive en JSON, et contient :

> Un index dans une base de données sert à accélérer la recherche et la récupération de données, en permettant aux requêtes de s'exécuter plus rapidement.

Le format est proche de celui de l'API d'OpenAI : beaucoup d'outils savent donc déjà lui parler.

> [!WARNING]
> Ce serveur est fait pour votre machine. Sa documentation déconseille de l'utiliser en production, car il n'a que des contrôles de sécurité élémentaires [^4].

## Ce qu'il faut en retenir

Un LLM n'est pas forcément une boîte noire derrière une API payante.<br>
C'est aussi une fonction que l'on peut appeler, observer, alléger et mettre derrière un port HTTP. Des gestes que nous connaissons.

Ce qui change, c'est le résultat : il est **probable**, jamais garanti. On ne le vérifie pas avec une égalité, mais avec des exemples.

Et vous, quelle petite tâche de votre journée confieriez-vous à un modèle qui tourne sur votre machine ?

[^1]: [MLX LM](https://github.com/ml-explore/mlx-lm) : la documentation du projet. J'utilise ici la version 0.32.2. Les modèles déjà convertis pour MLX sont réunis sur la page [MLX Community](https://huggingface.co/mlx-community) de Hugging Face.

[^2]: C'est la taille de la sortie de Qwen3-0.6B. Le modèle calcule en fait des scores après chaque token du texte ; `[0, -1]` garde ceux du dernier.

[^3]: Moyennes de cinq essais avec `mlx_lm.benchmark` : 200 tokens en entrée, 400 générés, sur un MacBook Pro M5 avec 32 Go de mémoire. L'outil annonce 4,5 bits par poids, car il faut aussi stocker les échelles de chaque groupe.

[^4]: [HTTP Model Server](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/SERVER.md) : la documentation du serveur, qui liste aussi les options acceptées.
