# Craftskillz Blog

[Lire en français](./README.fr.md)

> Personal blog for Craftskillz, built with Next.js, Markdown, TypeScript and Tailwind CSS.

The site is published at [www.craftskillz.com](https://www.craftskillz.com). Blog posts live as Markdown files in the repository, are rendered by Next.js during the build, and are deployed automatically by Netlify when changes are pushed to `main`.

## Stack

| Area | Tool |
| --- | --- |
| Framework | Next.js |
| UI | React, Tailwind CSS |
| Content | Markdown files with front matter |
| Markdown pipeline | `gray-matter`, `remark`, `remark-gfm`, `remark-html` |
| Hosting and deployment | Netlify |
| DNS | AWS Route 53 |

## Hosting and DNS

This project is not currently deployed through Cloudflare.

The production flow is:

```mermaid
flowchart LR
    dev["Local changes"] --> push["git push origin main"]
    push --> github["GitHub repository<br/>craftskillz/blog"]
    github --> netlify["Netlify<br/>build and hosting"]
    route53["AWS Route 53<br/>DNS records"] --> domain["www.craftskillz.com"]
    netlify --> domain
    domain --> visitor["Visitor browser"]
```

AWS Route 53 manages the domain DNS records. Netlify builds, hosts and serves the Next.js site. The `www.craftskillz.com` record points to Netlify, while the apex domain redirects to `https://www.craftskillz.com/`.

There is no `netlify.toml` in this repository, so the Netlify build settings are likely configured in the Netlify dashboard.

## Local Development

Install dependencies:

```bash
npm install
```

Run the development server:

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

## Build

Create a production build:

```bash
npm run build
```

Start the production server locally:

```bash
npm run start
```

## Publishing

To publish a change:

```bash
npm run build
git status
git add .
git commit -m "Update blog"
git push origin main
```

Netlify should then detect the push to `main`, run the configured build, and deploy the updated site.

## Content

Posts are stored in [`_posts`](./_posts). Each Markdown file represents one blog post and includes front matter for metadata such as title, excerpt, cover image, author and date.

Static assets live in [`public`](./public), including post images, author images, Open Graph images and favicons.

## Project Structure

```text
.
├── _posts/                 # Markdown blog posts
├── public/                 # Static assets served at the site root
├── src/app/                # Next.js App Router pages and components
├── src/interfaces/         # TypeScript content types
├── src/lib/                # Markdown and post loading helpers
├── package.json            # npm scripts and dependencies
└── README.fr.md            # French README
```

## Useful Commands

| Command | Purpose |
| --- | --- |
| `npm run dev` | Start the local development server |
| `npm run build` | Build the production site |
| `npm run start` | Start the built site locally |

## Notes

- The default branch is `main`.
- The Git remote is `git@github.com:craftskillz/blog.git`.
- The domain is managed by AWS Route 53.
- The site is hosted and deployed by Netlify.
