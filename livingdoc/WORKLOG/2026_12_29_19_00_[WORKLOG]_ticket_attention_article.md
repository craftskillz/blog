---
**date:** 2026-12-29
**status:** To Be Validated
**description:** "Attention is all you need" rewritten as the third article of the LLM series, published with its diagrams and its YouTube video.
**tags:** worklog, ticket, blog, series, llm, attention
---

# Attention: how words exchange context

## Context

Topic of the series listed in [ROADMAP.md](ROADMAP.md). The new version replaces the older article, at the same address.

## Realization

- Article: https://www.craftskillz.com/posts/attention-is-all-you-need (commit `ac47844`).
- Video: https://youtu.be/mEloKhEydLQ, linked by the video card under the date.
- Eight diagrams, an illustration and a cover in `public/assets/blog/attention-is-all-you-need/`.
- "Un neurone, plusieurs concepts" (text and one diagram) corrected in the same commit: a token only sees itself and the previous ones.

## Choices made

- Main example "Sur le canapé dort le chat": "chat" must come after the words that give it its meaning.
- Percentages of the mix are invented, and the article says so. The directions of "chat" were measured on Qwen3-0.6B, after 12 of its 28 layers.
- Removed from the older version, still in git (`02e0fdc`): training and weights, king/queen directions, choosing the next word, the *Chain of Thought* announcement.

## Verifications

- `check_article.py` without error, `npm run build` succeeds, the nine cited links answered before publication.
- Live site: the page, its images and its sharing metadata answer.

## Follow-ups

- Check the video card on the live site after the next push.
- The video of "Un neurone, plusieurs concepts" still has the error corrected in its article: pinned comment suggested to the author.

## Related documents

- [ROADMAP.md](ROADMAP.md)
