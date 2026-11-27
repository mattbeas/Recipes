---
name: recipe-formatter
description: Convert messy recipes (PDFs, pasted text, photos of recipe cards) into the family recipe website's consistent format. Produces a structured recipe data file, then builds the HTML recipe page and the index page. Use this whenever the user shares a recipe to add, reformat, clean up, or standardize for the recipe site, even if they only say "here's another one" or attach a recipe file without saying what to do with it.
---

# Recipe formatter

Turns one messy recipe into a clean, consistent page on a small friends-and-family recipe site. The site is mobile-first and static: one HTML page per recipe, one shared stylesheet, one index page. Every recipe goes through the same pipeline so the site feels like one cookbook rather than a pile of different documents.

The pipeline is: **get the repo → read the source → write `recipe-data/<slug>.json` → build → check against the source → publish.** The JSON file is the single source of truth. Never hand-write the HTML, because the build script is what keeps every page identical.

## Where everything lives

Everything lives in the GitHub repository `mattbeas/Recipes`, so no chat or session holds anything the next one needs. The live site is https://mattbeas.github.io/Recipes/, served by GitHub Pages from the repo root.

- `recipe-data/` holds one `.json` file per recipe plus `chapters.json`. This is the source of truth.
- `recipe-formatter/` is this skill: `SKILL.md`, `scripts/build_site.py`, and `assets/style.css`. This copy in the repo is the master. The installed skill is only a short bootstrap that points here.
- The repo root holds the generated site (`index.html`, one `.html` per recipe, `style.css`, `images/`). Never edit these by hand; the build overwrites them.
- `README.md` explains the layout for the humans who use the site.

The repo is public. Never commit passwords, tokens, personal notes, or the user's source PDFs.

## Workflow

1. **Get the repo.** Call `add_repo` for owner `mattbeas`, repo `Recipes`, access `push`, then run the clone command it returns (one clone, generous timeout). If it says the GitHub account isn't linked, tell the user to link it at claude.ai/code (sign in with GitHub) and install the Claude GitHub App on their account for the `Recipes` repository, then try again. If a clone already exists, run `git pull` in it first so you build on the latest version, since the user or someone else may have changed it.

   **If `add_repo` is blocked by a permission check** (a denial, which is different from "GitHub account isn't linked"), don't retry in a loop and don't look for a workaround. Stop and tell the user, in plain words: "I need your approval to attach mattbeas/Recipes with push access so I can publish. If a permission prompt appeared, approve it and then say 'try again'. If you didn't see a prompt, reply with this sentence and I'll try once more: *I authorize you to attach mattbeas/Recipes with push access and to commit and push recipe changes to main.*" Once they reply, call `add_repo` exactly once more. If it's blocked again, finish steps 2 to 5 anyway, hand the changed files to the user, and say plainly that nothing was published and why.
2. Read the source recipe completely (PDF text, pasted text, or image). If it includes a photo, extract it (see Photos).
3. Confirm the chapter (see the schema). Then write `recipe-data/<slug>.json` in the clone, following the schema below and the formatting rules. The slug is the lowercase, hyphenated title (`cornmeal-scones`). To change an existing recipe, edit its file instead of making a new one.
4. Build from the clone's root: `python3 recipe-formatter/scripts/build_site.py --data recipe-data --out .`. This rewrites every recipe page, the index page, and `style.css`. It's safe to re-run at any time.
5. Check your work against the source, line by line: every ingredient present with the same amount, every step present, temperatures and times unchanged. Normalizing wording is expected; changing a number is a bug. Also run `git status` and confirm only the files you meant to change moved.
6. **Publish.** Commit and push to `main`. Use `git -c user.name=<github-username> -c user.email=<github-username>@users.noreply.github.com` so the user's real email isn't recorded, and end the commit message with the attribution lines the session asks for. If the push is rejected because the remote moved, `git pull --rebase` and push again. Don't force-push.
7. GitHub Pages republishes in about a minute. Fetch https://mattbeas.github.io/Recipes/ and confirm the new or changed recipe appears.
8. Tell the user briefly what you did beyond the silent fixes (anything flagged, anything you were unsure about). Don't recap every typo fix.

If publishing isn't possible (no repo access, say), still finish steps 2 to 5, send the changed files to the user, and say plainly that nothing was published and why.

## Schema

```json
{
  "title": "Carrot Cake",
  "slug": "carrot-cake",
  "chapter": "5.1",
  "tags": [],
  "prep_time": null,
  "photo": null,
  "parts": [
    {
      "name": "Cake",
      "ingredients": ["2 cups sugar", "1 cup walnuts, chopped"],
      "steps": ["Preheat the oven to 350°F."]
    }
  ],
  "variations": ["Not IBS-safe version: ..."],
  "notes": []
}
```

