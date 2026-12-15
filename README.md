# Roudra (Whiz) Sarkar — personal website

Live at **https://roudrasarkar.github.io**

## Where things are

| What | File |
|---|---|
| All page text (intro, projects, CV entries, contact) | `site/index.html` |
| Colours, fonts, spacing | `site/styles.css` |
| Theme switch, section highlight, fade-in, email copy, article list | `site/main.js` |
| Your Substack address | `config.json` |
| CV PDF | `site/assets/cv.pdf` (replace the file, keep the name) |
| Link-preview image | `site/assets/og-image.png` |

## Common edits

- **Add a project:** in `site/index.html`, copy an `<article class="card">` block inside `<div class="projects">` and change the text.
- **Change your email:** edit `data-email="…"` on the "Email me" button in `site/index.html`.
- **Update your CV:** upload a new `site/assets/cv.pdf`.

## How publishing works

Every change pushed to `main` publishes automatically (about a minute).
The same job also runs every 4 hours to pull your latest Substack articles,
so new posts appear on the site without you doing anything. To refresh
right away: GitHub → **Actions** → **Publish website** → **Run workflow**.

## Visitor stats

Private, cookie-free counts at **https://whiz.goatcounter.com**.
Besides page views, it also counts "cv-download" and "email-copied" events.
