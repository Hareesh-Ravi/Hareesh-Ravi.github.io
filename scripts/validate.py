#!/usr/bin/env python3
"""Validate YAML data files, local asset links, image sizes, and generated index.html.

Usage:
    python3 scripts/validate.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
MAX_IMAGE_KB = 500
VALID_SVG_BADGES = {"svg:adobe", "svg:rutgers", "svg:anna"}
VALID_PUB_CATEGORIES = {"generative-ai", "vision-language", "forensics"}


def load_yaml(name: str) -> Any:
    with (DATA_DIR / name).open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def check_url(url: str, ctx: str, errors: list[str]) -> None:
    if not url or not isinstance(url, str):
        errors.append(f"{ctx}: empty or non-string URL")
        return
    if url.strip().upper() == "TBD" or url.startswith("#"):
        return
    if "http://http://" in url or "https://https://" in url:
        errors.append(f"{ctx}: malformed double protocol in URL: {url}")
    if "@" in url and not url.startswith("mailto:") and "http" not in url:
        errors.append(f"{ctx}: email link missing mailto: prefix: {url}")


def check_local_path(rel_path: str, ctx: str, errors: list[str], warnings: list[str]) -> None:
    if rel_path in VALID_SVG_BADGES:
        return
    clean_path = rel_path.split("?", 1)[0].split("#", 1)[0]
    p = ROOT / clean_path
    if not p.exists():
        errors.append(f"{ctx}: missing local file '{rel_path}'")
        return
    if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
        size_kb = p.stat().st_size / 1024
        if size_kb > MAX_IMAGE_KB:
            warnings.append(
                f"{ctx}: image '{rel_path}' is {size_kb:.0f} KB (> {MAX_IMAGE_KB} KB); run scripts/optimize_images.py"
            )


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    profile = load_yaml("profile.yaml")
    news = load_yaml("news.yaml")
    projects = load_yaml("projects.yaml")
    pubs = load_yaml("publications.yaml")
    patents = load_yaml("patents.yaml")
    exp = load_yaml("experience.yaml")

    # Profile
    for req in ("name", "title", "organization", "avatar", "bio", "socials"):
        if not profile.get(req):
            errors.append(f"profile.yaml: missing required field '{req}'")
    check_local_path(profile["avatar"], "profile.avatar", errors, warnings)
    for s in profile.get("socials", []):
        url = s.get("url", "")
        if url.startswith(("http://", "https://", "mailto:")):
            check_url(url, f"profile.socials[{s.get('id')}]", errors)
        else:
            check_local_path(url, f"profile.socials[{s.get('id')}]", errors, warnings)

    # News
    for idx, item in enumerate(news.get("items", [])):
        if not item.get("date") or not item.get("text"):
            errors.append(f"news.yaml: item {idx} missing date or text")

    # Projects
    seen_proj_ids: set[str] = set()
    for p in projects.get("projects", []):
        pid = p.get("id", "<missing>")
        if pid in seen_proj_ids:
            errors.append(f"projects.yaml: duplicate id '{pid}'")
        seen_proj_ids.add(pid)
        for req in ("id", "title", "role", "year", "image", "summary"):
            if not p.get(req):
                errors.append(f"projects.yaml[{pid}]: missing '{req}'")
        if p.get("image"):
            check_local_path(p["image"], f"projects[{pid}].image", errors, warnings)
        for lnk in p.get("links", []):
            check_url(lnk.get("url", ""), f"projects[{pid}].links[{lnk.get('label')}]", errors)

    # Publications
    seen_pub_ids: set[str] = set()
    for p in pubs.get("publications", []):
        pid = p.get("id", "<missing>")
        if pid in seen_pub_ids:
            errors.append(f"publications.yaml: duplicate id '{pid}'")
        seen_pub_ids.add(pid)
        for req in ("id", "title", "authors", "venue", "year", "category"):
            if not p.get(req):
                errors.append(f"publications.yaml[{pid}]: missing '{req}'")
        if p.get("category") not in VALID_PUB_CATEGORIES:
            errors.append(f"publications.yaml[{pid}]: invalid category '{p.get('category')}'")
        if p.get("image"):
            check_local_path(p["image"], f"publications[{pid}].image", errors, warnings)
        links = p.get("links", {})
        for k, v in links.items():
            if k == "bib_file":
                check_local_path(v, f"publications[{pid}].links.bib_file", errors, warnings)
            else:
                check_url(v, f"publications[{pid}].links.{k}", errors)

    # Patents
    for idx, pat in enumerate(patents.get("patents", [])):
        for req in ("title", "inventors", "number", "status"):
            if not pat.get(req):
                errors.append(f"patents.yaml[{idx}]: missing '{req}'")
        if pat.get("status") not in {"Issued", "Filed"}:
            errors.append(f"patents.yaml[{idx}]: unexpected status '{pat.get('status')}'")
        if pat.get("url"):
            check_url(pat["url"], f"patents.yaml[{idx}].url", errors)

    # Experience & Education
    for idx, w in enumerate(exp.get("work", [])):
        check_local_path(w.get("logo", ""), f"experience.work[{idx}].logo", errors, warnings)
        if w.get("url"):
            check_url(w["url"], f"experience.work[{idx}].url", errors)
    for idx, e in enumerate(exp.get("education", [])):
        check_local_path(e.get("logo", ""), f"experience.education[{idx}].logo", errors, warnings)
        if e.get("url"):
            check_url(e["url"], f"experience.education[{idx}].url", errors)
    for group in exp.get("interns", []):
        yr = group.get("year")
        for m in group.get("members", []):
            if m.get("url"):
                check_url(m["url"], f"experience.interns[{yr}][{m.get('name')}].url", errors)
            for p in m.get("papers", []):
                check_url(p.get("url", ""), f"experience.interns[{yr}][{m.get('name')}].papers", errors)
    for row in exp.get("service", []):
        yr = row.get("year")
        for v in row.get("venues", []):
            if isinstance(v, dict):
                if not v.get("name"):
                    errors.append(f"experience.service[{yr}]: venue entry missing 'name'")
                if v.get("url"):
                    check_url(v["url"], f"experience.service[{yr}][{v.get('name')}].url", errors)

    # Generated index.html checks
    index_path = ROOT / "index.html"
    if not index_path.exists():
        errors.append("index.html does not exist — run python3 scripts/build.py")
    else:
        html_text = index_path.read_text(encoding="utf-8")
        # Check all local src/href paths resolve
        for attr, val in re.findall(r'(src|href)="([^"]+)"', html_text):
            if val.startswith(("http://", "https://", "mailto:", "#", "data:")):
                continue
            check_local_path(val, f"index.html {attr}='{val}'", errors, warnings)

    if not (ROOT / ".nojekyll").exists():
        errors.append("Missing .nojekyll file at repository root")

    if warnings:
        print("WARNINGS:")
        for w in warnings:
            print(f"  - {w}")

    if errors:
        print("ERRORS:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(
        f"OK: validated {len(projects.get('projects', []))} projects, "
        f"{len(pubs.get('publications', []))} publications, "
        f"{len(patents.get('patents', []))} patents, "
        f"{len(exp.get('work', []))} work roles, "
        f"{len(exp.get('education', []))} education entries, and index.html."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
