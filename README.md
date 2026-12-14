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

## Publishing to Wix

The live site is a Wix Headless site (ID `89f17a4e-da23-470a-a52a-339ab20a7e72`, linked in `wix.config.json`): https://phil-andreou-digital-avocadots-1409.wix-site-host.com/

The flow is Claude -> GitHub -> Wix. Every change is committed and pushed to `main` first, then Claude publishes `main` to Wix through the Wix connector. No API keys are stored anywhere.

- Wix imports GitHub's zip of `main` (Wix Media fetches it by URL, the deploy reads it from there) and publishes the contents of `public/`, so what goes live is exactly what is on `main`. The temporary zip is deleted from Wix Media afterwards.
- Paths marked `export-ignore` in `.gitattributes` (`src/`, this README, `wix.config.json`, `public/robots.txt`, `public/sitemap.xml`) are left out of that zip and never published. Wix serves its own robots.txt and sitemap.
- Each publish replaces the whole site, so a file deleted here disappears from Wix too. Wix's limit is 20 MiB for all files together.
