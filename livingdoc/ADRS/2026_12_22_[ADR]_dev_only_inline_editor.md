---
**date:** 2026-12-22
**status:** To be validated
**description:** Articles can be edited in the page with the dev server only; routes named `*.dev.ts` are never part of the production build.
**tags:** architecture, editor, dev-only, nextjs, articles
---

# Dev-only inline editor

## Context

The author reviews articles in the local site and wants to correct the text there, without asking an AI for each change. The published site must contain no trace of an editor.

## Decision

- `next.config.mjs` adds `dev.ts` to `pageExtensions` for the dev server only. A route named `route.dev.ts` does not exist for `next build`. **Any future dev-only route follows this naming.**
- `src/app/api/dev/blocks/route.dev.ts` writes a block. It accepts only local requests of the same origin, and refuses (409) when the lines of the file are no longer those the page showed.
- `src/app/_components/dev/inline-editor.tsx` is imported by the article page only when `NODE_ENV` is `development`.
- In development, `markdownToHtml` marks each top-level block with its lines (`data-source-lines`).
- The editor shows raw Markdown, not formatted text: no HTML to Markdown conversion, so the file holds exactly what was typed.
- In a paragraph, Shift+Enter inserts `<br>` and a line break, visible in the field; a second one in a row replaces them with a blank line (new paragraph). Quotes and callouts do the same and add the `>` of each new line. In every other block (code, list, table, title) it inserts a plain line break.

## Consequences

- The title, the excerpt and the content of images are not editable in the page.
- To check a change: `npm run build`, then search `.next` (without `.next/dev`) for `api/dev/blocks`; nothing must be found.
