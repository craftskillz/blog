---
**date:** 2026-12-29
**status:** To Be Validated
**description:** Second article of the LLM series, "Des tokens aux vecteurs", published with its diagrams and its YouTube video.
**tags:** worklog, ticket, blog, series, llm, embeddings
---

# Embeddings: from tokens to vectors

## Context

Second topic of the series listed in [ROADMAP.md](ROADMAP.md).

## Realization

- Article: https://www.craftskillz.com/posts/from-tokens-to-vectors (commit `02e0fdc`).
- Video: https://youtu.be/xCe11dSXkFQ, linked by the video card under the date (commit `176052c`).
- Six diagrams and a cover in `public/assets/blog/from-tokens-to-vectors/`.

## Choices made

- Similarities were measured on the published embedding tables of GPT-2 and Qwen3-0.6B.

## Verifications

- `check_article.py` without error, `npm run build` succeeds, cited links answered before publication.
- Live site: the page, its images, its sharing metadata and its video link answer.

## Related documents

- [ROADMAP.md](ROADMAP.md)
