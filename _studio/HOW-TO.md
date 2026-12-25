# How to update proviewstudio.com

Everything you change is in this folder. The .html files in the main folder are made for you.

## Add a project

1. Put the pictures in `img/work/client-name/`. About 2400px wide is plenty.
2. Copy `projects/_template.json` and name it `projects/client-name.json`. That name becomes the address: `/work/client-name`.
3. Fill it in, then run `python3 _studio/build.py --preview` and look at http://localhost:8797.
4. Commit and push. It is live in about a minute.

The project page, the Work page, its filter, the Next project link, the sitemap, and the smaller phone pictures all update by themselves. If something is missing, the build stops and says what.

- `services`: any of `photo`, `web`, `brand`. This runs the filter on the Work page.
- `order`: lower numbers come first. They go up by tens so there is room between.
- `home`: `true` also shows it on the home page. Keep that to six in total (the photo gallery is one), so the rows stay even.
- `size`: `wide` or `half`. A half left alone in a row fills it, so there is never a gap.
- `draft`: `true` keeps it off the site.
- `opening`: `photo` (full screen picture), `screen` (website on a color), or `logo` (logo on a color).
- `card`: optional, the small picture on the Work page. `picture`, `laptop` (a website screenshot on a laptop, with a `background` color), `logo` (with a `background`), `product` (a cut-out product picture on a `background`), or `whole` (the full picture, never cropped, with a `background`). Without it, the cover is used.
- `cover_focus`: optional. Which part of the cover to keep, like `50% 0%` for the top.

Page blocks, in any order: `statement`, `full`, `band`, `pair`, `facts`, `numbers`, `films`, `brand-board`, `screen`, `logos`, `credit`. Look at `solrise.json` for branding, `poolside-adventures.json` for film, and `dardanos.json` for a website.

## Add photos to the gallery

Drop .jpg files into `img/photos/food`, `portraits`, `property`, `business`, `family`, or `maternity`, then build. They appear on `/work/photography` in name order, so start the name with a number. The rest of the name is read aloud to people who cannot see the photo, so make it describe the picture: `12-chef-at-the-grill.jpg`. To take one down, delete the file. New types and their titles go in `gallery.json`.

## Add a team member

Put the photo in `img/team/`, then add them to `team.json`. The team section shows up on the About page once there is someone in it.

    [{"name": "Name", "role": "What they do", "photo": "img/team/name.jpg"}]

## Add a client quote

Only real quotes, with permission. The first one shows on the home page.

    [{"words": "What they said.", "name": "Name", "business": "Business"}]

## Everything else

- Services, prices, and questions: `services.json`
- Home headline and slideshow: `home.json` (one restaurant, one building, one business, no run of aerials; `focus` picks what stays in view on phones)
- Industries: `industries.json`
- Look and feel, every page: `site.css`
- Keep Solrise and Repass Connect apart: never next to each other on any page.
- `video` block: `file` (an .mp4 in `video/`, keep it under about 15 MB), `poster` (the still shown first), `title`.

## Accessibility (always)
We build to WCAG 2.2 AA. Before publishing: run axe on every page at computer and phone size, measure text over photos (4.5 to 1, or 3 to 1 for large text), and try it with a keyboard. Every picture that matters needs `alt`, every video needs `words`, and headings never skip a level.

## The business card page
`/hi` is what the QR code on the business card opens. Change what is on it any time (`pages/hi.html`), but never rename or remove it.
