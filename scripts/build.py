#!/usr/bin/env python3
"""Generate index.html from structured YAML data under data/.

Usage:
    python3 scripts/build.py
"""

from __future__ import annotations

import datetime
import hashlib
import html
import re
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUT_HTML = ROOT / "index.html"

SOCIAL_ICONS: dict[str, str] = {
    "scholar": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M22 10L12 5 2 10l10 5 10-5z"/>'
        '<path d="M6 12v5c0 1.7 2.7 3 6 3s6-1.3 6-3v-5"/>'
        '<path d="M22 10v6"/>'
        "</svg>"
    ),
    "linkedin": (
        '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
        '<path d="M19 3a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h14m-.5 15.5v-5.3a3.26 3.26 0 0 0-3.26-3.26c-.85 0-1.84.52-2.28 1.3v-1.11h-2.79v8.37h2.79v-4.93c0-.77.62-1.4 1.39-1.4a1.4 1.4 0 0 1 1.4 1.4v4.93h2.75M6.88 8.56a1.68 1.68 0 0 0 1.68-1.68c0-.93-.75-1.69-1.68-1.69a1.69 1.69 0 0 0-1.69 1.69c0 .93.76 1.68 1.69 1.68m1.39 9.94v-8.37H5.5v8.37h2.77z"/>'
        "</svg>"
    ),
    "github": (
        '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
        '<path d="M12 2C6.48 2 2 6.58 2 12.26c0 4.54 2.87 8.39 6.84 9.75.5.09.68-.22.68-.49 0-.24-.01-.88-.01-1.72-2.78.62-3.37-1.37-3.37-1.37-.45-1.18-1.11-1.5-1.11-1.5-.91-.64.07-.63.07-.63 1 .07 1.53 1.06 1.53 1.06.89 1.56 2.34 1.11 2.91.85.09-.66.35-1.11.63-1.37-2.22-.26-4.56-1.14-4.56-5.08 0-1.12.39-2.03 1.03-2.75-.1-.26-.45-1.3.1-2.71 0 0 .84-.28 2.75 1.05a9.3 9.3 0 0 1 5 0c1.91-1.33 2.75-1.05 2.75-1.05.55 1.41.2 2.45.1 2.71.64.72 1.03 1.63 1.03 2.75 0 3.95-2.34 4.82-4.57 5.07.36.32.68.94.68 1.9 0 1.37-.01 2.47-.01 2.81 0 .27.18.59.69.49A10.27 10.27 0 0 0 22 12.26C22 6.58 17.52 2 12 2z"/>'
        "</svg>"
    ),
    "x": (
        '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
        '<path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/>'
        "</svg>"
    ),
    "email": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<rect x="3" y="5" width="18" height="14" rx="2"/>'
        '<path d="m3 7 9 6 9-6"/>'
        "</svg>"
    ),
    "cv": (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>'
        '<path d="M14 2v6h6"/>'
        '<path d="M8 13h8"/>'
        '<path d="M8 17h6"/>'
        "</svg>"
    ),
}

ORG_SVG_BADGES: dict[str, str] = {
    "svg:adobe": (
        '<svg viewBox="0 0 48 48" role="img" aria-label="Adobe logo">'
        '<rect width="48" height="48" rx="8" fill="#FA0F00"/>'
        '<path d="M29.4 10H39v28L29.4 10zM18.6 10H9v28L18.6 10zM24 20.4 30.2 38h-4.5l-1.9-5.4h-4.7L24 20.4z" fill="#FFFFFF"/>'
        "</svg>"
    ),
    "svg:rutgers": (
        '<svg viewBox="0 0 48 48" role="img" aria-label="Rutgers University logo">'
        '<rect width="48" height="48" rx="8" fill="#CC0033"/>'
        '<text x="24" y="33" text-anchor="middle" fill="#FFFFFF" '
        'font-family="Georgia, serif" font-weight="700" font-size="28">R</text>'
        "</svg>"
    ),
    "svg:anna": (
        '<svg viewBox="0 0 48 48" role="img" aria-label="Anna University logo">'
        '<rect width="48" height="48" rx="8" fill="#1E3A5F"/>'
        '<text x="24" y="31" text-anchor="middle" fill="#F8FAFC" '
        'font-family="Georgia, serif" font-weight="700" font-size="20" letter-spacing="0.5">AU</text>'
        "</svg>"
    ),
}

