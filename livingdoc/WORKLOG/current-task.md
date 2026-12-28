---
**date:** 2026-12-22
**status:** Tokenizer article published; inline editor and documentation not committed
**description:** Shared resume point between AI assistants to track the current task, its status, the files touched, the verifications, and the next action.
**tags:** worklog, handoff, progress, resume, ai-agents
---

# Current task

This document is the shared resume point between AI assistants. Every agent must read it before continuing a task and update it before handing over.

## Current status

Conventions of the LLM series written. First article, on the tokenizer: published on 2026-12-28, with its video.

## Current task

Prepare the series of articles that explains how LLMs work, one small concept at a time, starting with the tokenizer.

## Last action performed

- 2026-12-28: the author reworked the draft up to "Tout cela se passe à chaque message". After a review, four points applied at the author's request: tokens "porteurs de sens" (not "concepts"), softened remark on developers and code, added reason why a token is not a word (size of the list, unknown words), `vous_chatbot_llm.svg` and `aller_retour_mots_nombres.svg` redrawn with the `o200k_base` split. Typos corrected, and the question "pourquoi un token n'est-il pas un mot" now starts from the diagram. Repetitions around BPE removed, and "vocabulaire" no longer used before its definition. Cover delivered by the author and resized to `cover.jpg`.
- Dev-only inline editor added to the articles (ADR of 2026-12-22). The author now edits the draft in the page: read it again before any change.
- Draft `_drafts/from-words-to-tokens.md` created: introduction from the author's text, plan approved, all sections written, 8 SVG diagrams. Token counts and ids were computed with `tiktoken` (`gpt2`, `o200k_base`); cited sources were consulted. The author confirmed that the conclusion announces embeddings.
- New rule `livingdoc/AI/rules/llm-series.md`: scope, reference article, diagram style, YouTube voice script, links between articles.
- `livingdoc/WORKLOG/ROADMAP.md`: the starter example is replaced by an indicative list of topics. The author chooses the order.
- Previous task finished: "Un neurone, plusieurs concepts" and the new covers are committed and pushed (`2a41bfa`).

## Next recommended action

"Des mots aux tokens" is online with its video (see its WORKLOG record). Remaining: the author commits the inline editor and the documentation (it includes the fix of the 500 on unknown article URLs: `dynamicParams = false` in the article page). The article announces embeddings as the next topic; wait for the author's request before starting it.

## Files or areas concerned

- Inline editor: `next.config.mjs`, `src/app/api/dev/blocks/route.dev.ts`, `src/app/_components/dev/inline-editor.tsx`, `src/lib/markdownToHtml.ts`, `src/app/_components/post-body.tsx`, `src/app/posts/[slug]/page.tsx`
- `_posts/from-words-to-tokens.md`, `public/assets/blog/from-words-to-tokens/`
- `livingdoc/AI/rules/llm-series.md`
- `livingdoc/WORKLOG/ROADMAP.md`

## Recent verifications

- Diagram conventions taken from the SVG files of the reference article, two of them rendered.
- Inline editor: 15 browser checks passed on a throwaway article; `npm run build` succeeds, without the route or the editor in its output.

## Resume notes

- Image conventions were refined with the author on `vous_chatbot_llm.svg` and written in the `llm-series` rule. The four other diagrams of the draft (`phrase_decoupee_en_tokens`, `texte_tokens_numeros`, `mots_lettres_tokens`, `fusions_bpe`) predate them: titles and boxed tokens. Do not align them on your own: the author decides case by case.
- "Un neurone, plusieurs concepts" and its video announce *Chain of Thought* as the next topic, while the series restarts from the basics. The author has not yet decided how to handle it: change the sentence in the article, or explain it in the introduction of the tokenizer article.
- In the skill's `references/visuels.md`, the cover style (abstract 3D) contradicts the `cover-images` rule; the installed copy is older than its source repository. The rule prevails.
