# Phil-Andreou Signs & Digital Printing Solutions website

Static website in English (root) and Greek (`/el/`), 27 pages per language.

## Folders

- `public/` is the finished site. Deploy this folder as it is to any static host. It needs no server code.
- `src/` is the small Python generator that builds `public/`.

## Rebuild after editing

All page text (English and Greek), projects and news posts live in `src/content.py`. Layout is in `src/core.py` and `src/pages.py`, extra styles in `src/extra.css`, and scripts in `src/site.js`.

```
pip install pillow
cd src
python3 build.py
```

The build writes to `public/`. It reuses the WebP images already in `public/assets/img`. To regenerate images from the original photos, point `BRAND_MEDIA` and `SITE_IMG` at the photo folders.

## Before launch

- Connect the quote form (`#qf` in `src/site.js`) to an inbox or CRM. It currently only redirects to the thank-you page.
- Confirm the WhatsApp number (`WA` in `src/core.py`), the one-working-day reply promise, the opening hours and the client names (`CLIENTS` in `src/content.py`).
- Set the live domain used in `sitemap.xml` and `robots.txt` (`base` in `src/build.py`).
- Review draft project and article text, and proofread the Greek.