EXTERNAL_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M7 17 17 7"/><path d="M7 7h10v10"/>'
    "</svg>"
)

PAPER_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>'
    '<path d="M14 2v6h6"/><path d="M8 13h8"/><path d="M8 17h5"/>'
    "</svg>"
)


def load_yaml(name: str) -> Any:
    path = DATA_DIR / name
    with path.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def render_inline_md(text: str) -> str:
    """Safely render inline markdown links [label](url), **bold**, and *italic*."""
    tokens: list[str] = []

    def stash(html_fragment: str) -> str:
        idx = len(tokens)
        tokens.append(html_fragment)
        return f"\x00TOK{idx}\x00"

    # Extract links first so URLs aren't touched by emphasis rules
    link_re = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")

    def replace_link(m: re.Match[str]) -> str:
        label = esc(m.group(1))
        url = esc(m.group(2).strip())
        attrs = ' target="_blank" rel="noopener noreferrer"' if url.startswith("http") else ""
        return stash(f'<a href="{url}"{attrs}>{label}</a>')

    s = link_re.sub(replace_link, text)
    s = esc(s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)

    for idx, frag in enumerate(tokens):
        s = s.replace(f"\x00TOK{idx}\x00", frag)
    return s


def render_logo_tile(logo: str, org_name: str, org_url: str | None = None) -> str:
    if logo in ORG_SVG_BADGES:
        inner = ORG_SVG_BADGES[logo]
    else:
        inner = f'<img src="{esc(logo)}" alt="{esc(org_name)} logo" loading="lazy">'

    if org_url:
        return (
            f'<a class="org-logo-tile" href="{esc(org_url)}" '
            f'target="_blank" rel="noopener noreferrer" aria-label="{esc(org_name)}">'
            f"{inner}</a>"
        )
    return f'<div class="org-logo-tile">{inner}</div>'


def render_hero(profile: dict[str, Any], news: dict[str, Any]) -> str:
    bio_html = "\n".join(f"<p>{render_inline_md(p)}</p>" for p in profile.get("bio", []))

    social_pills = []
    for s in profile.get("socials", []):
        icon = SOCIAL_ICONS.get(s["id"], "")
        url = s["url"]
        is_pdf = url.split("?", 1)[0].endswith(".pdf")
        if is_pdf and not url.startswith("http"):
            pdf_file = ROOT / url.split("?", 1)[0]
            if pdf_file.exists():
                digest = hashlib.sha256(pdf_file.read_bytes()).hexdigest()[:8]
                url = f'{url.split("?", 1)[0]}?v={digest}'
        ext = ' target="_blank" rel="noopener noreferrer"' if url.startswith("http") or is_pdf else ""
        social_pills.append(
            f'<a class="social-pill" href="{esc(url)}"{ext}>{icon}<span>{esc(s["label"])}</span></a>'
        )

    hiring = profile.get("hiring_banner", {})
    hiring_html = ""
    if hiring.get("enabled"):
        hiring_html = f"""
        <div class="hiring-callout" aria-label="Internship opportunities">
          <div class="hiring-copy">
            <h3>{esc(hiring["title"])}</h3>
            <p>{render_inline_md(hiring["body"])}</p>
          </div>
          <div class="hiring-actions">
            <a class="social-pill primary" href="mailto:{esc(hiring["email"])}">
              {SOCIAL_ICONS["email"]}<span>Email CV</span>
            </a>
            <a class="social-pill" href="{esc(hiring["linkedin"])}" target="_blank" rel="noopener noreferrer">
              {SOCIAL_ICONS["linkedin"]}<span>LinkedIn</span>
            </a>
          </div>
        </div>"""

    news_rows = []
    for item in news.get("items", []):
        news_rows.append(
            f"""
            <li class="news-row">
              <span class="news-date">{esc(item["date"])}</span>
              <span class="news-tag">{esc(item.get("tag", "Update"))}</span>
              <p class="news-text">{render_inline_md(item["text"])}</p>
            </li>"""
        )

    return f"""
    <section id="about" class="section section-hero">
      <div class="container">
        <div class="hero-grid">
          <div class="hero-copy">
            <div class="hero-eyebrow">
              <span class="status-dot" aria-hidden="true"></span>
              <span>{esc(profile["title"])} &middot; {esc(profile["organization"])}</span>
            </div>
            <h1 class="hero-title">{esc(profile["name"])}</h1>
            <p class="hero-tagline">{esc(profile["tagline"])}</p>
            <div class="hero-bio">
              {bio_html}
            </div>
            <div class="social-bar" aria-label="Profile links">
              {"".join(social_pills)}
            </div>
          </div>

          <aside class="portrait-card">
            <div class="portrait-frame">
              <img src="{esc(profile["avatar"])}" alt="{esc(profile.get("avatar_alt", profile["name"]))}" width="720" height="752">
            </div>
            <div class="portrait-meta">
              <div><strong>{esc(profile["organization"])}</strong></div>
              <span class="portrait-loc">{esc(profile["location"])}</span>
            </div>
          </aside>
        </div>

        {hiring_html}

        <div class="news-strip" aria-label="Recent highlights">
          <div class="news-strip-header">
            <h2 class="news-strip-title">Recent Highlights</h2>
            <span class="news-strip-note">Past 18 months &middot; newest first</span>
          </div>
          <ul class="news-list">
            {"".join(news_rows)}
          </ul>
        </div>
      </div>
    </section>"""


