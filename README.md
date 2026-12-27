# Proview Studio

The site at [www.proviewstudio.com](https://www.proviewstudio.com). To add a project, a team
member, or change words, see `_studio/HOW-TO.md`.

## How it's built

- Everything you edit lives in `_studio/` (JSON content, page templates, `build.py`). The
  `.html` files in the main folder, `work/`, `services/` and `industries/` are generated
  from it, so edit `_studio/` rather than the generated pages.
- Preview: `python3 _studio/build.py --preview`, then open http://localhost:8797.
- The build also writes `sitemap.xml` and the smaller phone pictures in `img/small/`
  (made with macOS `sips`, so run the build on a Mac).

## Checks

`node scripts/check-site.mjs` (Node 18 or newer, no install) checks every page for broken
local links and images, missing titles, descriptions, `lang` and image alt text, invalid
JSON-LD, and sitemap entries without a page. GitHub Actions runs it on every pull request
and push to main.

## Uptime checks

`.github/workflows/uptime.yml` requests every live site (Repass, Peelr, this site, the
portfolio, the Solrise site and backend) every 30 minutes. A failed run means a site is
down, and GitHub emails you about it. Run it by hand from the Actions tab.

## Deploying and undoing

GitHub Pages serves `main` at the custom domain in `CNAME`; a push is live in about a
minute. To undo a bad change, revert its commit on `main` (`git revert <commit>`) and push.

## Already in place

404 page (noindex), `robots.txt`, `sitemap.xml`, share images on every page, structured
data on the home and contact pages, privacy, terms and accessibility pages, lazy loaded
images with phone sizes, and Google Analytics (`G-DY4F84XLV0`).
