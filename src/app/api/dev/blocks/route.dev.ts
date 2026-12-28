import fs from "fs";
import matter from "gray-matter";
import { join } from "path";

// Dev server only: `next build` ignores `*.dev.ts` routes (see next.config.mjs).

const SLUG_RE = /^[a-z0-9-]+$/;
const LOCAL_HOST_RE = /^(localhost|127\.0\.0\.1|\[::1\])(:\d+)?$/;

type BlockEdit = {
  slug: string;
  firstLine: number;
  lastLine: number;
  /** The lines as the page showed them: refuses to write over a file changed since. */
  original: string;
  text: string;
};

function isBlockEdit(value: unknown): value is BlockEdit {
  const edit = value as BlockEdit | null;
  return (
    typeof edit === "object" && edit !== null &&
    typeof edit.slug === "string" && SLUG_RE.test(edit.slug) &&
    Number.isInteger(edit.firstLine) && Number.isInteger(edit.lastLine) &&
    edit.firstLine >= 1 && edit.lastLine >= edit.firstLine &&
    typeof edit.original === "string" && typeof edit.text === "string"
  );
}

/** Another site open in the browser must not be able to write in the articles. */
function isLocalRequest(request: Request): boolean {
  const host = request.headers.get("host") ?? "";
  const origin = request.headers.get("origin");
  return LOCAL_HOST_RE.test(host) && origin !== null && URL.canParse(origin) && new URL(origin).host === host;
}

export async function PUT(request: Request) {
  if (process.env.NODE_ENV !== "development" || !isLocalRequest(request)) {
    return new Response(null, { status: 403 });
  }
  const edit: unknown = await request.json().catch(() => null);
  if (!isBlockEdit(edit)) return new Response(null, { status: 400 });

  // A draft previewed through a symbolic link is written in `_drafts/`.
  const path = join(process.cwd(), "_posts", `${edit.slug}.md`);
  if (!fs.existsSync(path)) return new Response(null, { status: 404 });

  const file = fs.readFileSync(path, "utf8");
  const { content } = matter(file);
  if (!file.endsWith(content)) return new Response(null, { status: 422 });
  const frontmatter = file.slice(0, file.length - content.length);

  const lines = content.split("\n");
  const start = edit.firstLine - 1;
  if (lines.slice(start, edit.lastLine).join("\n") !== edit.original) {
    return new Response(null, { status: 409 });
  }

  const isRemoved = edit.text.trim() === "";
  const isFollowedByBlank = lines[edit.lastLine]?.trim() === "";
  const removedCount = edit.lastLine - start + (isRemoved && isFollowedByBlank ? 1 : 0);
  lines.splice(start, removedCount, ...(isRemoved ? [] : edit.text.split("\n")));

  fs.writeFileSync(path, frontmatter + lines.join("\n"));
  return new Response(null, { status: 204 });
}
