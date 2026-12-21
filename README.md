# DotMail: Gmail Dot Trick Generator

[![MIT License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

Type a Gmail username and get every valid dot variation of it (`john.doe`, `j.ohn.doe`, `johndoe`, and so on). Gmail ignores dots, so all of them reach the same inbox. Useful for signing up to several services with one Gmail account, filtering mail by alias, or testing forms.

**Coba langsung / Try it: https://dotmail.alfindigital.com**

## Features

- Generates all 2^(n-1) dot variants of a username (2 to 18 characters), shown 20 at a time with "load more".
- Optional `+tag` variants (`username+tag@gmail.com`).
- One-click copy, per-variant labels so you remember where each alias is used, CSV download, and share.
- Recent usernames and labels are kept in your browser's `localStorage`; a history page lists them.
- Dark mode with a manual toggle, plus short articles on the trade-offs of the dot trick.
- Variants are computed in your browser. The app code does not send the username to any server. The live site is hosted on Lovable, which adds its own visitor statistics script.

## Run locally

This repo uses bun (`bun.lock`).

```bash
git clone https://github.com/alfindigital/dot-mail.git
cd dot-mail
bun install
bun run dev      # http://localhost:3000
```

Other scripts: `bun run lint`, `bun run build`, `bun run test:e2e` (Playwright), `bun run validate:jsonld`.

Optional environment variables: `SITE_URL` (canonical domain for SEO) and `VITE_GA4_ID` (Google Analytics 4, off unless you set it). See `.env.example`.

## Tech stack

TanStack Start and Router, React 19, Tailwind CSS 4, shadcn/ui, Zod, Vite, TypeScript, deployable on Cloudflare Workers.

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE)