def render_projects(projects_data: dict[str, Any]) -> str:
    cards = []
    for proj in projects_data.get("projects", []):
        featured_cls = " featured" if proj.get("featured") else ""
        highlights_html = ""
        if proj.get("highlights"):
            items = "".join(f"<li>{esc(h)}</li>" for h in proj["highlights"])
            highlights_html = f'<ul class="project-highlights">{items}</ul>'

        links_html = "".join(
            f'<a class="pill-link" href="{esc(lnk["url"])}" target="_blank" rel="noopener noreferrer">'
            f'<span>{esc(lnk["label"])}</span>{EXTERNAL_ICON}</a>'
            for lnk in proj.get("links", [])
        )

        subtitle_html = (
            f'<p class="project-subtitle">{esc(proj["subtitle"])}</p>' if proj.get("subtitle") else ""
        )

        cards.append(
            f"""
            <article class="project-card{featured_cls}" id="project-{esc(proj["id"])}">
              <div class="project-media" role="button" tabindex="0"
                   data-lightbox-src="{esc(proj["image"])}"
                   data-lightbox-caption="{esc(proj["title"])} — {esc(proj.get("subtitle", ""))}">
                <img src="{esc(proj["image"])}" alt="{esc(proj.get("image_alt", proj["title"]))}" loading="lazy">
                <span class="zoom-hint">Click to enlarge</span>
              </div>
              <div class="project-body">
                <div class="project-top">
                  <span class="role-badge">{esc(proj["role"])}</span>
                  <span class="year-tag">{esc(proj["year"])}</span>
                </div>
                <h3 class="project-title">{esc(proj["title"])}</h3>
                {subtitle_html}
                <p class="project-summary">{render_inline_md(proj["summary"])}</p>
                {highlights_html}
                <div class="link-pills">{links_html}</div>
              </div>
            </article>"""
        )

    return f"""
    <section id="projects" class="section">
      <div class="container">
        <div class="section-header">
          <div>
            <p class="section-eyebrow">Applied Research &amp; Shipped Models</p>
            <h2 class="section-title">Industry Projects</h2>
            <p class="section-subtitle">
              Foundation models, controllable generation features, and creative tools I developed or led at Adobe Firefly.
            </p>
          </div>
        </div>
        <div class="projects-list">
          {"".join(cards)}
        </div>
      </div>
    </section>"""


def render_authors(authors: list[dict[str, Any]]) -> str:
    parts = []
    for author in authors:
        name = esc(author["name"])
        if author.get("self"):
            parts.append(f'<span class="author-self">{name}</span>')
        elif author.get("url"):
            parts.append(
                f'<a href="{esc(author["url"])}" target="_blank" rel="noopener noreferrer">{name}</a>'
            )
        else:
            parts.append(name)
    return ", ".join(parts)


