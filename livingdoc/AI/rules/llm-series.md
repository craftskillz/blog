---
id: llm-series
title: Conventions of the "how LLMs work" series
severity: required
description: Each article of the series explains one small concept, starting from the basics, with the level, layout and diagrams of "Un neurone, plusieurs concepts", and ends with a YouTube voice script.
tags: ["blog", "series", "llm", "popularization", "diagrams", "youtube", "script"]
appliesTo: ["_drafts/**/*.md", "_posts/**/*.md", "public/assets/blog/**"]
---

This rule applies to the articles of the series that explains how LLMs work, not to the other articles of the blog. It completes the `craftskillz-blog` skill (voice, footnotes, publication) and the `cover-images` rule (covers); it does not repeat them.

## Scope of the series

- **One small concept per article**, easy to grasp. If a second concept needs its own explanation, it belongs in another article.
- **Start from the beginning**: the tokenizer comes first.
- **The author chooses the topics and their order.** The list in `livingdoc/WORKLOG/ROADMAP.md` is indicative: never start an article from it without the author's request.
- Do not rely on a concept the series has not explained yet. If it cannot be avoided, explain it in one sentence.
- "Un neurone, plusieurs concepts" was published before the series and is more advanced than its first articles: it is the model for form and level, not the starting point.

## Reference article

`_posts/one-neuron-many-concepts.md`. The author judged its images, layout, level of complexity and popularization right. Reread it before drafting an article of the series.

What to reproduce:

- a short introduction that starts from a question or a common belief, then announces a step-by-step explanation;
- the author's own questioning stays in the introduction; the body explains the subject directly;
- one idea per `##` section, with a title that states what the section brings;
- a concrete example, with small numbers when there is a calculation, before the general mechanism;
- almost no formulas; the exact detail goes in a footnote;
- real orders of magnitude (GPT-3, for example), with their source;
- simplifications and limits stated openly;
- a final section "Ce qu'il faut en retenir", then an opening.

Its length (about 2,400 words without the notes) is not a target: a smaller concept makes a shorter article.

## Line breaks

The author uses `<br>` at the end of a line to break inside a paragraph, and chose to keep it (no `remark-breaks`, no trailing `\`). Leave the existing ones in place, even though `check_article.py` reports a warning.

## Diagrams

The author considers these conventions essential. **Reference image**, which the author described as exactly what they had in mind: `public/assets/blog/from-words-to-tokens/vous_chatbot_llm.svg`. Look at it before drawing. `aller_retour_mots_nombres.svg` and `table_tokens_nombres.svg`, in the same folder, apply it to a round trip and to a table. The diagrams of `public/assets/blog/one-neuron-many-concepts/` show the same style.

**When**

- A diagram for each mechanism that is easier to see than to read; none for decoration.
- Data shown to the reader (numbers, vectors, tokens) is an image in this style, never a code block.

**Content**

- Only the essential: no title or label that repeats the sentence around the image. The author removed such titles and labels twice. Without a title, crop the `viewBox` so that no empty band remains.
- Show the whole path, not a part of it: for example words, then tokens, then numbers. Numbered panels ("1. Des mots", "2. Des tokens", "3. Des nombres"), each with a short grey subtitle, linked by arrows.
- Actors as simple, friendly line icons: a blue person for the reader, a grey smiling speech bubble for the chatbot, an orange brain for the LLM. Reuse these drawings from the reference image.
- Keep the same example and the same values from one image to the next, so that the reader recognizes them.
- **Simplification stated in the image**: when the diagram bends reality to stay simple, say so in a small grey line at the bottom of the image (11 px, `#5F5E59`, centered), not in the text of the article.

**Tokens and numbers**

- Tokens look like the output of a tokenizer tool: the sentence in a monospace font, each token highlighted with its own pastel color, side by side, the space included in the token that follows it. Colors in rotation: `#D5C8F5`, `#C4EBCB`, `#FBDD9B`, `#F8C1BE`, `#B5DDF3`.
- The split is a real one, computed with a tokenizer (`tiktoken`), never invented.
- Vectors: a grid of blue rounded cells, positive and negative values with three decimals and a French decimal comma, and "…" at the end of the rows.

**Technical style**

- Hand-written SVG, `width="100%"`, `viewBox` 680 wide, white background rectangle, font `system-ui, -apple-system, 'Segoe UI', sans-serif`; monospace: `ui-monospace, Menlo, Consolas, monospace`.
- Text from 11 to 13 px, 15 px for an example sentence or a title that is really needed; everything in French.
- Light rounded panels (`#F7F6F2`, border `#E2E0D8`); a pale blue box (`#E6EEF8` or close) for an idea to remember; dashed light grey lines (`#C9C7BF`) to link an actor to its panel.
- Blue (`#3B6FB6`, text `#2D5A99`, fill `#E6EEF8`) for the data; orange (`#D9772B`, text `#B35F1E`, fill `#FBEFE6`) for what acts or must be noticed; black and greys (`#141413`, `#3D3D3A`, `#5F5E59`) for the rest. Another color only if it carries a meaning, as for tokens.
- Alt text that tells what the diagram shows.
- Render the SVG and look at it before delivering it: no overlap, no cut text.

## YouTube voice script

Once the author has approved the article, write the script for the video recording. The article is not finished without it.

- **Model**: `Script voix.md` in `06_Video_Animation/myStudio/living-documentation-visual-studio-starter/4 My Videos/2026-12-20 Un neurone plusieurs concepts (version longue)/`. That studio is outside this repository and has its own `CLAUDE.md`: read it, `1 My Style/My Rules.md` and `1 My Style/VOICE.md` before writing.
- **Location**: `Script voix.md`, in a new folder of `4 My Videos/` named `<yyyy-mm-dd> <Video name>`. Never in `_posts/`.
- **Spoken text, not a copy of the article**: short sentences, one line per breath, "…" for a pause.
- **One recording per chapter** (`## 00 · Ouverture`, `## 01 · Intro`…), usually one per section of the article, so that a mistake means redoing one chapter only.
- The opening must welcome a beginner: the first video was found too abrupt until tokens and embeddings were introduced.
- Numbers written as they are said ("deux virgule cinq"); what only a diagram shows is put into words.
- The last chapter gives what to remember, announces the next video only if the author has chosen it, and points to craftskillz.com.
- End the file with recording tips: words to spell out, pauses to mark.
- The script covers the voice only. Scenes, chapters, title and description are made in the studio, with its own process.

## Link to the video

Once the video is public, add it to the frontmatter of the article: a card with the thumbnail then shows under the date. Save the thumbnail as `video.jpg` (640×360) in the assets of the article. No callout in the text.

```yaml
video:
  url: "https://youtu.be/<id>"
  thumbnail: "/assets/blog/<slug>/video.jpg"
```

## Links between articles

- The introduction refers to the previous article of the series, and the conclusion opens onto the next.
- **Never name the next article unless the author has confirmed it**: a published promise is a commitment. "Attention is all you need" and "Un neurone, plusieurs concepts" both already announce *Chain of Thought*.
