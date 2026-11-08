# Markdown Blog -> Static HTML

This blog uses Markdown source files and generates plain HTML pages.

- Write posts in `_posts/*.md`
- Run `python scripts/build_blog.py`
- Generated output:
  - `blog.html` (post index page)
  - `posts/*.html` (one static HTML page per post)

The GitHub Pages workflow (`.github/workflows/pages.yml`) runs this generator automatically on push.

## Post format

Create files as:

`_posts/YYYY-MM-DD-title.md`

Example:

```md
---
title: "My Post"
---

Inline math: $E = mc^2$

Display math:
$$
\int_0^1 x^2\,dx = \frac{1}{3}
$$
```

## Figures

Commit images under `assets/images/` and reference them in Markdown:

```md
![Caption](/assets/images/my-figure.png)
```