def render_publications(pubs_data: dict[str, Any]) -> str:
    pubs = pubs_data.get("publications", [])
    counts = {
        "selected": sum(1 for p in pubs if p.get("selected")),
        "all": len(pubs),
        "generative-ai": sum(1 for p in pubs if p.get("category") == "generative-ai"),
        "vision-language": sum(1 for p in pubs if p.get("category") == "vision-language"),
        "forensics": sum(1 for p in pubs if p.get("category") == "forensics"),
    }

    filters = [
        ("selected", "Selected"),
        ("all", "All"),
        ("generative-ai", "Generative AI"),
        ("vision-language", "Vision & Language"),
        ("forensics", "Media Forensics"),
    ]
    filter_btns = []
    for key, label in filters:
        active_cls = " active" if key == "selected" else ""
        pressed = "true" if key == "selected" else "false"
        filter_btns.append(
            f'<button type="button" class="filter-btn{active_cls}" data-filter="{key}" aria-pressed="{pressed}">'
            f'<span>{label}</span><span class="filter-count">{counts[key]}</span></button>'
        )

    cards = []
    bib_scripts = []
    for pub in pubs:
        pid = pub["id"]
        has_media = bool(pub.get("image"))
        no_media_cls = "" if has_media else " no-media"
        author_names = " ".join(a["name"] for a in pub.get("authors", []))
        search_blob = f'{pub["title"]} {author_names} {pub["venue"]} {pub["year"]} {pub.get("award", "")}'.lower()

        media_html = ""
        if has_media:
            media_html = (
                f'<div class="pub-media" role="button" tabindex="0" '
                f'data-lightbox-src="{esc(pub["image"])}" '
                f'data-lightbox-caption="{esc(pub["title"])} ({esc(pub["venue"])})">'
                f'<img src="{esc(pub["image"])}" alt="{esc(pub.get("image_alt", pub["title"]))}" loading="lazy">'
                f'<span class="zoom-hint">Enlarge</span>'
                f"</div>"
            )

        award_html = (
            f'<span class="award-badge">&#9733; {esc(pub["award"])}</span>' if pub.get("award") else ""
        )

        links = pub.get("links", {})
        actions = []
        if links.get("pdf"):
            if str(links["pdf"]).strip().upper() == "TBD":
                actions.append('<span class="action-btn tbd" aria-disabled="true">PDF: TBD</span>')
            else:
                actions.append(
                    f'<a class="action-btn pdf" href="{esc(links["pdf"])}" target="_blank" rel="noopener noreferrer">PDF</a>'
                )
        if links.get("openreview"):
            actions.append(
                f'<a class="action-btn openreview" href="{esc(links["openreview"])}" target="_blank" rel="noopener noreferrer">OpenReview</a>'
            )
        if links.get("arxiv"):
            actions.append(
                f'<a class="action-btn arxiv" href="{esc(links["arxiv"])}" target="_blank" rel="noopener noreferrer">arXiv</a>'
            )
        if links.get("project"):
            actions.append(
                f'<a class="action-btn project" href="{esc(links["project"])}" target="_blank" rel="noopener noreferrer">Paper Page</a>'
            )
        if links.get("code"):
            actions.append(
                f'<a class="action-btn code" href="{esc(links["code"])}" target="_blank" rel="noopener noreferrer">Code</a>'
            )
        if pub.get("bibtex"):
            bib_id = f"bib-{pid}"
            bib_file_attr = f' data-bib-file="{esc(links["bib_file"])}"' if links.get("bib_file") else ""
            actions.append(
                f'<button type="button" class="action-btn bibtex" data-bibtex-target="{esc(bib_id)}" '
                f'data-paper-title="{esc(pub["title"])}"{bib_file_attr}>BibTeX</button>'
            )
            safe_bib = pub["bibtex"].strip().replace("</script>", "<\\/script>")
            bib_scripts.append(f'<script type="text/plain" id="{esc(bib_id)}">{safe_bib}</script>')

        cards.append(
            f"""
            <article class="pub-card{no_media_cls}"
                     id="pub-{esc(pid)}"
                     data-selected="{"true" if pub.get("selected") else "false"}"
                     data-category="{esc(pub.get("category", ""))}"
                     data-search="{esc(search_blob)}">
              {media_html}
              <div class="pub-content">
                <div class="pub-badges">
                  <span class="venue-badge">{esc(pub["venue"])}</span>
                  {award_html}
                </div>
                <h3 class="pub-title">{esc(pub["title"])}</h3>
                <p class="pub-authors">{render_authors(pub.get("authors", []))}</p>
                <div class="pub-actions">{"".join(actions)}</div>
              </div>
            </article>"""
        )

    return f"""
    <section id="publications" class="section">
      <div class="container">
        <div class="section-header">
          <div>
            <p class="section-eyebrow">Peer-Reviewed Research &amp; Preprints</p>
            <h2 class="section-title">Publications</h2>
            <p class="section-subtitle">
              Selected papers shown by default. Switch tabs or search to browse all {counts["all"]} publications and copy BibTeX citations.
            </p>
          </div>
        </div>

        <div class="pub-toolbar">
          <div class="filter-tabs" role="group" aria-label="Filter publications">
            {"".join(filter_btns)}
          </div>
          <div class="pub-search-wrap">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
              <circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>
            </svg>
            <label for="pub-search" class="sr-only">Search publications</label>
            <input id="pub-search" class="pub-search" type="search" placeholder="Search title, author, venue, year...">
          </div>
        </div>

        <div class="pub-list">
          {"".join(cards)}
        </div>
        <div id="pub-empty" class="pub-empty" hidden>No publications match your filter or search query.</div>
        {"".join(bib_scripts)}
      </div>
    </section>"""


