# Hareesh Ravi — Personal Website

Source for [hareesh-ravi.github.io](https://hareesh-ravi.github.io/), built as a fast, responsive static site from structured YAML data.

## Quick Start (Local Mac)

```bash
# 1. Edit content in data/*.yaml
# 2. Rebuild index.html
python3 scripts/build.py

# 3. Validate links, assets, and schemas
python3 scripts/validate.py

# 4. Preview locally at http://127.0.0.1:8000/
python3 scripts/serve.py
```

## Structure

- `data/` — All editable site content (`profile.yaml`, `news.yaml`, `projects.yaml`, `publications.yaml`, `experience.yaml`).
- `assets/` — Stylesheet (`css/styles.css`), interactive behavior (`js/main.js`), and optimized WebP images (`images/`).
- `scripts/` — Static generator (`build.py`), validator (`validate.py`), image optimizer (`optimize_images.py`), and preview server (`serve.py`).
- `index.html` — Generated static site served directly by GitHub Pages (`.nojekyll` enabled).
- `AGENTS.md` — Detailed schema and update guide for AI agents and quick edits.

## Publishing

Commit your `data/`, `assets/`, and regenerated `index.html`, then push to `master`:

```bash
git add -A
git commit -m "Update website content"
git push origin master
```
