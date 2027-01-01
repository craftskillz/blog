---
**date:** 2026-12-30
**status:** Quantization article and its video online; last commit to be pushed
**description:** Shared resume point between AI assistants to track the current task, its status, the files touched, the verifications, and the next action.
**tags:** worklog, handoff, progress, resume, ai-agents
---

# Current task

This document is the shared resume point between AI assistants. Every agent must read it before continuing a task and update it before handing over.

## Current status

Conventions of the LLM series written. First article, on the tokenizer: published on 2026-12-28, with its video. Second article, on embeddings: approved by the author, committed (`02e0fdc`), voice script written. Third article, on attention: rewrite of "Attention is all you need", approved by the author, committed (`ac47844`).

## Current task

Prepare the series of articles that explains how LLMs work, one small concept at a time, starting with the tokenizer.

## Last action performed

- 2026-12-31: `_drafts/how-llms-are-trained.md`, pre-training part reviewed with the author section by section, up to and including "Deviner, est-ce apprendre ?" (generalization, measured examples, 6 SVG diagrams, 11 notes). Not reviewed yet: "Pourquoi cela coûte une fortune". The author is finishing their course and will send a draft on fine-tuning: write the last three sections from it and from the notes kept in the `en-attente` markers. Still missing: cover. The clock analogy was tried and dropped on purpose (confusing); it is kept for the *grokking* article.
- 2026-12-31: article `_posts/mlx-lm-on-mac.md`, a tool article outside the series (mlx-lm for developers used to backend, frontend and microservices), handled in a separate session. Written in full, 2 SVG diagrams, tool chosen by the author: commit message. Every snippet was run on a fresh install; the tool was tried on 14 commits of this blog. Text approved by the author; cover in place (`cover.jpg`). Voice script written: `4 My Videos/2026-12-31 Un LLM dans votre terminal/Script voix.md` (8 chapters, opening rewritten from the author's idea: a new level of abstraction, from deterministic to probable). Moved to `_posts/`, dated 2026-12-31, preview link and exclude line removed. Online. Video `https://youtu.be/s7KP2Jyy_t4` added to the frontmatter on 2027-01-01, to be committed.
- 2026-12-31: draft `_drafts/how-llms-are-trained.md` (pre-training and fine-tuning), from the author's notes. Plan approved in one article; introduction and first four sections written, 4 SVG diagrams. Sections on fine-tuning left as `en-attente` until the author has followed that part of their course. Answers and probabilities measured on Qwen3-0.6B-Base and Qwen3-0.6B; cited papers consulted. No cover yet. Local preview: symlink `_posts/how-llms-are-trained.md` and its line in `.git/info/exclude`, both to be removed on publication.
- 2026-12-30: quantization article, section "Choisir sa version": where to find quantized versions on Hugging Face (*Model tree*), and a warning about versions published by third parties (note 10; the former note 10 becomes 11). Rendering checked in the page. The first upload of the video did not mention either.
- 2026-12-30: video of the quantization article online (https://youtu.be/MDJJ8iViCek), card added to the article. It replaces a first upload, now offline; same thumbnail.
- 2026-12-30: voice script of the quantization article written, `4 My Videos/2026-12-30 Faire tenir un LLM sur son ordinateur/Script voix.md` (9 chapters). To be reread and recorded by the author.
- 2026-12-30: tables of the articles now have a style (`markdown-styles.module.css`); animated links wrap between words (`rainbow-link.tsx`), long source titles no longer widen the page on mobile. Checked at 390 px on every page, `npm run build` succeeds on a copy.
- 2026-12-30: draft `_drafts/shrinking-an-llm.md` (quantization, running an LLM locally) written at the author's request, with 5 SVG diagrams. Angle chosen by the author: lighter models that run at home first, FP32 and BF16 as the explanation. File sizes read on Hugging Face; effect of rounding measured on GPT-2 (own NumPy implementation); cited sources consulted. FP32 section expanded at the author's request (sign, bias of 127, hidden 1, division by 2²³). Moved to `_posts/`, preview link and exclude line removed.
- 2026-12-29: video card under the date of an article (`video` in the frontmatter, `video-card.tsx`), on the four articles that have a video: tokenizer, embeddings, attention, one neuron.
- 2026-12-29: inline editor, Shift+Enter inserts `<br>` in paragraphs, twice starts a new paragraph (11 browser checks). Code blocks of the articles now have a style; a `text` block wraps its lines.
- 2026-12-29: attention article moved to `_posts/` (replaces the old version), preview link and its exclude line removed, six old diagrams deleted.
- 2026-12-29: `_drafts/attention-is-all-you-need.md` written at the author's request, from the published article and the author's notes, with 6 new SVG diagrams. Same slug as the published article. Measurements on Qwen3-0.6B. Dropped from the published version (still in git, `02e0fdc`): the "under the hood" introduction, training and weights, king/queen directions, choosing the next word, the *Chain of Thought* announcement.
- In a generative LLM a token only sees the previous ones. "Un neurone, plusieurs concepts" (text and `chaque_mot_devant_tous_les_neurones.svg`) corrected with the author's OK; its *Chain of Thought* sentence now says "dans un prochain article". It links to the attention article for the explanation: publish both together. Its video was remade by the author with the same correction (https://youtu.be/9ryJZnSh7uk); the first one is offline.
- 2026-12-29: draft `_drafts/from-tokens-to-vectors.md` written from the author's outline, with 6 SVG diagrams. Similarities were measured on the published embedding tables of GPT-2 (768 dimensions) and Qwen3-0.6B; cited sources were consulted. The conclusion names no next article. Preview link in `_posts/` and its line in `.git/info/exclude` removed on publication.
- 2026-12-28: the author reworked the draft up to "Tout cela se passe à chaque message". After a review, four points applied at the author's request: tokens "porteurs de sens" (not "concepts"), softened remark on developers and code, added reason why a token is not a word (size of the list, unknown words), `vous_chatbot_llm.svg` and `aller_retour_mots_nombres.svg` redrawn with the `o200k_base` split. Typos corrected, and the question "pourquoi un token n'est-il pas un mot" now starts from the diagram. Repetitions around BPE removed, and "vocabulaire" no longer used before its definition. Cover delivered by the author and resized to `cover.jpg`.
- Dev-only inline editor added to the articles (ADR of 2026-12-22). The author now edits the draft in the page: read it again before any change.
- Draft `_drafts/from-words-to-tokens.md` created: introduction from the author's text, plan approved, all sections written, 8 SVG diagrams. Token counts and ids were computed with `tiktoken` (`gpt2`, `o200k_base`); cited sources were consulted. The author confirmed that the conclusion announces embeddings.
- New rule `livingdoc/AI/rules/llm-series.md`: scope, reference article, diagram style, YouTube voice script, links between articles.
- `livingdoc/WORKLOG/ROADMAP.md`: the starter example is replaced by an indicative list of topics. The author chooses the order.
- Previous task finished: "Un neurone, plusieurs concepts" and the new covers are committed and pushed (`2a41bfa`).

## Next recommended action

Quantization article: the author pushes the last commit, then chooses the next topic. No next article is announced in it.

The embeddings and attention articles and their videos are online. Topics ticked in `ROADMAP.md`, WORKLOG records written. After the push, check on the live site that the four articles link to their new videos (all four were uploaded again on 2026-12-29). The author chooses the next topic.

## Files or areas concerned

- `_posts/shrinking-an-llm.md`, `public/assets/blog/shrinking-an-llm/`
- `_posts/from-tokens-to-vectors.md`, `public/assets/blog/from-tokens-to-vectors/`
- Inline editor: `next.config.mjs`, `src/app/api/dev/blocks/route.dev.ts`, `src/app/_components/dev/inline-editor.tsx`, `src/lib/markdownToHtml.ts`, `src/app/_components/post-body.tsx`, `src/app/posts/[slug]/page.tsx`
- `_posts/from-words-to-tokens.md`, `public/assets/blog/from-words-to-tokens/`
- `livingdoc/AI/rules/llm-series.md`
- `livingdoc/WORKLOG/ROADMAP.md`

## Recent verifications

- Embeddings article: `check_article.py --publication` without error, cited links answer, `npm run build` succeeds.
- Diagram conventions taken from the SVG files of the reference article, two of them rendered.
- Inline editor: 15 browser checks passed on a throwaway article; `npm run build` succeeds, without the route or the editor in its output.

## Resume notes

- Image conventions were refined with the author on `vous_chatbot_llm.svg` and written in the `llm-series` rule. The four other diagrams of the draft (`phrase_decoupee_en_tokens`, `texte_tokens_numeros`, `mots_lettres_tokens`, `fusions_bpe`) predate them: titles and boxed tokens. Do not align them on your own: the author decides case by case.
- "Un neurone, plusieurs concepts" and its video announce *Chain of Thought* as the next topic, while the series restarts from the basics. The author has not yet decided how to handle it: change the sentence in the article, or explain it in the introduction of the tokenizer article.
- In the skill's `references/visuels.md`, the cover style (abstract 3D) contradicts the `cover-images` rule; the installed copy is older than its source repository. The rule prevails.