def render_patents(patents_data: dict[str, Any]) -> str:
    patents = patents_data.get("patents", [])
    issued_count = sum(1 for p in patents if str(p.get("status", "")).lower() == "issued")
    filed_count = sum(1 for p in patents if str(p.get("status", "")).lower() != "issued")
    more_note = patents_data.get("more_note", "")

    cards = []
    for pat in patents:
        status = pat.get("status", "Filed")
        status_cls = "issued" if str(status).lower() == "issued" else "filed"
        pdf_btn = ""
        if pat.get("url"):
            pdf_btn = (
                f'<a class="action-btn pdf patent-pdf-btn" href="{esc(pat["url"])}" '
                f'target="_blank" rel="noopener noreferrer" '
                f'aria-label="View patent PDF for {esc(pat["title"])}">'
                f'{PAPER_ICON}<span>PDF</span></a>'
            )
        cards.append(
            f"""
            <article class="patent-card {status_cls}">
              <div class="patent-head">
                <h3 class="patent-title">{esc(pat["title"])}</h3>
                <span class="patent-status {status_cls}">{esc(status)}</span>
              </div>
              <div class="patent-sub">
                <div class="patent-meta-inline">
                  <span class="venue-badge patent-number">{esc(pat["number"])}</span>
                  <p class="patent-inventors">{render_authors(pat.get("inventors", []))}</p>
                </div>
                {pdf_btn}
              </div>
            </article>"""
        )

    more_html = (
        f'<div class="patent-more-card">{esc(more_note)}</div>' if more_note else ""
    )

    return f"""
    <section id="patents" class="section">
      <div class="container">
        <div class="section-header">
          <div>
            <p class="section-eyebrow">Intellectual Property</p>
            <h2 class="section-title">Patents</h2>
            <p class="section-subtitle">
              {issued_count} issued US patents, {filed_count} filed patent applications, and additional filings in generative image modeling and controllable editing.
            </p>
          </div>
        </div>
        <div class="patent-list">
          {"".join(cards)}
          {more_html}
        </div>
      </div>
    </section>"""


