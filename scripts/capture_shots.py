#!/usr/bin/env python3
"""Refresh the product screenshots in art/shots/ that the project prints embed.

    pip install playwright pillow && python -m playwright install chromium
    python scripts/capture_shots.py [--atlas path/to/atlas-report.png]

Captures the live sites at 1440x900 with reduced motion, then saves 1000x625
JPEGs. Atlas has no hosted demo, so its print uses a report image you pass in
(the sample in snowbros-labs/atlas/assets/screenshot-html-report.png works).
Run scripts/build_art.py afterwards.
"""
import argparse
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parents[1] / "art" / "shots"
SITES = {"amr": "https://amr-drug-repurposing.yaploft.tech/", "nova": "https://nova.snowbros.me/",
         "swiftdrop": "https://swiftdrop.snowbros.me/"}


def save(img: Image.Image, name: str) -> None:
    img = img.convert("RGB")
    img = img.crop((0, 0, img.width, min(img.height, round(img.width * 0.625))))
    img.resize((1000, 625), Image.LANCZOS).save(OUT / f"{name}.jpg", quality=78, optimize=True, progressive=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--atlas", type=Path)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        for name, url in SITES.items():
            page.goto(url, wait_until="networkidle")
            page.wait_for_timeout(2500)
            tmp = OUT / f"{name}.png"
            page.screenshot(path=tmp)
            save(Image.open(tmp), name)
            tmp.unlink()
        browser.close()
    if args.atlas:
        save(Image.open(args.atlas), "atlas")


if __name__ == "__main__":
    main()
