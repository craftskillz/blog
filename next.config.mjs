import { PHASE_DEVELOPMENT_SERVER } from "next/constants.js";

const PAGE_EXTENSIONS = ["tsx", "ts", "jsx", "js"];

/**
 * Files named `*.dev.ts` (for example `route.dev.ts`) are routes of the dev server only:
 * `next build` does not recognize them, so they are never published.
 */
export default function nextConfig(phase) {
  const isDevServer = phase === PHASE_DEVELOPMENT_SERVER;
  return {
    pageExtensions: isDevServer ? ["dev.ts", ...PAGE_EXTENSIONS] : PAGE_EXTENSIONS,
  };
}
