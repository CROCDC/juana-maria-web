#!/usr/bin/env python3
"""Cut each topic's 1200x630 share image (og:image) out of its bundled photo.

The photos are mostly portrait, and a link preview crops a portrait to an arbitrary band.
Cropping here, around the same focal point the page header uses, decides what is seen.
Run it after changing a topic's `image` or `image_position`:

    pip install pillow && python -m scripts.build_share_images
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image

from app.content.topics import TOGGLEABLE_TOPICS

SIZE = (1200, 630)
IMG_DIR = Path(__file__).resolve().parent.parent / "public" / "static" / "img"


def main() -> None:
    out_dir = IMG_DIR / "share"
    out_dir.mkdir(exist_ok=True)
    for topic in TOGGLEABLE_TOPICS:
        source = max(
            IMG_DIR.glob(f"{topic.image}-[0-9]*.webp"),
            key=lambda p: int(p.stem.rsplit("-", 1)[1]),
        )
        x, y = (float(v.rstrip("%")) / 100 for v in topic.image_position.split())
        with Image.open(source) as im:
            photo = im.convert("RGB")
        scale = max(SIZE[0] / photo.width, SIZE[1] / photo.height)
        photo = photo.resize((round(photo.width * scale), round(photo.height * scale)), Image.Resampling.LANCZOS)
        left, top = round((photo.width - SIZE[0]) * x), round((photo.height - SIZE[1]) * y)
        crop = photo.crop((left, top, left + SIZE[0], top + SIZE[1]))
        crop.save(out_dir / f"{topic.slug}.jpg", quality=82, optimize=True, progressive=True)


if __name__ == "__main__":
    main()
