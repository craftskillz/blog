"use client";

import { useRouter } from "next/navigation";
import { useEffect, useRef } from "react";

const SOURCE_LINES_SELECTOR = "[data-source-lines]";
const SAVE_ENDPOINT = "/api/dev/blocks";
const CONFLICT_STATUS = 409;
const INDENT = "  ";
const LINE_BREAK = "<br>";
const ENDS_WITH_BREAK_RE = /<br\s*\/?>[ \t]*$/i;
/** The `>` is there when the break was made in a quote. */
const ENDS_WITH_BREAK_AND_NEWLINE_RE = /[ \t]*<br\s*\/?>[ \t]*\n(?:>[ \t]*)?$/i;
const QUOTE_PREFIX_RE = /^\s*>\s?/;
/** A title, a list item, a table row, a code fence or a callout type: no `<br>` at the end of these lines. */
const BLOCK_MARKER_RE = /^\s*(#{1,6}\s|[-*+]\s|\d+[.)]\s|>|\||```|\[!\w+(\s+inline)?\]\s*$)/;
const FIELD_CLASSES =
  "block w-full my-4 p-3 rounded-md border-2 border-blue-600 bg-white text-gray-900 font-mono text-sm leading-relaxed outline-none resize-none overflow-hidden";
const MESSAGE_CLASSES = "mb-4 text-sm font-semibold text-rose-600";
const CONFLICT_MESSAGE =
  "Le fichier a changé depuis l'affichage : rien n'a été enregistré. Copiez votre texte, puis Échap pour recharger.";
const ERROR_MESSAGE = "L'enregistrement a échoué : rien n'a été écrit. Entrée pour réessayer, Échap pour annuler.";

type Props = {
  slug: string;
  /** The Markdown of the article, without its frontmatter. */
  content: string;
};

const isQuote = (markdown: string) => QUOTE_PREFIX_RE.test(markdown);

/**
 * In a paragraph, one line break shows on the page as `<br>`; a second one in a row starts a new paragraph.
 * Same thing in a quote or a callout, where each new line also gets its `>`.
 */
function insertLineBreak(field: HTMLTextAreaElement) {
  const { selectionStart, selectionEnd } = field;
  const inQuote = isQuote(field.value);
  const newLine = inQuote ? "\n> " : "\n";
  const before = field.value.slice(0, selectionStart);
  const fullLine = before.slice(before.lastIndexOf("\n") + 1);
  const line = inQuote ? fullLine.replace(QUOTE_PREFIX_RE, "") : fullLine;
  const previousBreak = before.match(ENDS_WITH_BREAK_AND_NEWLINE_RE);

  let inserted = `${LINE_BREAK}${newLine}`;
  if (previousBreak) {
    field.setSelectionRange(selectionStart - previousBreak[0].length, selectionEnd);
    inserted = inQuote ? `\n>${newLine}` : "\n\n";
  } else if (line.trim() === "" || ENDS_WITH_BREAK_RE.test(line) || BLOCK_MARKER_RE.test(line)) {
    inserted = newLine;
  }
  // Unlike a direct change of the value, this keeps the undo history.
  document.execCommand("insertText", false, inserted);
}

/** Dev server only: a double click on a block of the article edits its Markdown in place. */
export default function InlineEditor({ slug, content }: Props) {
  const router = useRouter();
  const contentRef = useRef(content);
  useEffect(() => {
    contentRef.current = content;
  }, [content]);

  useEffect(() => {
    let closeCurrent: (() => void) | null = null;

    function open(block: HTMLElement) {
      const [firstLine, lastLine] = (block.dataset.sourceLines ?? "").split("-").map(Number);
      const original = contentRef.current.split("\n").slice(firstLine - 1, lastLine).join("\n");
      // The attribute of a code block is on <code>: the whole <pre> has to give way.
      const shown = block.closest<HTMLElement>("pre") ?? block;

      const field = document.createElement("textarea");
      field.className = FIELD_CLASSES;
      field.value = original;
      field.setAttribute("aria-label", "Markdown du bloc");
      const message = document.createElement("p");
      message.className = MESSAGE_CLASSES;
      message.setAttribute("role", "alert");
      message.hidden = true;

      let isSaving = false;
      let isClosed = false;
      let isStale = false;
      // Leaving the field must not send a refused text again.
      let refused: string | null = null;

      function close() {
        if (isClosed) return;
        isClosed = true;
        closeCurrent = null;
        field.remove();
        message.remove();
        shown.style.removeProperty("display");
      }

      async function save(fromBlur: boolean) {
        const text = field.value.trimEnd();
        if (isSaving || isClosed || (fromBlur && text === refused)) return;
        if (text === original.trimEnd()) {
          close();
          return;
        }
        isSaving = true;
        const response = await fetch(SAVE_ENDPOINT, {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ slug, firstLine, lastLine, original, text }),
        }).catch(() => null);
        isSaving = false;
        if (response?.ok) {
          close();
          router.refresh();
          return;
        }
        refused = text;
        isStale = response?.status === CONFLICT_STATUS;
        message.textContent = isStale ? CONFLICT_MESSAGE : ERROR_MESSAGE;
        message.hidden = false;
      }

      function fit() {
        field.style.height = "auto";
        field.style.height = `${field.scrollHeight + field.offsetHeight - field.clientHeight}px`;
      }

      field.addEventListener("input", fit);
      field.addEventListener("blur", () => void save(true));
      field.addEventListener("keydown", (event) => {
        if (event.isComposing) return;
        if (event.key === "Escape") {
          event.preventDefault();
          if (isSaving) return;
          close();
          if (isStale) router.refresh();
        } else if (event.key === "Enter" && !event.shiftKey) {
          event.preventDefault();
          void save(false);
        } else if (event.key === "Enter" && (block.tagName === "P" || isQuote(original))) {
          event.preventDefault();
          insertLineBreak(field);
        } else if (event.key === "Tab" && !event.shiftKey) {
          event.preventDefault();
          document.execCommand("insertText", false, INDENT);
        }
      });

      shown.style.setProperty("display", "none");
      shown.after(field, message);
      closeCurrent = close;
      fit();
      field.focus({ preventScroll: true });
    }

    function onDoubleClick(event: MouseEvent) {
      const target = event.target as Element;
      const block = target.closest<HTMLElement>(SOURCE_LINES_SELECTOR);
      if (!block || closeCurrent) return;
      event.preventDefault();
      open(block);
    }

    document.addEventListener("dblclick", onDoubleClick);
    return () => {
      document.removeEventListener("dblclick", onDoubleClick);
      closeCurrent?.();
    };
  }, [router, slug]);

  return (
    <div className="fixed bottom-4 right-4 z-50 rounded-md bg-gray-900/80 px-3 py-1.5 text-xs text-white print:hidden">
      Mode dev : double-clic pour modifier · Entrée enregistre · Maj+Entrée va à la ligne (deux fois : nouveau paragraphe) · Échap annule
    </div>
  );
}
