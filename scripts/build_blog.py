#!/usr/bin/env python
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import re

import markdown


ROOT = Path(__file__).resolve().parent.parent
POSTS_SRC = ROOT / "_posts"
POSTS_OUT = ROOT / "posts"
BLOG_OUT = ROOT / "blog.html"
CSS_BLOG = "assets/css/style.css"
CSS_POST = "../assets/css/style.css"
MATHJAX_CONFIG = """
  <script>
    window.MathJax = {
      tex: {
        inlineMath: [["$", "$"], ["\\\\(", "\\\\)"]],
        displayMath: [["$$", "$$"], ["\\\\[", "\\\\]"]]
      },
      options: {
        skipHtmlTags: ["script", "noscript", "style", "textarea", "pre", "code"]
      }
    };
  </script>
  <script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js" defer></script>
"""


@dataclass
class Post:
  src_path: Path
  slug: str
  title: str
  date: datetime
  summary: str
  body_markdown: str


def parse_front_matter(text: str) -> tuple[dict[str, str], str]:
  if not text.startswith("---\n"):
    return {}, text

  end = text.find("\n---\n", 4)
  if end == -1:
    return {}, text

  raw = text[4:end].strip().splitlines()
  body = text[end + 5 :]
  data: dict[str, str] = {}
  for line in raw:
    if ":" not in line:
      continue
    key, value = line.split(":", 1)
    data[key.strip()] = value.strip().strip('"').strip("'")
  return data, body


def parse_post(path: Path) -> Post:
  text = path.read_text(encoding="utf-8")
  front_matter, body = parse_front_matter(text)

  match = re.match(r"(\d{4}-\d{2}-\d{2})-(.+)\.md$", path.name)
  if not match:
    raise ValueError(f"Post filename must match YYYY-MM-DD-slug.md: {path.name}")

  date = datetime.strptime(match.group(1), "%Y-%m-%d")
  slug = match.group(2)
  title = front_matter.get("title") or slug.replace("-", " ").title()
  summary = front_matter.get("summary") or extract_summary(body)

  return Post(src_path=path, slug=slug, title=title, date=date, summary=summary, body_markdown=body)


def format_date(date: datetime) -> str:
  return date.strftime("%B %d, %Y").replace(" 0", " ")


def rewrite_root_asset_links(html: str) -> str:
  # Make /assets/... links work from posts/*.html when opened directly.
  html = re.sub(r'(src=")/assets/', r'\1../assets/', html)
  html = re.sub(r"(src=')/assets/", r"\1../assets/", html)
  html = re.sub(r'(href=")/assets/', r'\1../assets/', html)
  html = re.sub(r"(href=')/assets/", r"\1../assets/", html)
  return html


def strip_markdown_inline(text: str) -> str:
  text = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", text)
  text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
  text = re.sub(r"`([^`]+)`", r"\1", text)
  text = re.sub(r"(\*\*|__|\*|_)", "", text)
  text = re.sub(r"\$([^$]+)\$", r"\1", text)
  return " ".join(text.split()).strip()


def extract_summary(markdown_body: str, limit: int = 180) -> str:
  for raw_line in markdown_body.splitlines():
    line = raw_line.strip()
    if not line:
      continue
    if line.startswith("#"):
      continue
    if line.startswith("```"):
      continue
    if line.startswith("$$"):
      continue
    if line.startswith("!["):
      continue
    if line.startswith("- ") or line.startswith("* "):
      continue
    cleaned = strip_markdown_inline(line)
    if cleaned:
      if len(cleaned) <= limit:
        return cleaned
      return cleaned[: limit - 1].rstrip() + "..."
  return "Read the full post for details."


def render_post(post: Post) -> str:
  html_body = markdown.markdown(
    post.body_markdown,
    extensions=["fenced_code", "tables", "sane_lists"],
  )
  html_body = rewrite_root_asset_links(html_body)
  return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{post.title}</title>
  <link rel="stylesheet" href="{CSS_POST}" />
</head>
<body>
  <main class="container">
    <p><a href="../blog.html">Back to Blog</a></p>
    <h1>{post.title}</h1>
    <p class="post-date">{format_date(post.date)}</p>
    {html_body}
  </main>
{MATHJAX_CONFIG}
</body>
</html>
"""


def render_blog(posts: list[Post]) -> str:
  items = []
  for post in posts:
    items.append(
      "      <li>\n"
      f'        <h2><a href="posts/{post.slug}.html">{post.title}</a></h2>\n'
      f'        <p class="post-date">{format_date(post.date)}</p>\n'
      f'        <p class="post-summary">{post.summary}</p>\n'
      f'        <p><a href="posts/{post.slug}.html">Read full post</a></p>\n'
      "      </li>"
    )
  post_list = "\n".join(items)
  return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Blog</title>
  <link rel="stylesheet" href="{CSS_BLOG}" />
</head>
<body>
  <main class="container">
    <h1>Blog</h1>
    <ul class="post-list">
{post_list}
    </ul>
  </main>
</body>
</html>
"""


def main() -> None:
  POSTS_OUT.mkdir(exist_ok=True)
  posts = sorted((parse_post(path) for path in POSTS_SRC.glob("*.md")), key=lambda p: p.date, reverse=True)

  for post in posts:
    out_path = POSTS_OUT / f"{post.slug}.html"
    out_path.write_text(render_post(post), encoding="utf-8")

  BLOG_OUT.write_text(render_blog(posts), encoding="utf-8")
  print(f"Generated {len(posts)} post pages and {BLOG_OUT.name}.")


if __name__ == "__main__":
  main()
