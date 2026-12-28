---
**date:** 2026-12-28
**status:** To Be Validated
**description:** First article of the LLM series, "Des mots aux tokens", published with its nine images and its YouTube video.
**tags:** worklog, ticket, blog, series, llm, tokenizer
---

# The tokenizer: from text to tokens

## Context

First topic of the series listed in [ROADMAP.md](ROADMAP.md).

## Realization

- Article: https://www.craftskillz.com/posts/from-words-to-tokens (commit `6e9f4ff`).
- Video: https://youtu.be/gt9R4bBsNoQ, linked at the end of the article's introduction.
- Eight diagrams and a cover in `public/assets/blog/from-words-to-tokens/`.

## Choices made

- All token splits shown come from `o200k_base`, computed with `tiktoken`.
- "Ce que ça change pour vous" (price per language, letters of "strawberry") was dropped by the author, replaced by "Ni le mot, ni la lettre".

## Verifications

- `npm run build` succeeds; the 12 cited links answered before publication.
- Live page, its images and its sharing metadata checked after deployment.

## Follow-ups

- The conclusion and the video both announce **embeddings** as the next topic.
- An unknown article URL answered 500 instead of 404 on the live site: fixed with `dynamicParams = false` in the article page, to be checked once deployed.

## Related documents

- [ROADMAP.md](ROADMAP.md)
