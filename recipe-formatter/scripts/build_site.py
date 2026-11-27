#!/usr/bin/env python3
"""Build the recipe site: one HTML page per recipe JSON file, plus an index page.

Usage: python3 build_site.py --data recipe-data --out site

Standard library only. Safe to re-run; it overwrites the generated pages and
style.css in the output folder and leaves images alone.
"""

import argparse
import json
import re
import shutil
import sys
from html import escape
from pathlib import Path

# Change these two values to rename the site or alter the site-wide tags.
SITE_TITLE = "Lindy’s Recipes"
SITE_SUBTITLE = "IBS safe, gluten free, & heart healthy"
DEFAULT_TAGS = ["IBS"]

ASSETS = Path(__file__).resolve().parent.parent / "assets"

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="style.css">
</head>
<body>
<main>
{body}
</main>
</body>
</html>
"""


def e(text):
    return escape(str(text), quote=True)


def slugify(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def all_tags(recipe):
    tags = []
    for tag in DEFAULT_TAGS + recipe.get("tags", []):
        if tag not in tags:
            tags.append(tag)
    return tags


def tags_html(recipe):
    tags = all_tags(recipe)
    if not tags:
        return ""
    items = "".join(f"<li>{e(t)}</li>" for t in tags)
    return f'<ul class="tags">{items}</ul>'


def chapter_label(chapter):
    return f"Chapter {chapter['id']}: {chapter['name']}"


def chapter_anchor(chapter):
    return "chapter-" + re.sub(r"[^a-z0-9]+", "-", chapter["id"].lower()).strip("-")


def load_chapters(data_dir):
    path = data_dir / "chapters.json"
    if not path.exists():
        sys.exit(f"Missing {path}: list the chapters as [{{\"id\": \"4\", \"name\": \"...\"}}]")
    return json.loads(path.read_text(encoding="utf-8"))


def validate(recipe, source, chapter_ids):
    problems = []
    if not recipe.get("title"):
        problems.append("missing title")
    if recipe.get("chapter") not in chapter_ids:
        problems.append(
            f"chapter {recipe.get('chapter')!r} is not in chapters.json "
            f"(known: {', '.join(chapter_ids)})"
        )
    parts = recipe.get("parts")
    if not parts:
        problems.append("no parts")
    else:
        for i, part in enumerate(parts, 1):
            if not part.get("ingredients"):
                problems.append(f"part {i} has no ingredients")
            if not part.get("steps"):
                problems.append(f"part {i} has no steps")
        if len(parts) > 1 and any(not p.get("name") for p in parts):
            problems.append("multi-part recipes need a name on every part")
    if problems:
        sys.exit(f"{source}: " + "; ".join(problems))


def render_part(part, multi):
    ing = "".join(f"<li>{e(i)}</li>" for i in part["ingredients"])
    steps = "".join(f"<li>{e(s)}</li>" for s in part["steps"])
    h_in, h_st = ("h3", "h3") if multi else ("h2", "h2")
    heading = f"<h2>{e(part['name'])}</h2>\n" if multi else ""
    section_class = "part" if multi else "single"
    return (
        f'<section class="{section_class}">\n{heading}'
        f'<{h_in}>Ingredients</{h_in}>\n<ul class="ingredients">{ing}</ul>\n'
        f'<{h_st}>Steps</{h_st}>\n<ol class="steps">{steps}</ol>\n'
        f"</section>"
    )


def render_extra(heading, paragraphs):
    if not paragraphs:
        return ""
    body = "".join(f"<p>{e(p)}</p>" for p in paragraphs)
    return f'<section class="notes">\n<h2>{heading}</h2>\n{body}\n</section>'


def render_recipe(recipe, chapters_by_id):
    chapter = chapters_by_id[recipe["chapter"]]
    parts = recipe["parts"]
    multi = len(parts) > 1
    out = [
        f'<nav class="site-bar"><a class="back" href="index.html">&larr; {e(SITE_TITLE)}</a></nav>'
    ]
    out.append('<article class="recipe">\n<header>')
    out.append(
        f'<p class="chapter"><a href="index.html#{chapter_anchor(chapter)}">'
        f"{e(chapter_label(chapter))}</a></p>"
    )
    out.append(f"<h1>{e(recipe['title'])}</h1>")
    out.append(tags_html(recipe))
    if recipe.get("prep_time"):
        out.append(f'<p class="meta">Prep time: {e(recipe["prep_time"])}</p>')
    out.append("</header>")
    photo = recipe.get("photo")
    if photo:
        out.append(
            f'<figure class="photo"><img src="{e(photo["src"])}" '
            f'alt="{e(photo.get("alt", ""))}"></figure>'
        )
    out.extend(render_part(p, multi) for p in parts)
    out.append(render_extra("Variations", recipe.get("variations")))
    out.append(render_extra("Notes", recipe.get("notes")))
    out.append("</article>")
    body = "\n".join(x for x in out if x)
    return PAGE.format(title=f"{e(recipe['title'])} &ndash; {e(SITE_TITLE)}", body=body)


def render_index_item(r):
    thumb = ""
    if r.get("photo"):
        thumb = f'<img src="{e(r["photo"]["src"])}" alt="" loading="lazy">'
    sub = " &middot; ".join(
        [e(t) for t in all_tags(r)]
        + ([f"Prep {e(r['prep_time'])}"] if r.get("prep_time") else [])
    )
    return (
        f'<li><a href="{e(r["slug"])}.html">{thumb}<span>'
        f'<span class="name">{e(r["title"])}</span>'
        f'<span class="sub">{sub}</span></span></a></li>'
    )


def render_index(recipes, chapters):
    sections = []
    for ch in chapters:  # chapters.json order is the display order
        in_chapter = [r for r in recipes if r["chapter"] == ch["id"]]
        if not in_chapter:
            continue  # don't show empty chapters
        items = "\n".join(render_index_item(r) for r in in_chapter)
        sections.append(
            f'<section class="chapter-group" id="{chapter_anchor(ch)}">\n'
            f'<h2 class="chapter-heading">{e(chapter_label(ch))}</h2>\n'
            f'<ul class="recipe-list">\n{items}\n</ul>\n</section>'
        )
    body = (
        f'<h1 class="site-title">{e(SITE_TITLE)}</h1>\n'
        f'<p class="subtitle">{e(SITE_SUBTITLE)}</p>\n' + "\n".join(sections)
    )
    return PAGE.format(title=e(SITE_TITLE), body=body)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", default="recipe-data", help="folder of recipe .json files")
    ap.add_argument("--out", default="site", help="folder to write the site into")
    args = ap.parse_args()

    data_dir, out_dir = Path(args.data), Path(args.out)
    chapters = load_chapters(data_dir)
    chapters_by_id = {c["id"]: c for c in chapters}
    files = [f for f in sorted(data_dir.glob("*.json")) if f.name != "chapters.json"]
    if not files:
        sys.exit(f"No .json recipes found in {data_dir}")

    recipes = []
    for f in files:
        recipe = json.loads(f.read_text(encoding="utf-8"))
        recipe.setdefault("slug", slugify(recipe.get("title", f.stem)))
        validate(recipe, f.name, list(chapters_by_id))
        recipes.append(recipe)
    recipes.sort(key=lambda r: r["title"].lower())

    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ASSETS / "style.css", out_dir / "style.css")
    for r in recipes:
        (out_dir / f"{r['slug']}.html").write_text(render_recipe(r, chapters_by_id), encoding="utf-8")
        if r.get("photo") and not (out_dir / r["photo"]["src"]).exists():
            print(f"warning: {r['slug']}: photo not found at {out_dir / r['photo']['src']}")
    (out_dir / "index.html").write_text(render_index(recipes, chapters), encoding="utf-8")
    print(f"Built {len(recipes)} recipe(s) into {out_dir}/")


if __name__ == "__main__":
    main()
