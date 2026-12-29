import Image from "next/image";
import { type Video } from "@/interfaces/post";

const YouTubeIcon = ({ className }: { className: string }) => (
  <svg viewBox="0 0 28 20" className={className} aria-hidden="true">
    <rect width="28" height="20" rx="5" fill="#FF0000" />
    <path d="M11 5.5v9l8-4.5z" fill="#FFFFFF" />
  </svg>
);

/** A link, not an embedded player: YouTube is only contacted when the reader clicks. */
export function VideoCard({ url, thumbnail }: Video) {
  return (
    <a
      href={url}
      target="_blank"
      rel="noopener"
      className="group mb-10 flex flex-col sm:flex-row sm:items-center overflow-hidden rounded-xl border border-gray-300 bg-white text-gray-900 no-underline shadow-sm transition-shadow duration-200 hover:shadow-lg"
    >
      <Image src={thumbnail} alt="" width={640} height={360} className="w-full shrink-0 sm:w-64" />
      <div className="flex grow items-center justify-between gap-6 px-6 py-4">
        <div>
          <p className="text-lg font-semibold leading-snug">Vous préférez regarder plutôt que lire&nbsp;?</p>
          <p className="mt-1 text-base text-gray-600 group-hover:underline">
            Cet article existe aussi en vidéo sur YouTube
          </p>
        </div>
        <YouTubeIcon className="w-14 shrink-0 transition-transform duration-200 group-hover:scale-110" />
      </div>
    </a>
  );
}