def render_experience(exp_data: dict[str, Any]) -> str:
    work_cards = []
    for idx, item in enumerate(exp_data.get("work", [])):
        current_cls = " current" if idx == 0 else ""
        advisors_html = ""
        if item.get("advisors"):
            adv_parts = []
            for adv in item["advisors"]:
                if adv.get("url"):
                    adv_parts.append(
                        f'<a href="{esc(adv["url"])}" target="_blank" rel="noopener noreferrer">{esc(adv["name"])}</a>'
                    )
                else:
                    adv_parts.append(esc(adv["name"]))
            label = "Advisors" if len(adv_parts) > 1 else "Advisor"
            advisors_html = f'<p class="exp-advisors">{label}: {", ".join(adv_parts)}</p>'

        loc_html = f'<span class="exp-loc">&middot; {esc(item["location"])}</span>' if item.get("location") else ""
        org_link = (
            f'<a class="exp-org" href="{esc(item["url"])}" target="_blank" rel="noopener noreferrer">{esc(item["organization"])}</a>'
            if item.get("url")
            else f'<span class="exp-org">{esc(item["organization"])}</span>'
        )

        work_cards.append(
            f"""
            <article class="exp-card{current_cls}">
              {render_logo_tile(item["logo"], item["organization"], item.get("url"))}
              <div>
                <div class="exp-head">
                  <h3 class="exp-role">{esc(item["role"])}</h3>
                  <span class="exp-period">{esc(item["period"])}</span>
                </div>
                <div class="exp-org-row">
                  {org_link}
                  {loc_html}
                </div>
                <p class="exp-summary">{render_inline_md(item["summary"])}</p>
                {advisors_html}
              </div>
            </article>"""
        )

    edu_cards = []
    for edu in exp_data.get("education", []):
        inst_link = (
            f'<a class="exp-org" href="{esc(edu["url"])}" target="_blank" rel="noopener noreferrer">{esc(edu["institution"])}</a>'
            if edu.get("url")
            else f'<span class="exp-org">{esc(edu["institution"])}</span>'
        )
        edu_cards.append(
            f"""
            <article class="exp-card">
              {render_logo_tile(edu["logo"], edu["institution"], edu.get("url"))}
              <div>
                <div class="exp-head">
                  <h3 class="exp-role">{esc(edu["degree"])}</h3>
                  <span class="exp-period">{esc(edu["period"])}</span>
                </div>
                <div class="exp-org-row">{inst_link}</div>
                <p class="exp-summary">{esc(edu.get("details", ""))}</p>
              </div>
            </article>"""
        )

    return f"""
    <section id="experience" class="section">
      <div class="container">
        <div class="section-header">
          <div>
            <p class="section-eyebrow">Career &amp; Background</p>
            <h2 class="section-title">Experience &amp; Education</h2>
          </div>
        </div>
        <div class="experience-list">
          {"".join(work_cards)}
        </div>
        <h3 class="subsection-heading">Education</h3>
        <div class="education-list">
          {"".join(edu_cards)}
        </div>
      </div>
    </section>"""


def render_mentoring(profile: dict[str, Any], exp_data: dict[str, Any]) -> str:
    year_blocks = []
    for group in exp_data.get("interns", []):
        members = group.get("members", [])
        rows = []
        for m in members:
            name_html = (
                f'<a class="intern-name" href="{esc(m["url"])}" target="_blank" rel="noopener noreferrer">{esc(m["name"])}</a>'
                if m.get("url")
                else f'<span class="intern-name">{esc(m["name"])}</span>'
            )
            badges = []
            for p in m.get("papers", []):
                purl = p["url"]
                if purl.startswith("#"):
                    badges.append(
                        f'<a class="intern-paper-link" href="{esc(purl)}">'
                        f'{PAPER_ICON}<span>{esc(p["label"])}</span></a>'
                    )
                else:
                    badges.append(
                        f'<a class="intern-paper-link" href="{esc(purl)}" target="_blank" rel="noopener noreferrer">'
                        f'{PAPER_ICON}<span>{esc(p["label"])}</span>{EXTERNAL_ICON}</a>'
                    )
            if m.get("status"):
                badges.append(f'<span class="intern-status">{esc(m["status"])}</span>')
            elif m.get("outcome"):
                badges.append(f'<span class="intern-outcome">{esc(m["outcome"])}</span>')

            footer_html = f'<div class="intern-badges">{"".join(badges)}</div>' if badges else '<div class="intern-badges"></div>'
            rows.append(
                f"""
                <li class="intern-row">
                  <div class="intern-person">
                    {name_html}
                    <span class="intern-affil">{esc(m["affiliation"])}</span>
                  </div>
                  <p class="intern-topic">{esc(m["topic"])}</p>
                  {footer_html}
                </li>"""
            )
        year_blocks.append(
            f"""
            <div class="intern-year-block">
              <div class="intern-year-header">
                <h3 class="intern-year-label">Summer {esc(group["year"])}</h3>
              </div>
              <ul class="intern-list">
                {"".join(rows)}
              </ul>
            </div>"""
        )

    return f"""
    <section id="mentoring" class="section">
      <div class="container">
        <div class="section-header">
          <div>
            <p class="section-eyebrow">Research Mentorship</p>
            <h2 class="section-title">Internships &amp; Mentoring</h2>
            <p class="section-subtitle">
              PhD research interns I have mentored on generative modeling, controllable synthesis, and representation learning (newest first).
            </p>
          </div>
        </div>
        <div class="intern-cohorts">
          {"".join(year_blocks)}
        </div>
      </div>
    </section>"""


