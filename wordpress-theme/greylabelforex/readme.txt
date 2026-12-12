=== GreyLabelForexNet ===
Contributors: greylabelforexnet
Requires at least: 6.4
Tested up to: 6.7
Requires PHP: 7.4
Stable tag: 1.1.0
License: GPLv2 or later
License URI: https://www.gnu.org/licenses/gpl-2.0.html

Dark fintech block theme for a forex technology provider. 58 pages, every element an editable block.

== Description ==
GreyLabelForexNet is a full-site block theme. It ships the complete website: home page, services, platforms, CRM, liquidity, licensing,
pricing, quote and contact pages, FAQ, legal pages and sitemap. Everything is built from blocks, so headings, cards, buttons, images
and forms can be edited in the WordPress editor. Page titles, descriptions, canonical URLs and schema are added from the theme
(and switched off automatically when Yoast SEO, Rank Math or All in One SEO is active).

== Installation ==
1. Appearance > Themes > Add New > Upload Theme, choose the zip, Install Now, then Activate.
2. On activation the theme creates the 58 pages at the same URLs as the HTML version, sets Home as the front page and
   switches permalinks to Post name. Pages that already exist are never overwritten.
3. Open Appearance > Theme Setup to see the status of every page, create missing ones or restore the originals.
4. With WP-CLI: `wp theme activate greylabelforex` then `wp greylabel setup` (add `--replace` to overwrite existing pages).

== Notes ==
* The quote and contact forms show a "not connected" notice. Replace the form block with your form plugin.
* Header and footer live in Appearance > Editor > Patterns > Template parts.
* Images are WebP stock photos from Pexels (free licence); see IMAGES.md in the HTML site package.

== Changelog ==
= 1.1.0 =
* Automatic setup on activation, status dashboard, WP-CLI command, full template set, SEO plugin detection.
= 1.0.0 =
* First release.
