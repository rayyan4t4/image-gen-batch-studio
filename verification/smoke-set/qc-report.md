# QC Report - smoke-set

Items: 4 | Passed: 1 | Failed: 3
Palette threshold: 60.0 | Ratio tolerance: 2% | Min file size: 5120 bytes

## Failures

- 02-forest-path - dimensions 800x800 (ratio 1.000) do not match preset 16:9 1920x1080 (ratio 1.778) within 2% tolerance
- 03-teapot-still-life - dominant palette distance 175.2 exceeds threshold 60.0 from the style profile palette
- 04-hero-cat-winter - missing output file (expected 04-hero-cat-winter.<ext>)

## Results

| # | File | Status | Palette distance |
|---|------|--------|------------------|
| 1 | 01-hero-cat.png | pass | 25.1 |
| 2 | 02-forest-path.png | failed | 25.5 |
| 3 | 03-teapot-still-life.png | failed | 175.2 |
| 4 | (missing) | failed | - |