def render_teaching_service(exp_data: dict[str, Any]) -> str:
    teaching_items = []
    for t in exp_data.get("teaching", []):
        teaching_items.append(
            f"""
            <li class="teaching-item">
              <div>
                <div class="teaching-course">{esc(t["course"])}</div>
                <div class="teaching-role">{esc(t["role"])} &middot; {esc(t.get("institution", ""))}</div>
              </div>
              <span class="teaching-term">{esc(t["term"])}</span>
            </li>"""
        )

    service_rows = []
    for s in exp_data.get("service", []):
        pill_parts = []
        for v in s.get("venues", []):
            if isinstance(v, dict):
                vname = esc(v["name"])
                award = v.get("award")
                url = v.get("url")
                inner = f'<span class="venue-name">{vname}</span>'
                if award:
                    inner = (
                        f'<span class="venue-star" aria-hidden="true">&#9733;</span>'
                        f'<span class="venue-name">{vname}</span>'
                        f'<span class="venue-award">{esc(award)}</span>'
                    )
                cls = "venue-pill outstanding" if award else "venue-pill"
                if url:
                    pill_parts.append(
                        f'<a class="{cls}" href="{esc(url)}" target="_blank" rel="noopener noreferrer">'
                        f"{inner}{EXTERNAL_ICON}</a>"
                    )
                else:
                    pill_parts.append(f'<span class="{cls}">{inner}</span>')
            else:
                pill_parts.append(f'<span class="venue-pill">{esc(v)}</span>')
        pills = "".join(pill_parts)
        service_rows.append(
            f"""
            <div class="service-row">
              <div class="service-year">{esc(s["year"])}</div>
              <div>
                <div class="service-role-label">{esc(s["role"])}</div>
                <div class="venue-pills">{pills}</div>
              </div>
            </div>"""
        )

    return f"""
    <section id="service" class="section">
      <div class="container">
        <div class="section-header">
          <div>
            <p class="section-eyebrow">Community &amp; Academia</p>
            <h2 class="section-title">Teaching &amp; Academic Service</h2>
          </div>
        </div>
        <div class="service-stack">
          <div class="panel-card">
            <h3 class="panel-title">Program Committee &amp; Reviewing</h3>
            <div class="service-list">
              {"".join(service_rows)}
            </div>
          </div>
          <div class="panel-card">
            <h3 class="panel-title">Teaching Experience</h3>
            <ul class="teaching-list">
              {"".join(teaching_items)}
            </ul>
          </div>
        </div>
      </div>
    </section>"""


def build_html() -> str:
    profile = load_yaml("profile.yaml")
    news = load_yaml("news.yaml")
    projects = load_yaml("projects.yaml")
    publications = load_yaml("publications.yaml")
    patents = load_yaml("patents.yaml")
    experience = load_yaml("experience.yaml")
    year_now = datetime.date.today().year

    favicon_svg = (
        "data:image/svg+xml,"
        "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
        "%3Crect width='64' height='64' rx='16' fill='%23C83E2B'/%3E"
        "%3Ctext x='32' y='43' text-anchor='middle' fill='white' font-family='Georgia,serif' font-size='30' font-weight='600'%3EHR%3C/text%3E"
        "%3C/svg%3E"
    )

    nav_items = [
        ("#about", "About"),
        ("#projects", "Projects"),
        ("#publications", "Publications"),
        ("#patents", "Patents"),
        ("#experience", "Experience"),
        ("#mentoring", "Mentoring"),
        ("#service", "Service"),
    ]
    nav_links_html = "\n".join(
        f'<a class="nav-link{" active" if i == 0 else ""}" href="{href}">{label}</a>'
        for i, (href, label) in enumerate(nav_items)
    )

    footer_links = []
    for s in profile.get("socials", []):
        if s["id"] in ("scholar", "linkedin", "github", "email"):
            ext = ' target="_blank" rel="noopener noreferrer"' if s["url"].startswith("http") else ""
            footer_links.append(f'<a href="{esc(s["url"])}"{ext}>{esc(s["label"])}</a>')

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(profile["name"])} — {esc(profile["title"])}</title>
  <meta name="description" content="{esc(profile.get("meta_description", profile["tagline"]))}">
  <meta property="og:title" content="{esc(profile["name"])} — {esc(profile["title"])}">
  <meta property="og:description" content="{esc(profile.get("meta_description", profile["tagline"]))}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://hareesh-ravi.github.io/">
  <meta property="og:image" content="https://hareesh-ravi.github.io/{esc(profile["avatar"])}">
  <link rel="icon" href="{favicon_svg}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="assets/css/styles.css">
  <script>
    (function() {{
      var t = localStorage.getItem("hr-site-theme");
      if (t === "light") document.documentElement.setAttribute("data-theme", "light");
    }})();
  </script>
