# Grey Label Forex Solution - website (greylabelforex.net)

58-page static HTML site built from `greylabelforex.net.docx` on the Fexiva design, plus a generated WordPress block theme.

## The HTML site
Open `index.html`, or double-click `start.bat` (needs Node.js) to serve it on your network. No build step is needed to view or upload it; upload the whole folder to any static host or cPanel `public_html`.
Pages live at the URLs from the content file (`/about-us/why-choose-us/` is `about-us/why-choose-us/index.html`). Links are relative, so it also works from `file://`.

## WordPress theme
`wordpress-theme/greylabelforex.zip`
1. Appearance > Themes > Add New > Upload Theme, install and activate.
2. Appearance > Theme Setup > "Create / update pages". It creates the 58 pages at the same URLs, sets Home as the front page and permalinks to "Post name".
Every heading, paragraph, button and image is its own editable block. Per-page title, description, Open Graph and JSON-LD come from the theme.

## Rebuild after a content change
```
pandoc tools/content/greylabelforex.net.docx -t html --wrap=none -o tools/content/content.html
python3 tools/build.py        # writes site/
python3 tools/wp_theme.py     # writes wordpress-theme/greylabelforex + .zip
python3 tools/wp_compare.py   # optional: compare a running WordPress against site/
```
Needs Python 3 with `beautifulsoup4` and `lxml`. The site and the theme are generated: edit the content file or the scripts, not the output.

## Known limits
- Contact, quote and newsletter forms validate in the browser but are not connected to any service. Nothing is sent.
- The home hero phone image is the template's banking-app photo. Swap `assets/media/hero_image_7-1gv1zyg.webp`.
- Brand is a text wordmark ("Grey Label Forex"); replace it with the real logo in `build.py` (`brand_block`).
- Template-only pages (style guide, licences, changelog, demo integrations, blog demo) are not part of this site.
