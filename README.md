# Grey Label Forex Solution - website and WordPress theme

58 pages of greylabelforex.net content on the Fexiva **Webflow export** (its own CSS, Webflow runtime, GSAP, Lenis and fonts).

## Folders
- `index.html` and one folder per page (`about-us/why-choose-us/index.html` ...) - the finished HTML site. Links are relative, so it also opens from a plain folder.
- `assets/` - `css/` (style.css is the Webflow export, content.css is our additions), `js/` and `vendor/` (Webflow runtime, jQuery, GSAP, Lenis), `fonts/`, `images/`, `icons/`, `favicon/`. Nothing is loaded from an outside site.
- `wordpress-theme/greylabelforex.zip` - WordPress block theme. Appearance > Themes > Add New > Upload, activate, then Appearance > Theme Setup creates the 58 pages.
- `tools/` - the generator. The site and the theme are generated: change the content or the script, then rebuild.
  - `python tools/build.py` writes `./site/` (reads `tools/content/content.html`, uses the Webflow export in `tools/template/`)
  - `python tools/wp_theme.py` writes `./wordpress-theme/` (run build.py first)
  - `python tools/check_content.py` confirms all content text is on the pages
  - `python tools/verify_site.py` checks every page in a browser (set `GL_URL`, needs Playwright)
  - needs Python 3 with `beautifulsoup4` and `lxml`

## Notes
- The forms (quote, contact, newsletter) check the fields and show a "not connected" notice. Nothing is sent until a mail service is wired in.
- The phone picture in the home hero is an illustration made for this site (sample quotes, not live prices).
- The logo is a text wordmark, "Grey Label Forex". Replace it in `build.py` (`brand_block`) when a logo exists.
- Preview locally: double-click `start.bat` (needs Node.js) or run `python -m http.server` in this folder.
