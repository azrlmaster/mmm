# CLAUDE.md

## Project Overview

**mmm** is the website for Midwest Modern Marketing, an SEO, Paid, and Social Media Club.

This file is the reference guide for Claude Code sessions. Keep it up to date as the project evolves.

---

## Repository Structure

```
mmm/
├── CLAUDE.md       # This file
├── README.md       # Project description
└── LICENSE         # MIT license
```

> Update this section as directories and files are added.

---

## Tech Stack

> **Not yet decided.** Document the chosen framework, language, and tooling here once selected.

Likely candidates to evaluate:
- Static site (Astro, Hugo, Eleventy)
- React/Next.js
- Plain HTML/CSS/JS

---

## Development Commands

> Fill these in once the stack is chosen.

```bash
# Install dependencies
# TODO

# Start development server
# TODO

# Build for production
# TODO

# Run tests
# TODO

# Run linter / formatter
# TODO
```

---

## Git Workflow

- Branch naming: `feature/<short-description>`, `fix/<short-description>`
- Commit style: short imperative subject line (`Add hero section`, `Fix nav overflow`)
- PRs should target `main`
- Never force-push to `main`

---

## Code Conventions

> Expand this section as the stack is chosen.

- Prefer readability over cleverness
- Keep components/files focused — one concern per file
- Delete dead code rather than commenting it out
- No hardcoded secrets or credentials; use environment variables

---

## Content & SEO Notes

This is a marketing club site — SEO is a first-class concern:
- Pages should have meaningful `<title>` and `<meta description>` tags
- Use semantic HTML elements (`<nav>`, `<main>`, `<article>`, etc.)
- Images must have descriptive `alt` attributes
- Performance matters: aim for high Lighthouse scores

---

## Environment Variables

> Document required environment variables here as they are introduced.

```
# Example
# SITE_URL=https://midwestmodernmarketing.com
```

---

## Deployment

> Document hosting provider, deploy process, and any environment-specific config here once decided.
