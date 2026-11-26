"""Build the website as plain HTML, CSS and JS in docs/, ready for GitHub Pages.

    python build.py            # rebuild docs/
    python -m http.server 8001 -d docs    # preview at http://127.0.0.1:8001

Edit data.py, the templates or the files in static/, then run the build again.
New photos uploaded to static/img/staff/ are turned into portraits automatically.
"""
import shutil
from datetime import datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, pass_context

import data
from tools import make_portraits

BASE_DIR = Path(__file__).resolve().parent
STATIC = BASE_DIR / "static"
OUT = BASE_DIR / "docs"
PORTRAIT_DIR = STATIC / "img" / "portraits"
GALLERY_DIR = STATIC / "img" / "gallery"
PHOTO_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")
VIDEO_EXTENSIONS = (".mp4", ".webm")

# Where the site lives on your domain: "/" for a subdomain (fc.example.com),
# or "/fc/" for a sub-path (example.com/fc). Only the 404 page needs this,
# because GitHub Pages shows it at whatever address was mistyped.
BASE_URL = "/"

# Your custom domain for GitHub Pages, e.g. "fc.example.com" (leave empty if none).
CUSTOM_DOMAIN = "www.hellboundfc.com"


@pass_context
def url_for(ctx, name: str, path: str) -> str:
    """Path to a file in static/, relative to the page being built."""
    return f"{ctx['root']}static/{path}"


@pass_context
def link(ctx, target: str) -> str:
    """Relative link to another page, e.g. link('gallery.html') or link('index.html#squad')."""
    if ctx.get("section") == "home" and target.startswith("index.html#"):
        return target.removeprefix("index.html")  # same page: just scroll
    return ctx["root"] + target


env = Environment(loader=FileSystemLoader(BASE_DIR / "templates"), autoescape=True)
env.globals.update(club=data.CLUB, current_year=datetime.now().year, url_for=url_for, link=link)


def with_photo(person: dict) -> dict:
    portrait = PORTRAIT_DIR / f"{person['slug']}.jpg"
    return {**person, "photo": f"img/portraits/{portrait.name}" if portrait.is_file() else None}


def gallery_photos(folder: str) -> list[str]:
    """An album's photos and videos. Demo .svg files are used only until real photos exist."""
    album = GALLERY_DIR / folder
    if not album.is_dir():
        return []
    files = sorted(f for f in album.iterdir() if f.is_file())
    media = [f for f in files if f.suffix.lower() in PHOTO_EXTENSIONS + VIDEO_EXTENSIONS]
    if not media:
        media = [f for f in files if f.suffix.lower() == ".svg"]
    return [f"img/gallery/{folder}/{f.name}" for f in media]


def write(page: str, template: str, section: str | None = None, root: str | None = None, **context) -> None:
    depth = page.count("/")
    root = root or ("../" * depth if depth else "./")
    html = env.get_template(template).render(root=root, section=section, **context)
    target = OUT / page
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding="utf-8")
    print("  ", page)


def copy_static(albums: list[dict]) -> None:
    """Copy only what the site uses (not the original uploads or zip files)."""
    for folder in ("css", "js"):
        shutil.copytree(STATIC / folder, OUT / "static" / folder)
    (OUT / "static" / "img").mkdir(parents=True)
    shutil.copy2(STATIC / "img" / "crest.svg", OUT / "static" / "img" / "crest.svg")
    shutil.copytree(PORTRAIT_DIR, OUT / "static" / "img" / "portraits")
    for album in albums:
        dest = OUT / "static" / "img" / "gallery" / album["folder"]
        dest.mkdir(parents=True)
        for photo in album["photos"]:
            shutil.copy2(STATIC / photo, dest)


def main() -> None:
    print("Making portraits…")
    make_portraits.main()

    players = [with_photo(p) for p in data.PLAYERS]
    staff = [with_photo(s) for s in data.STAFF]
    albums = [{**m, "photos": gallery_photos(m["folder"])} for m in data.MATCH_GALLERY]
    albums = [m for m in albums if m["photos"]]

    groups = {pos: [p for p in players if p["position"] == pos] for pos in data.POSITIONS}
    groups = {pos: group for pos, group in groups.items() if group}

    print(f"Building {OUT.name}/…")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()

    write("index.html", "index.html", section="home", groups=groups, staff=staff,
          totals={"players": len(players), "staff": len(staff), "albums": len(albums),
                  "photos": sum(len(m["photos"]) for m in albums)},
          latest_match=next(iter(albums), None))
    write("gallery.html", "gallery.html", section="gallery", matches=albums)
    write("contact.html", "contact.html", section="contact")
    for player in players:
        write(f"squad/{player['slug']}.html", "player.html", section="squad", player=player)
    write("404.html", "404.html", root=BASE_URL)

    copy_static(albums)
    (OUT / ".nojekyll").touch()  # serve files as-is, without Jekyll processing
    if CUSTOM_DOMAIN:
        (OUT / "CNAME").write_text(CUSTOM_DOMAIN + "\n", encoding="utf-8")
    print("Done. Preview with:  python -m http.server 8001 -d docs")


if __name__ == "__main__":
    main()
