# GitHub Pages Catalog Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Deploy the folder as GitHub Pages with a catalog that refreshes whenever `main` receives new HTML notes.

**Architecture:** A dependency-free Python builder scans public HTML notes, reads their titles, and produces `_site` with a grouped catalog and the original note paths. GitHub Actions runs the builder and deploys `_site`; `index.html` routes the site root to `catalog.html`.

**Tech Stack:** Python standard library, static HTML/CSS, GitHub Actions, GitHub Pages.

**Spec:** `docs/superpowers/specs/2026-12-06-pages-catalog-design.md`

## Global Constraints

- Preserve `大三/OB/OB_Quiz_Study_Notes.html` without editing its content.
- Include nested non-hidden HTML notes, URL encode links, and escape displayed titles.
- Exclude generated and technical directories from the site artifact.
- Use only the Python standard library.

## Review Focus

- A Chinese nested path links to a copied file after URL decoding.
- HTML markup inside a note title displays as text rather than catalog markup.
- New HTML files appear without manually editing `catalog.html` after a push.
- Hidden and technical files do not appear in the public artifact.
- The root URL reaches the catalog and catalog links remain relative to the repository subpath.
- The builder rejects an output directory that contains or replaces its source.

---

### Task 1: Catalog builder

**Files:** Create `scripts/build_site.py`; test with `tests/test_build_site.py`.

**Interfaces:** `build_site(root: Path, output: Path) -> None` scans source and writes a deployable site.

- [x] Write an integration test for title extraction, grouping, escaping, URL encoding, copied files, and exclusions.
- [x] Run `python3 -m unittest discover -s tests -v` and see the feature fail.
- [x] Implement the builder and run the same command until it passes.

### Task 2: Static entry and deploy workflow

**Files:** Create `catalog.html`, `index.html`, `.github/workflows/pages.yml`, `.gitignore`, `README.md`.

**Interfaces:** Workflow runs `python3 scripts/build_site.py` and deploys `_site`.

- [x] Add the catalog template and root redirect, using only relative links.
- [x] Add the Actions Pages build/deploy workflow and ignore `_site`.
- [x] Run the builder, check links against copied files, and inspect the catalog in a browser.

### Task 3: Repository and live verification

**Files:** Existing source files and documentation are committed; no generated `_site` files are committed.

- [x] Review `git status` and the content to be published.
- [x] Commit on `main`, add `origin`, and push to `Raiden1121/my_note`.
- [x] Set Pages source to GitHub Actions and verify the workflow plus live root, catalog, and note URLs.
