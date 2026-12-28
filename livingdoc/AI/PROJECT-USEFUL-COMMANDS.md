# PROJECT-USEFUL-COMMANDS

This file describes the commands that are actually useful for working on the project. It must help an AI choose the right verification without guessing.

It must stay up to date. A wrong command is more costly than a missing command.

## Maintenance Rule

The AI must propose an update to this file when a task:

- adds, removes, or renames a development script;
- changes the package manager;
- changes the build, test, lint, or formatting command;
- introduces a required setup step;
- reveals that a documented command no longer works.

Before adding a command, verify that it really exists in `package.json`, a Makefile, a script, or the project documentation.

## Package Manager

```text
npm
```

The repository contains a `package-lock.json`: use `npm`.

## Installation

| Command | When to use it | Notes |
|---|---|---|
| `npm install` | After clone or dependency changes | No `.env` file is required. |

## Local Development

| Command | Effect | Notes |
|---|---|---|
| `npm run dev` | Starts the Next.js dev server (Turbopack) on `http://localhost:3000` | Articles are served at `/posts/<slug>`; changes to Markdown files reload live. |
| `npm start` | Serves the production build | Run `npm run build` first. |

### Previewing a draft

The site never reads `_drafts/`. To see a draft rendered as on the site, link it into `_posts/` and hide the link from git:

```bash
ln -s ../_drafts/<slug>.md _posts/<slug>.md
echo '/_posts/<slug>.md' >> .git/info/exclude
npm run dev
# open http://localhost:3000/posts/<slug>
```

Before publishing, remove the link **and** its line in `.git/info/exclude`, otherwise git silently ignores the published article.

### Editing an article in the page

With `npm run dev` only, a double click on a block of an article (paragraph, heading, list, table, callout, footnote, image) opens its Markdown in place. Enter or leaving the field saves, Shift+Enter adds a line, Escape cancels, an empty field removes the block. The file is written directly (`_drafts/` through the link). See `livingdoc/ADRS/2026_12_22_[ADR]_dev_only_inline_editor.md`.

**The author edits drafts this way: read the file again before changing an article.**

**Never commit or push a draft in `_posts/`**: every file in `_posts/` goes live on the next push to `main`.

## Quality

| Command | Effect | When to run it |
|---|---|---|
| `npm run build` | Builds the Next.js site | The only proof that the site builds with an article; run before publishing. |

There is no test, lint, or format script in `package.json`.

For articles, the `craftskillz-blog` skill provides `python3 .claude/skills/craftskillz-blog/scripts/check_article.py <article>` (frontmatter, assets, footnotes, callouts, editorial conventions) and `scripts/tags.py` (lists `<# … #>` directives).

## Videos (myStudio)

Videos made from articles are built in the author's Remotion studio, outside this repository:

`/Users/ymedaghri/Documents/Repositories/Medaghri-Alaoui-Repositories/06_Video_Animation/myStudio/video-studio-starter`

From the blog, the `craftskillz-blog` skill (`<# generate-video #>`, reference `video.md`) only prepares a video: `Plan.md`, `Script voix.md` and the article's visuals in a new folder of `4 My Videos/`. The studio's own Claude Code session builds and renders it (run its commands inside `engine/studio/`). The studio has 16:9 blocks since 2026-12-20 (`WIDE`, `Split`, `ChapterCard`, `ProgressLine`, `Picture fit="contain"`; test sheet `npx remotion still WideTest …`).

## Dangerous Or Costly Commands

| Command | Risk | Rule |
|---|---|---|
| `git push` to `main` | Netlify deploys the site; every file in `_posts/` goes live | Only the author pushes. Never push on the AI's own initiative. |

## Notes For AI

- Run the smallest useful verification before finishing.
- If a command fails, report the exact command, the symptom, and the most likely hypothesis.
- Do not invent scripts: if a command is missing, say so and propose adding it.
