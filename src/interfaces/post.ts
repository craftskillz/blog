import { type Author } from "./author";

export type Video = {
  url: string;
  /** Served from `public/`, 16:9. */
  thumbnail: string;
};

export type Post = {
  slug: string;
  title: string;
  date: string;
  coverImage: string;
  author: Author;
  excerpt: string;
  ogImage: {
    url: string;
  };
  /** The YouTube version of the article, once it is online. */
  video?: Video;
  content: string;
  preview?: boolean;
};
