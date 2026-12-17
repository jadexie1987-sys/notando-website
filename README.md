# notando.it

Static website for **notando** (notando Pro ND-P100, notando Cover ND-COV01), by A.R.K. Commercial Services S.R.L.
5 languages (Italian default at `/`, then `/en/`, `/es/`, `/fr/`, `/de/`) x 5 pages (brand, notando Pro, notando Cover, support, contacts).

## Build

    python3 build.py            # writes the site to dist/   (Python 3.8+, no dependencies)
    PREVIEW=1 python3 build.py  # writes dist_preview/ with Italian also under /it/

Netlify runs this automatically (see `netlify.toml`): every push to the default branch publishes the site.

## Where things live

| What | Where |
|---|---|
| Texts, all 5 languages | `lang/it.py` `en.py` `es.py` `fr.py` `de.py`; Pro-page sections in `lang/more.py` |
| Page layouts and generator | `build.py` |
| Styles / scripts | `css/site.css`, `js/site.js` |
| Images (Pro 1-6, Cover 1-5, logos) | `img/` |
| User manual PDF (EN/IT) | `manuale.pdf` |
| Privacy policy (Italian) | `privacy.html`, `legal.css` |

## Settings to fill in (environment variables on Netlify, or the defaults at the top of `build.py`)

- `SHOP_URL`: Shopify link. When set, "Avvisami al lancio" buttons become "Acquista" and the waitlist form disappears.
- `FACEBOOK_URL`: real Facebook page (the default is only the Facebook home page).
- `FILM_URL`: brand film (YouTube/Vimeo or a local MP4).
- Tutorial videos: set `VIDEO_URLS` and `SHOW_VIDEOS = True` in `build.py` (support page).

## Forms

The contact form and launch-notification form use Netlify Forms (`data-netlify`), so they only work once deployed on Netlify.

## Notes

- Images 2-5 of the Pro set and 2-4 of the Cover set have Italian headlines inside the picture; other languages use only the clean images until localised versions exist (`PRO_IMAGES`, `COVER_IMAGES` in `build.py`).
- To add a language or page, add a `lang/xx.py` and register it in `LANGS` / `PAGES` in `build.py`.
