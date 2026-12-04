# AGENTS.md — Personal Website Maintenance Guide

Instructions for AI coding agents and contributors updating `Hareesh-Ravi.github.io`.

## Hard Rules
- **Local Mac only:** Never use Adobe S3, Pluto machines, `sensei-fs`, or any work-only internal infrastructure for this repo.
- **Edit data, not `index.html`:** `index.html` is generated from `data/*.yaml` via `scripts/build.py`. Never hand-edit `index.html`; always rebuild and commit both the YAML changes and the regenerated `index.html`.
- **Keep `.nojekyll`:** GitHub Pages serves static HTML and assets directly because `.nojekyll` is present. Do not add Jekyll layouts or gems back.
- **Always validate before finishing:** Run `python3 scripts/build.py && python3 scripts/validate.py` and visually check changes with `python3 scripts/serve.py`.
- **Optimize every new image:** Convert new images to `.webp` using `scripts/optimize_images.py` so every image stays crisp and under 500 KB.
- **Never force-push:** Push normal commits to `master` only when explicitly asked.

## Repository Layout
```text
data/
  profile.yaml        # Name, title, bio, research interests, social links, hiring banner
  news.yaml           # Recent highlights shown under the hero
  projects.yaml       # Industry / Adobe Firefly projects
  publications.yaml   # All papers (selected + full list, filters, inline BibTeX)
  patents.yaml        # Issued US patents, published applications, and additional filings note
  experience.yaml     # Work experience, education, interns, teaching, academic service
assets/
  css/styles.css      # Fluid full-width responsive theme (light + dark mode)
  js/main.js          # Theme toggle, publication filter/search, BibTeX modal, lightbox
  images/
    avatar.webp       # Profile photo
    projects/         # Project showcase images (.webp)
    papers/           # Publication teaser figures (.webp)
    logos/            # Organization logos (.webp)
bib/                  # Downloadable .bib files
resume/               # CV PDF (Ravi_Resume.pdf)
scripts/
  build.py            # Generates index.html from data/*.yaml
  validate.py         # Verifies YAML schemas, local paths, URLs, and image sizes
  optimize_images.py  # Resizes and converts images to WebP via Pillow
  serve.py            # Local HTTP preview server (127.0.0.1:8000)
index.html            # Generated output served by GitHub Pages
```

## Common Update Recipes

### 1. Add a new publication
1. If you have a teaser figure, optimize it:
   ```bash
   python3 scripts/optimize_images.py /path/to/figure.png \
     --out assets/images/papers/<paper-id>.webp --max-width 1200
   ```
2. Add a new entry at the top of `data/publications.yaml`:
   ```yaml
   - id: unique-kebab-id
     title: "Paper Title"
     authors:
       - name: Hareesh Ravi
         self: true
       - name: Co-Author Name
         url: https://example.com
     venue: CVPR 2025
     year: 2025
     award: Best Paper Award        # optional
     category: generative-ai        # generative-ai | vision-language | forensics
     selected: true                 # true = shown in default "Selected" tab
     image: assets/images/papers/<paper-id>.webp   # optional
     image_alt: Short description of the figure
     links:
       pdf: https://...             # or TBD for upcoming camera-ready PDFs
       openreview: https://openreview.net/forum?id=... # optional
       arxiv: https://arxiv.org/abs/...
       code: https://github.com/... # optional
       project: https://...         # optional
     bibtex: |
       @inproceedings{...}
   ```
3. Optionally add a highlight to `data/news.yaml`.
4. Rebuild and validate: `python3 scripts/build.py && python3 scripts/validate.py`.

### 2. Add a new industry / Firefly project
1. Optimize the showcase image:
   ```bash
   python3 scripts/optimize_images.py /path/to/image.png \
     --out assets/images/projects/<project-id>.webp --max-width 1400
   ```
2. Add an entry in `data/projects.yaml` in **reverse-chronological order** (all project cards share a uniform layout):
   ```yaml
   - id: project-slug
     title: Project Name
     subtitle: Short one-line subtitle
     role: Technical Lead
     year: "2025"
     featured: false
     image: assets/images/projects/<project-id>.webp
     image_alt: Short alt text
     summary: Concise 2-3 sentence summary.
     links:
       - label: Article or Release Notes
         url: https://...
   ```
3. Rebuild and validate.

### 3. Add a work role, intern, teaching course, or service venue
- Edit `data/experience.yaml`:
  - **Work logos:** Put new logo images in `assets/images/logos/<org>.webp` (square or 4:3, <= 400 px wide) and reference `assets/images/logos/<org>.webp`. Built-in SVG marks are also available: `svg:adobe`, `svg:rutgers`, `svg:anna`.
  - **Interns:** Add under `interns:` grouped by `year` (newest year first). Use `papers: [{label, url}]` to attach clickable paper badges and `status: Under Review` for works currently under review.
  - **Academic service:** Add entries under `service:` (newest year first). Each venue can be a plain string (e.g. `CVPR 2027`) or an object `{name, award, url}` for highlighted recognitions like `Outstanding Reviewer`.
  - **Hiring banner:** Toggle `hiring_banner.enabled: true/false` or edit text in `data/profile.yaml` (rendered right below the hero bio, before Recent Highlights, with inline markdown link support).
  - **Recent highlights:** Keep `data/news.yaml` strictly reverse-chronological and limited to the last ~1.5 years.
- Rebuild and validate.

### 4. Update CV / Resume or profile bio
- Replace `resume/Ravi_Resume.pdf` (keep the same filename, or update the `cv` URL in `data/profile.yaml`).
- Update `bio`, `title`, or `socials` in `data/profile.yaml` (inline `[text](url)`, `**bold**`, and `*italic*` are supported in `bio` and `news.yaml`).
- Rebuild and validate.

## Build, Validate, and Preview Commands
```bash
python3 scripts/build.py       # Regenerate index.html from data/*.yaml
python3 scripts/validate.py    # Check schemas, broken links, missing files, image sizes
python3 scripts/serve.py       # Preview at http://127.0.0.1:8000/
```

## Dependencies
- Python 3 (macOS local interpreter) with `PyYAML` and `Pillow`. No Ruby, Jekyll, or Node build step is required.
