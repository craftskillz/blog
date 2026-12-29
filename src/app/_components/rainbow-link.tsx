import { useState } from "react";

const rainbow = [
  "#ff0000",
  "#ff6600",
  "#ffcc00",
  "#33cc33",
  "#0099ff",
  "#6633cc",
  "#cc33cc",
];

// A longer word (a bare URL) may break anywhere, so that it never widens the page.
const MAX_UNBROKEN_LETTERS = 25;

const RainbowLink = ({
  text,
  link,
  target,
}: {
  text: string;
  link?: string;
  target?: string;
}) => {
  const [hovered, setHovered] = useState(false);
  // Words and the spaces between them: the link wraps between words, never inside one.
  const parts = text.split(/( +)/).filter(Boolean);
  let letterIndex = 0;

  return (
    <a
      href={link ?? "#"}
      target={target ? target : "_self"}
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
      className="no-underline"
      style={{ textDecoration: "none" }}
    >
      {parts.map((part, p) => {
        const start = letterIndex;
        letterIndex += part.length;

        if (part.startsWith(" ")) {
          return (
            <span key={p} style={{ textDecoration: hovered ? "none" : "underline" }}>
              {part}
            </span>
          );
        }

        return (
          <span
            key={p}
            className={part.length <= MAX_UNBROKEN_LETTERS ? "whitespace-nowrap" : undefined}
          >
            {part.split("").map((l, offset) => {
              const i = start + offset;
              return (
                <span
                  key={i}
                  className="inline-block"
                  style={{
                    color: hovered ? rainbow[i % rainbow.length] : "inherit",
                    textDecoration: hovered ? "none" : "underline",
                    transform: hovered ? "rotateY(360deg)" : "rotateY(0deg)",
                    transition: `transform 0.1s ease ${i * 0.07}s, color 0.1s ease ${i * 0.07}s`,
                  }}
                >
                  {l}
                </span>
              );
            })}
          </span>
        );
      })}
    </a>
  );
};

export default RainbowLink;
