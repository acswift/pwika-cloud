# How Pages Work

What happens between a visitor's request and the finished page, and why some of it is more complicated than it looks.

## Choosing the Page

A site has one or more **sections** (usually languages) and **screens** (usually computer and mobile). The same address can have a different page for each combination.

`PageView.py` works out the section from the address and the screen from a cookie. On a first visit there is no cookie, so it guesses from the browser's name. `construct_page.py` then looks for the page in this order:

1. this section, this screen
2. any section, this screen
3. this section, any screen
4. any section, any screen

If nothing matches, `Error404.py` checks the redirects, then shows the section's `missing` page.

## Building the Page

`construct_page.py` runs the steps, each in its own file in `views/modules/`:

1. `get_page_svgs.py` reads the page's SVG files, and `rewrite_svg.py` adapts them: unique IDs, so that several SVGs can share a page, and Display P3 colors
2. `get_script_sets.py` adds the scripts
3. `get_modules.py` adds the modules, after the page so that they can appear on top
4. `combine_content.py` joins the parts, and the template `svija.html` puts them in order

## Fonts

Illustrator's SVG only names its fonts, so Pwika Cloud has to find out where each one comes from:

1. `rewrite_svg.py` adds any font it hasn't seen before to the database
2. `integrate_fonts.py` fills in the family, weight and style, from the font's name or from the site's Adobe Fonts project
3. `font_css.py` writes the link to Google Fonts and the `@font-face` rules for the others

A font has one source only. If several are filled in, Adobe wins over Google, and Google over a WOFF file.

Illustrator sometimes exports the wrong weight: Futura PT Demi comes out as 300 instead of 600, and Open Sans ExtraBold as 700 instead of 800. The weight can be corrected in the admin, under Fonts.

## Scripts in the Page

The order matters, because each script uses what the ones before it set up. In the `<head>`:

1. **system JS**, written by `generate_system_js.py`: the settings of the site and the page
2. `cookies.js`: reads and writes cookies
3. `screens.js`: works out which screen fits the window; on a first visit, the page reloads if the server guessed wrong
4. `window_mgmt.js`: sets the size of the page
5. `sections.js`: sends returning visitors to the language they chose
6. `tap_highlight.js`: removes the gray flash when a link is tapped on a phone

Then, in the `<body>`, `scrollbars.js` comes before the page's content and `page_background.js` and `vibe.js` (the animations) after it.

Each script has two versions in `templates/svija/js/`: `_max.js` is the one to edit, and `_min.js` is the minified copy that the page uses. Vibe is the exception: it's developed in [pwika-animation](https://github.com/acswift/pwika-animation), and both files here are copies.

## Page Size

A page is drawn in **rem** units, and `window_mgmt.js` sets the rem so that the page exactly fills the window. That makes every page fit every window, but it needs care:

- **zoom:** browsers zoom by telling the page that the window is narrower. Simply filling the window again would cancel the visitor's zoom, so the script has to tell zooming from resizing. Known problem: it doesn't manage to at the moment, so zooming in has no effect.
- **scrollbars:** they only appear once the content has loaded, and make the window slightly narrower. A difference of less than 5% isn't counted as a zoom.
- **iPhone:** in landscape, `outerWidth` still gives the portrait value
- **Android:** the screen's width and height swap when the phone is turned
- **Chrome:** `outerWidth` is 0 in a tab opened in the background, so `screens.js` uses `innerWidth`

Relative links don't work inside an SVG: in a page at `/fr/contact`, a link to `prices` goes to `/prices`. Links in Illustrator should start with `/`.
