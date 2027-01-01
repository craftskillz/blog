---
**date:** 2026-12-22
**status:** Indicative
**description:** Possible topics for the blog series that explains how LLMs work. The author chooses the topics and their order; this list is only a reminder.
**tags:** roadmap, blog, series, llm
---

# Series: how LLMs work

> **Indicative list, not a queue.** The author decides which article comes next. Agents must not pick a topic from here on their own.

The conventions shared by all the articles are in `livingdoc/AI/rules/llm-series.md`.

Only the starting point is decided: the series begins with the tokenizer.

## Possible topics

- [x] ~~The tokenizer: from text to tokens~~
- [x] ~~Embeddings: from tokens to vectors~~
- [ ] The neuron: a simple calculation
- [ ] Training: how the weights are adjusted
- [x] ~~Attention: how words exchange context~~
- [x] ~~Quantization: running an LLM on one's own computer~~
- [ ] Choosing the next word: probabilities and temperature
- [ ] *Grokking*: how a tiny model learned to add by turning around a circle (announced in the draft "Comment un LLM apprend" under the title "Comment un modèle a réinventé l'horloge", with the author's agreement; source: arXiv 2301.05217)
- [ ] *Chain of Thought* (already announced at the end of "Un neurone, plusieurs concepts")

## Existing material for the first articles

Both files are outside this repository, under `Medaghri-Alaoui-Repositories/`:

- `06_Video_Animation/myStudio/living-documentation-visual-studio-starter/4 My Videos/2026-12-20 Un neurone plusieurs concepts (version longue)/Proposition pour l'article - Du texte aux nombres.md`: tokens, embeddings and the full path of a prompt. Some of its sources are marked "à vérifier".
- `02_Articles_Blog/arolla/ARTICLES/EN_REDACTION/LECTURE_LANGUAGE_AI_HANDBOOK_BRENNDOERFER/lecture_language_ai_handbook_draft.md`: from ASCII to UTF-8, with sources.

## Checking convention

Check and strike through a topic once its article is published and its voice script is written: `[x] ~~Topic~~`.
