#!/usr/bin/env python3
"""
Reproducible WebP vs JPEG compression benchmark on deterministic synthetic images.
Outputs:
  - data/platform-image-specs-2026.json (converted from CSV)
  - data/webp-jpeg-compression-benchmark.csv
  - data/webp-jpeg-compression-benchmark.json

Requires: Python 3.9+ and Pillow (pip install pillow)
License: CC BY 4.0 (PicReady, https://picready.net)
"""

import csv
import io
import json
import math
import random
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageStat

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"


def psnr(img_a: Image.Image, img_b: Image.Image) -> float:
    diff = ImageChops.difference(img_a.convert("RGB"), img_b.convert("RGB"))
    stat = ImageStat.Stat(diff)
    mse = sum(stat.sum2) / (img_a.width * img_a.height * 3)
    if mse == 0:
        return 99.99
    return round(20.0 * math.log10(255.0 / math.sqrt(mse)), 2)


def make_product_studio(w=2048, h=2048) -> Image.Image:
    """2048x2048 clean studio product photo (soft gradient + geometric product subject + shadow)."""
    img = Image.new("RGB", (w, h), (247, 245, 240))
    draw = ImageDraw.Draw(img)
    # Soft studio floor gradient bands
    for y in range(0, h, 8):
        tone = int(248 - (y / h) * 26)
        draw.rectangle([0, y, w, y + 8], fill=(tone, tone - 2, tone - 6))
    # Soft elliptical shadow
    draw.ellipse([480, 1520, 1568, 1740], fill=(205, 200, 192))
    # Product tote body with stitched texture lines
    draw.rounded_rectangle([540, 560, 1508, 1620], radius=48, fill=(184, 126, 86), outline=(140, 88, 54), width=8)
    draw.rounded_rectangle([610, 640, 1438, 1520], radius=30, outline=(218, 174, 134), width=5)
    # Handle arch
    draw.arc([760, 250, 1288, 760], start=180, end=360, fill=(132, 82, 50), width=42)
    # Woven stripe details
    for x in range(620, 1430, 28):
        draw.line([(x, 660), (x, 1500)], fill=(172, 114, 76), width=3)
    # Price/brand tag card
    draw.rounded_rectangle([1210, 920, 1410, 1140], radius=16, fill=(252, 250, 245), outline=(120, 110, 98), width=4)
    draw.rectangle([1245, 980, 1375, 1005], fill=(42, 38, 34))
    draw.rectangle([1245, 1030, 1345, 1050], fill=(156, 62, 42))
    return img


def make_high_detail_texture(w=2048, h=2048) -> Image.Image:
    """2048x2048 high-frequency photographic/fabric texture stress test (seeded deterministic)."""
    rng = random.Random(20261202)
    # Build at 512x512 noise tile + fine weave overlay then scale/compose for crisp micro-detail
    img = Image.new("RGB", (w, h), (95, 112, 98))
    draw = ImageDraw.Draw(img)
    for y in range(0, h, 16):
        c1 = 75 + (y * 37) % 60
        c2 = 95 + (y * 53) % 55
        c3 = 82 + (y * 29) % 50
        draw.line([(0, y), (w, y)], fill=(c1, c2, c3), width=6)
    for _ in range(18000):
        x = rng.randint(0, w - 12)
        y = rng.randint(0, h - 12)
        r = rng.randint(40, 220)
        g = rng.randint(45, 210)
        b = rng.randint(40, 200)
        draw.rectangle([x, y, x + rng.randint(3, 12), y + rng.randint(3, 12)], fill=(r, g, b))
    return img