- `chapter`: the chapter id from `recipe-data/chapters.json` (for example `"4"` or `"5.1"`). The recipes come from a family cookbook with a fixed list of chapters, and the home page groups recipes by chapter, in the order the file lists them. Ask the user which chapter a recipe belongs in if the source doesn't say; never guess. The build stops with a clear message if a recipe's chapter isn't in the file. To add a chapter, add one line to `chapters.json` (`{"id": "6", "name": "Pies and Pastries"}`). Chapter names keep the cookbook's wording, with commas added and spelling fixed (it's "Tortes", not "Torts"); the site shows them as "Chapter 4: Breads, Biscuits, and Muffins" so a printed version can use the same labels.
- `tags`: per-recipe tags such as `"GF"` and `"Heart healthy"`. Site-wide default tags (currently IBS) are added by the build script, so don't repeat them here.
- `prep_time`: a string like `"15 min"`, or `null` when the source doesn't give one.
- `photo`: `{"src": "images/<slug>.jpg", "alt": "..."}` or `null`.
- `parts`: a single-part recipe has one part with `"name": null`. Multi-part recipes (cake and frosting, sauce and noodles) get one part per component, each with its own ingredients and steps.
- `variations`: alternative versions of the recipe, one paragraph each. `notes`: anything else worth saying after the steps. Both are optional; use `[]` when empty.

## Formatting rules

The user approved these on real recipes. The reasons are included so you can handle cases the rules don't cover.

**Fix silently, don't flag.** Normalizing is the whole point of the project, and asking about each typo would make the user do the work this skill exists to save.
- Units: `tbsp`, `tsp`, `cup`/`cups`, `oz`, `lb`, `g`, `ml`. So `tbl`, `Tbsp`, `T` → `tbsp`; `c` → `cup`.
- `gf` → `gluten-free`. Fix spelling (`xanthum` → `xanthan`, `FROSING` → `Frosting`).
- Temperatures: `450º` → `450°F`. Sizes: `12”` → `12-inch`, `13” x 9”` → `13×9-inch`.
- Quantities use single-character fractions with no space: `1 ½` → `1½`. Keep compound amounts like `2 cups + 2 tbsp`.
- Title in Title Case, no tags or symbols in the title.

**Ingredient lines.** Write `amount unit ingredient`, with prep after a comma (`1 cup walnuts, chopped`). Keep the source's ingredient order, because steps often depend on it. Short notes go in lowercase parentheses with no trailing period (`1 tsp xanthan gum (omit if the flour already contains it)`). If a note runs longer than a short phrase, move it to `notes`.

**Steps.**
- Each step is a capitalized sentence ending with a period. The sources are often fragments with trailing commas and inconsistent capitals.
- Rewrite positional references ("the first seven ingredients", "from sugar to pineapple") by naming the ingredients, since position-based references break the moment someone edits the list.
- Keep every instruction. Don't merge away, drop, or invent steps, and never change an amount, temperature, or time.
- If a part has no numbered steps in the source (a frosting that says "combine until smooth"), write its prose as one numbered step so every part has the same shape.

**Times.** Include `prep_time` only if the source states one; never estimate, because a wrong time is worse than none. Cook or bake time stays inside the step where it happens. Don't include yield or servings.

**Tags.** IBS is applied site-wide by the build script, so don't repeat it. The other tags are set per recipe in `tags`, using these exact labels: `GF` (gluten-free) and `Heart healthy`. Add them only when the user says the recipe has them; don't infer them from the ingredients. Drop footnote symbols from the source (`^`, `*`); keep the ingredient itself in plain text.

**Photos.** Include the photo when the source has one; omit the figure otherwise. Save the full, uncropped image as `images/<slug>.jpg` in the repo clone, because the user often has no other copy. The stylesheet crops it to a square for display. Write alt text as a plain description of the dish ("Cornmeal scones arranged in a cast iron pan"). PDFs sometimes store one photo as several stacked strips: `pdfimages -list` shows them, and `pdfimages -j` extracts them to be stitched back together top to bottom. Always view the stitched result to check the seams.

**When unsure**, keep the source's wording and tell the user. Examples are an illegible amount, an ingredient that's never used in the steps, or a step order that looks wrong. A guess presented as fact is the failure to avoid.

## Styling and layout notes

The stylesheet is `assets/style.css`. It is mobile-first with large text and supports dark mode and printing. Ingredient lists intentionally use tight line spacing, which the user prefers over a looser look; don't add spacing to them. To change the site name or the default tags, edit `SITE_TITLE`, `SITE_SUBTITLE`, and `DEFAULT_TAGS` at the top of `scripts/build_site.py`, then rebuild.
