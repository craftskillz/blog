import { remark } from "remark";
import html from "remark-html";
import remarkGfm from "remark-gfm";
import type { Nodes, Root } from "mdast";

function markSourceLines(node: Nodes, { position } = node) {
  if (!position) return;
  node.data = {
    ...node.data,
    hProperties: { dataSourceLines: `${position.start.line}-${position.end.line}` },
  } as typeof node.data;
}

/** Dev server only: tells the inline editor which lines of the file each block comes from. */
function remarkSourceLines() {
  return (tree: Root) => {
    for (const node of tree.children) {
      // The site renders the content of a footnote, not the definition itself.
      if (node.type === "footnoteDefinition") node.children.slice(0, 1).forEach((child) => markSourceLines(child, node));
      else markSourceLines(node);
    }
  };
}

export default async function markdownToHtml(markdown: string) {
  const isDev = process.env.NODE_ENV === "development";
  const result = await remark().use(remarkGfm).use(isDev ? [remarkSourceLines] : []).use(html, { sanitize: false }).process(markdown);
  // remark-gfm autolinks URL-like text inside raw <a> tags, creating invalid nested anchors.
  // Fix by collapsing <a outer><a inner>text</a></a> into <a outer>text</a>.
  return result.toString().replace(/<a ([^>]+)><a [^>]*>([\s\S]*?)<\/a><\/a>/g, "<a $1>$2</a>");
}