</head>
<body>
  <header class="site-header">
    <div class="container nav-inner">
      <a class="brand" href="#about">
        <span class="brand-mark" aria-hidden="true">HR</span>
        <span>{esc(profile["name"])}</span>
      </a>

      <nav class="nav-links" aria-label="Primary navigation">
        {nav_links_html}
      </nav>

      <div class="nav-actions">
        <button id="theme-toggle" class="icon-btn theme-toggle" type="button" aria-label="Switch to light mode" title="Toggle color theme">
          <svg class="icon-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M21 12.79A9 9 0 1 1 11.21 3a7 7 0 0 0 9.79 9.79z"/>
          </svg>
          <svg class="icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <circle cx="12" cy="12" r="4"/>
            <path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>
          </svg>
        </button>

        <button id="mobile-menu-btn" class="icon-btn mobile-menu-btn" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="mobile-drawer">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">
            <path d="M4 7h16M4 12h16M4 17h16"/>
          </svg>
        </button>
      </div>
    </div>
  </header>

  <nav id="mobile-drawer" class="mobile-drawer" aria-label="Mobile navigation">
    {nav_links_html}
  </nav>

  <main>
    {render_hero(profile, news)}
    {render_projects(projects)}
    {render_publications(publications)}
    {render_patents(patents)}
    {render_experience(experience)}
    {render_mentoring(profile, experience)}
    {render_teaching_service(experience)}
  </main>

  <footer class="site-footer">
    <div class="container footer-inner">
      <div>&copy; {year_now} {esc(profile["name"])}. Built locally from structured YAML data.</div>
      <div class="footer-links">
        {"".join(footer_links)}
        <a href="#about">Back to top &uarr;</a>
      </div>
    </div>
  </footer>

  <!-- BibTeX Modal -->
  <div id="bibtex-modal" class="modal-backdrop" aria-hidden="true" role="dialog" aria-modal="true" aria-labelledby="bibtex-modal-title">
    <div class="bibtex-dialog">
      <div class="modal-header">
        <h3 id="bibtex-modal-title">BibTeX Citation</h3>
        <button type="button" class="icon-btn" data-close-modal aria-label="Close modal">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">
            <path d="M18 6 6 18M6 6l12 12"/>
          </svg>
        </button>
      </div>
      <pre id="bibtex-code" class="bibtex-pre"></pre>
      <div class="modal-footer">
        <a id="bibtex-download-link" class="action-btn" href="#" download hidden>Download .bib</a>
        <button id="bibtex-copy-btn" type="button" class="action-btn pdf">Copy BibTeX</button>
      </div>
    </div>
  </div>

  <!-- Image Lightbox Modal -->
  <div id="lightbox-modal" class="modal-backdrop" aria-hidden="true" role="dialog" aria-modal="true" aria-label="Image preview">
    <div class="lightbox-dialog">
      <img id="lightbox-img" src="" alt="">
      <div id="lightbox-caption" class="lightbox-caption"></div>
    </div>
  </div>

  <script src="assets/js/main.js" defer></script>
</body>
</html>
"""


def main() -> None:
    html_out = build_html()
    OUT_HTML.write_text(html_out, encoding="utf-8")
    print(f"Built {OUT_HTML} ({len(html_out):,} bytes)")


if __name__ == "__main__":
    main()