def make_ui_screenshot_16_9(w=1920, h=1080) -> Image.Image:
    """1920x1080 SaaS dashboard / poster graphic with sharp edges and flat panels."""
    img = Image.new("RGB", (w, h), (246, 248, 252))
    draw = ImageDraw.Draw(img)
    # Top navigation bar
    draw.rectangle([0, 0, w, 96], fill=(18, 24, 38))
    draw.rounded_rectangle([48, 24, 240, 72], radius=10, fill=(217, 119, 6))
    # Sidebar
    draw.rectangle([0, 96, 320, h], fill=(255, 255, 255))
    draw.line([(320, 96), (320, h)], fill=(224, 230, 238), width=3)
    for i in range(8):
        y = 140 + i * 74
        draw.rounded_rectangle([32, y, 288, y + 48], radius=10, fill=(238, 242, 248) if i else (254, 243, 199))
    # 3 KPI cards
    for i in range(3):
        x0 = 368 + i * 504
        draw.rounded_rectangle([x0, 140, x0 + 468, 340], radius=18, fill=(255, 255, 255), outline=(224, 230, 238), width=3)
        draw.rectangle([x0 + 32, 180, x0 + 210, 204], fill=(110, 120, 138))
        draw.rectangle([x0 + 32, 232, x0 + 310, 290], fill=(18, 24, 38))
    # Chart area with crisp bars
    draw.rounded_rectangle([368, 384, 1840, 1020], radius=20, fill=(255, 255, 255), outline=(224, 230, 238), width=3)
    for i in range(18):
        bx = 420 + i * 76
        bh = 120 + ((i * 89 + 47) % 380)
        draw.rounded_rectangle([bx, 950 - bh, bx + 48, 950], radius=8, fill=(37, 99, 235) if i % 2 == 0 else (16, 185, 129))
    return img


def encode_bytes(img: Image.Image, fmt: str, quality: int) -> bytes:
    buf = io.BytesIO()
    if fmt == "WEBP":
        img.save(buf, format="WEBP", quality=quality, method=4)
    elif fmt == "JPEG":
        img.save(buf, format="JPEG", quality=quality, optimize=True)
    elif fmt == "PNG":
        img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def main():
    # 1. Convert specs CSV -> JSON
    specs_csv = DATA_DIR / "platform-image-specs-2026.csv"
    with specs_csv.open("r", encoding="utf-8") as f:
        specs_rows = list(csv.DictReader(f))
    for row in specs_rows:
        for k in (
            "recommended_width_px",
            "recommended_height_px",
            "min_width_px",
            "min_height_px",
            "max_width_px",
            "max_height_px",
            "max_file_size_mb",
            "target_web_kb",
        ):
            row[k] = int(row[k])
        row["supported_formats"] = row["supported_formats"].split("|")
    (DATA_DIR / "platform-image-specs-2026.json").write_text(
        json.dumps(specs_rows, indent=2), encoding="utf-8"
    )

    # 2. Run deterministic compression benchmark
    fixtures = [
        ("ecommerce_product_studio_2048", make_product_studio()),
        ("high_detail_texture_2048", make_high_detail_texture()),
        ("saas_ui_screenshot_1920x1080", make_ui_screenshot_16_9()),
    ]
    qualities = [60, 70, 75, 80, 85, 90]
    rows = []

    for name, img in fixtures:
        w, h = img.size
        pixels = w * h
        png_size_kb = round(len(encode_bytes(img, "PNG", 100)) / 1024, 2)
        for q in qualities:
            jpeg_bytes = encode_bytes(img, "JPEG", q)
            webp_bytes = encode_bytes(img, "WEBP", q)
            jpeg_kb = round(len(jpeg_bytes) / 1024, 2)
            webp_kb = round(len(webp_bytes) / 1024, 2)
            jpeg_psnr = psnr(img, Image.open(io.BytesIO(jpeg_bytes)))
            webp_psnr = psnr(img, Image.open(io.BytesIO(webp_bytes)))
            webp_savings_pct = round((1.0 - (webp_kb / jpeg_kb)) * 100.0, 2) if jpeg_kb > 0 else 0.0
            rows.append(
                {
                    "fixture": name,
                    "width_px": w,
                    "height_px": h,
                    "png_baseline_kb": png_size_kb,
                    "quality": q,
                    "jpeg_kb": jpeg_kb,
                    "webp_kb": webp_kb,
                    "webp_vs_jpeg_savings_pct": webp_savings_pct,
                    "jpeg_psnr_db": jpeg_psnr,
                    "webp_psnr_db": webp_psnr,
                    "jpeg_under_200kb": jpeg_kb <= 200.0,
                    "webp_under_200kb": webp_kb <= 200.0,
                    "webp_bpp": round((len(webp_bytes) * 8) / pixels, 4),
                }
            )

    bench_csv = DATA_DIR / "webp-jpeg-compression-benchmark.csv"
    with bench_csv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    (DATA_DIR / "webp-jpeg-compression-benchmark.json").write_text(
        json.dumps(rows, indent=2), encoding="utf-8"
    )
    print(f"Wrote {len(specs_rows)} platform specs and {len(rows)} compression benchmark rows.")


if __name__ == "__main__":
    main()
