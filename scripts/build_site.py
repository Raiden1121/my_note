"""Build the static site served by GitHub Pages."""

import argparse
import html
import shutil
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote


EXCLUDED_TOP_LEVEL = {"_site", "docs", "scripts", "tests", "node_modules", "vendor"}
ROOT_ASSETS = {".html", ".css", ".js", ".svg", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".woff", ".woff2", ".ttf", ".otf", ".pdf"}
CATALOG_START = "<!-- CATALOG_START -->"
CATALOG_END = "<!-- CATALOG_END -->"


class TitleParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.inside_title = False
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "title":
            self.inside_title = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.inside_title = False

    def handle_data(self, data: str) -> None:
        if self.inside_title:
            self.parts.append(data)


def note_title(path: Path) -> str:
    parser = TitleParser()
    parser.feed(path.read_text(encoding="utf-8"))
    return " ".join("".join(parser.parts).split()) or path.stem


def public_files(root: Path, output: Path) -> list[Path]:
    files = []
    for path in root.rglob("*"):
        if not path.is_file() or path.is_symlink() or path.is_relative_to(output):
            continue
        relative = path.relative_to(root)
        if any(part.startswith(".") or part == "__pycache__" for part in relative.parts):
            continue
        if relative.parts[0] in EXCLUDED_TOP_LEVEL:
            continue
        if len(relative.parts) == 1 and relative.suffix.lower() not in ROOT_ASSETS:
            continue
        files.append(relative)
    return sorted(files, key=lambda item: item.as_posix().casefold())


def render_catalog(template: str, notes: list[tuple[Path, str]]) -> str:
    before, start, rest = template.partition(CATALOG_START)
    if not start or CATALOG_END not in rest:
        raise ValueError("catalog.html needs CATALOG_START and CATALOG_END markers")
    _, _, after = rest.partition(CATALOG_END)
    groups: dict[Path, list[tuple[Path, str]]] = defaultdict(list)
    for relative, title in notes:
        groups[relative.parent].append((relative, title))

    sections = []
    for folder, entries in groups.items():
        folder_label = " / ".join(folder.parts) if folder != Path(".") else "根目錄"
        items = []
        for relative, title in entries:
            href = html.escape(quote(relative.as_posix(), safe="/"), quote=True)
            items.append(f'        <li><a href="{href}">{html.escape(title)}</a></li>')
        sections.append(
            f'    <section class="folder"><h2>{html.escape(folder_label)}</h2><ul>\n'
            + "\n".join(items)
            + "\n    </ul></section>"
        )
    listing = "\n".join(sections) if sections else "    <p>目前沒有 HTML 筆記。</p>"
    return before + CATALOG_START + "\n" + listing + "\n    " + CATALOG_END + after


def build_site(root: Path, output: Path) -> None:
    root = root.resolve()
    output = output.resolve()
    if root.is_relative_to(output) or (output.is_relative_to(root) and output != root / "_site"):
        raise ValueError("output must be a separate directory or the source _site directory")

    files = public_files(root, output)
    notes = [
        (relative, note_title(root / relative))
        for relative in files
        if relative.suffix.lower() == ".html" and relative not in {Path("catalog.html"), Path("index.html")}
    ]
    template = (root / "catalog.html").read_text(encoding="utf-8")

    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)
    for relative in files:
        if relative == Path("catalog.html"):
            continue
        destination = output / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / relative, destination)
    (output / "catalog.html").write_text(render_catalog(template, notes), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-source", action="store_true", help="also refresh the local catalog.html")
    args = parser.parse_args()
    project_root = Path(__file__).resolve().parents[1]
    site_output = project_root / "_site"
    build_site(project_root, site_output)
    if args.write_source:
        shutil.copy2(site_output / "catalog.html", project_root / "catalog.html")
