# Lindy's Recipes

IBS safe, gluten free, and heart healthy family recipes.

**Live site:** https://mattbeas.github.io/Recipes/

This repository holds everything for the site. The site is plain pages hosted free on GitHub Pages, and it is public.

## How to add or change a recipe

Open a Claude chat, attach the recipe (a PDF, a photo, or pasted text), and say something like "add this to my recipe site." Claude has a recipe-formatter skill that cleans up the recipe, puts it in the standard format, asks which chapter it belongs in, and publishes it here. The site updates about a minute later.

If Claude says it can't reach the repository, GitHub needs to be linked: go to claude.ai/code, sign in with GitHub, and install the Claude GitHub App for the `Recipes` repository.

## What's in this repository

| Folder or file | What it is |
| --- | --- |
| `recipe-data/` | One small data file per recipe, plus `chapters.json` (the list of cookbook chapters). This is the source of truth. |
| `recipe-formatter/` | The recipe skill: the formatting rules (`SKILL.md`), the build script, and the stylesheet. This copy is the master. |
| `index.html`, `*.html`, `style.css`, `images/` | The finished website. These are generated, so don't edit them by hand; changes get overwritten the next time the site is built. |

## The format, in short

- Chapter line, title, tags, prep time (only when the recipe gives one), and a photo when there is one.
- Ingredients, then numbered steps. Recipes with several parts (cake and frosting) get a section per part.
- IBS appears on every recipe automatically. GF and Heart healthy are added per recipe.
- Quantities and units are normalized (tbsp, tsp, cup, °F), and typos are fixed. Amounts, temperatures, and times are never changed.

## Safety

The repository is public, so don't put passwords, tokens, or private notes in it. Anything committed stays in the history even after it's deleted.
