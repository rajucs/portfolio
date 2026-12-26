#!/usr/bin/env python3
"""Add photos to the portfolio gallery.

Usage:
    python3 scripts/add_photos.py ~/Downloads/Photography/IMG_1234.HEIC "Caption here" [more pairs...]
    python3 scripts/add_photos.py --rebuild      # only rewrite the gallery from photos.json

Each photo is turned to sRGB, rotated upright, stripped of all metadata
(including GPS location), saved in two sizes under assets/photos/, listed in
assets/photos/photos.json and written into index.html between the
<!-- gallery:start --> and <!-- gallery:end --> markers.
Needs: pip install pillow pillow-heif
"""
import io, json, os, re, sys, html
from PIL import Image, ImageOps, ImageCms

try:
    import pillow_heif; pillow_heif.register_heif_opener()
except ImportError:
    pass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHOTOS = os.path.join(ROOT, "assets", "photos")
MANIFEST = os.path.join(PHOTOS, "photos.json")
INDEX = os.path.join(ROOT, "index.html")
SRGB = ImageCms.createProfile("sRGB")


def load():
    return json.load(open(MANIFEST)) if os.path.exists(MANIFEST) else []


def to_srgb(im):
    icc = im.info.get("icc_profile")
    im = ImageOps.exif_transpose(im)
    if icc:
        try:
            src = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            im = ImageCms.profileToProfile(im.convert("RGB"), src, SRGB, outputMode="RGB")
        except Exception:
            im = im.convert("RGB")
    return im.convert("RGB")


def add(path, caption, items):
    slug = re.sub(r"[^a-z0-9]+", "-", os.path.splitext(os.path.basename(path))[0].lower()).strip("-")
    im = to_srgb(Image.open(path))
    for size, q, suffix in ((1800, 82, "lg"), (720, 78, "sm")):
        out = im.copy(); out.thumbnail((size, size), Image.LANCZOS)
        out.save(os.path.join(PHOTOS, f"{slug}-{suffix}.jpg"), "JPEG", quality=q, progressive=True)  # no exif saved
    w, h = out.size
    items = [i for i in items if i["slug"] != slug]
    items.insert(0, {"slug": slug, "caption": caption, "w": w, "h": h})
    return items


def render(items):
    rows = []
    for n, i in enumerate(items):
        cap = html.escape(i["caption"])
        lazy = ' loading="lazy"' if n > 3 else ""
        rows.append(
            f'      <figure class="photo"><a href="assets/photos/{i["slug"]}-lg.jpg" data-caption="{cap}">'
            f'<img src="assets/photos/{i["slug"]}-sm.jpg" width="{i["w"]}" height="{i["h"]}" alt="{cap}"{lazy} decoding="async"></a>'
            f'<figcaption>{cap}</figcaption></figure>')
    block = "\n".join(rows)
    src = open(INDEX, encoding="utf-8").read()
    src, n = re.subn(r"(<!-- gallery:start -->).*?(\n[ \t]*<!-- gallery:end -->)", lambda m: m.group(1) + "\n" + block + m.group(2), src, flags=re.S)
    if not n:
        sys.exit("Gallery markers not found in index.html")
    open(INDEX, "w", encoding="utf-8").write(src)


if __name__ == "__main__":
    os.makedirs(PHOTOS, exist_ok=True)
    items = load()
    args = sys.argv[1:]
    if args and args[0] != "--rebuild":
        if len(args) % 2:
            sys.exit("Give each photo path followed by its caption.")
        for p, c in reversed(list(zip(args[::2], args[1::2]))):
            items = add(os.path.expanduser(p), c, items)
        json.dump(items, open(MANIFEST, "w"), indent=2, ensure_ascii=False)
    render(items)
    print(f"Gallery has {len(items)} photos.")
