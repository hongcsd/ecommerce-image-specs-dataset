---
license: cc-by-4.0
task_categories:
  - image-to-image
  - tabular-classification
language:
  - en
tags:
  - ecommerce
  - shopify
  - image-compression
  - webp
  - jpeg
  - social-media
  - web-performance
pretty_name: 2026 E-Commerce & Social Platform Image Specs & Compression Benchmark
size_categories:
  - n<1K
---

# 2026 E-Commerce & Social Platform Image Specification & WebP/JPEG Compression Benchmark Dataset

A structured, reproducible **CC BY 4.0** open dataset combining:

1. **25 verified 2026 image dimension, aspect-ratio, file-size, and format specifications** across major e-commerce marketplaces (`Shopify`, `Amazon`, `Etsy`, `eBay`, `WooCommerce`) and social/web platforms (`Instagram`, `YouTube`, `Pinterest`, `TikTok`, `X`, `LinkedIn`, `Facebook`, `Open Graph`) — each linked to its official documentation URL.
2. **Reproducible WebP vs. JPEG compression & PSNR benchmark measurements** generated via deterministic high-resolution synthetic fixtures (`2048×2048` e-commerce studio product, `2048×2048` high-frequency fabric texture, and `1920×1080` SaaS UI screenshot) across quality levels `60–90`.

Curated and maintained by **[PicReady](https://picready.net/tools)** to support free, browser-local image optimization tools:

- [Shopify Image Resizer & Optimizer](https://picready.net/shopify-image-optimizer) (2048×2048 pad-without-crop, ≤200 KB WebP/JPG, ZIP export)
- [Convert & Resize Image to 16:9](https://picready.net/resize-image-to-16-9) (1920×1080 / 1280×720 local framing)
- [Compress Images to Target KB](https://picready.net/compress-image) (binary-search target-KB browser compression)
- Companion MIT code library: [`image-kb-compressor`](https://github.com/hongcsd/image-kb-compressor)

## Files Included

| File | Description |
| :--- | :--- |
| `data/platform-image-specs-2026.csv` / `.json` | 25 platform placements with recommended/min/max pixels, aspect ratios, max upload MB, target web KB, supported formats, and official doc links |
| `data/webp-jpeg-compression-benchmark.csv` / `.json` | 18 deterministic WebP vs. JPEG benchmark records with PNG baseline KB, output KB, percentage savings, PSNR (dB), `<= 200 KB` compliance flags, and bits-per-pixel |
| `scripts/generate_benchmark.py` | Fully deterministic Python + Pillow script to regenerate every benchmark row from scratch |
| `space/index.html` | Zero-dependency static HTML interactive Image Spec Lookup & Target-KB Checker |

## Reproducing the Benchmark

```bash
python3 -m pip install pillow
python3 scripts/generate_benchmark.py
```

## Schema Overview

### `platform-image-specs-2026.csv`
- `platform`, `placement`, `category` (`ecommerce` | `social` | `web`)
- `recommended_width_px`, `recommended_height_px`, `aspect_ratio`
- `min_width_px`, `min_height_px`, `max_width_px`, `max_height_px`
- `max_file_size_mb`, `target_web_kb`, `supported_formats`
- `official_doc_url`, `verified_date`

### `webp-jpeg-compression-benchmark.csv`
- `fixture`, `width_px`, `height_px`, `png_baseline_kb`, `quality`
- `jpeg_kb`, `webp_kb`, `webp_vs_jpeg_savings_pct`
- `jpeg_psnr_db`, `webp_psnr_db`
- `jpeg_under_200kb`, `webp_under_200kb`, `webp_bpp`

## Citation

See [`CITATION.cff`](./CITATION.cff).

```bibtex
@dataset{picready_ecommerce_image_specs_2026,
  title     = {2026 E-Commerce & Social Platform Image Specification and WebP/JPEG Compression Benchmark Dataset},
  author    = {{PicReady Research}},
  year      = {2026},
  version   = {1.0.0},
  doi       = {10.5281/zenodo.24742732},
  license   = {CC-BY-4.0},
  url       = {https://doi.org/10.5281/zenodo.24742732}
}
```

## License

Released under **Creative Commons Attribution 4.0 International (CC BY 4.0)**.
