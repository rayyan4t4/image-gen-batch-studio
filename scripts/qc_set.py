#!/usr/bin/env python3
import argparse
import json
import math
import re
import sys
from pathlib import Path

from PIL import Image

EXT_FORMATS = {".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG", ".webp": "WEBP"}
MIN_BYTES = 5 * 1024
RATIO_TOLERANCE = 0.02


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def parse_palette(profile_text):
    in_palette = False
    hexes = []
    for line in profile_text.splitlines():
        m = re.match(r"^##\s+(.*)$", line)
        if m:
            in_palette = m.group(1).strip().lower().startswith("palette")
            continue
        if in_palette:
            hexes.extend(re.findall(r"#[0-9a-fA-F]{6}\b", line))
    return [hex_to_rgb(h) for h in hexes]


def dominant_colors(path, count=5):
    img = Image.open(path).convert("RGB")
    img.thumbnail((128, 128))
    q = img.quantize(colors=count, method=Image.MEDIANCUT)
    palette = q.getpalette()
    counts = sorted(q.getcolors(), reverse=True)
    total = sum(c for c, _ in counts)
    return [(palette[idx * 3:idx * 3 + 3], c / total) for c, idx in counts]


def palette_distance(path, palette):
    dist = 0.0
    for (r, g, b), weight in dominant_colors(path):
        nearest = min(math.dist((r, g, b), p) for p in palette)
        dist += nearest * weight
    return dist


def main():
    ap = argparse.ArgumentParser(description="Run deterministic QC over a generated set")
    ap.add_argument("set_dir", help="set folder containing manifest.json and style-profile.md")
    ap.add_argument("--palette-threshold", type=float, default=60.0,
                    help="max weighted dominant-colour distance from the profile palette (default: 60)")
    args = ap.parse_args()

    set_dir = Path(args.set_dir)
    manifest_path = set_dir / "manifest.json"
    profile_path = set_dir / "style-profile.md"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    palette = parse_palette(profile_path.read_text(encoding="utf-8"))
    if not palette:
        print(f"error: no palette hexes found in {profile_path}", file=sys.stderr)
        return 1

    files = [p for p in set_dir.iterdir() if p.is_file()]
    results = []
    for item in manifest["items"]:
        qc = item["qc"]
        reasons = []
        slug = item["slug"]
        exact = re.compile(rf"^{item['index']:02d}-{re.escape(slug)}\.(png|jpg|jpeg|webp)$", re.IGNORECASE)
        match = next((p for p in files if exact.match(p.name)), None)
        contains = next((p for p in files if slug in p.name and p.suffix.lower() in EXT_FORMATS), None)
        target = match or contains

        if target is None:
            item["status"] = "failed"
            qc["reasons"] = [f"missing output file (expected {item['file_stem']}.<ext>)"]
            results.append((item, target, qc["reasons"]))
            print(f"FAIL {item['file_stem']}: missing output file")
            continue

        qc["naming_ok"] = match is not None
        if match is None:
            reasons.append(f"filename '{target.name}' does not match convention {item['file_stem']}.<ext>")

        size_bytes = target.stat().st_size
        qc["size_ok"] = size_bytes > MIN_BYTES
        if not qc["size_ok"]:
            reasons.append(f"file size {size_bytes} bytes is not over {MIN_BYTES} bytes")

        try:
            with Image.open(target) as img:
                actual_w, actual_h = img.size
                fmt = img.format
        except Exception as e:
            item["status"] = "failed"
            qc["reasons"] = reasons + [f"unreadable image: {e}"]
            results.append((item, target, qc["reasons"]))
            print(f"FAIL {item['file_stem']}: unreadable image")
            continue

        expected_ratio = item["width"] / item["height"]
        actual_ratio = actual_w / actual_h
        qc["dimensions_ok"] = abs(actual_ratio - expected_ratio) / expected_ratio <= RATIO_TOLERANCE
        if not qc["dimensions_ok"]:
            reasons.append(
                f"dimensions {actual_w}x{actual_h} (ratio {actual_ratio:.3f}) do not match "
                f"preset {item['aspect']} {item['width']}x{item['height']} (ratio {expected_ratio:.3f}) "
                f"within 2% tolerance"
            )

        qc["format_ok"] = fmt in ("PNG", "JPEG", "WEBP") and EXT_FORMATS.get(target.suffix.lower()) == fmt
        if not qc["format_ok"]:
            reasons.append(f"format '{fmt}' does not match extension '{target.suffix}' or is not PNG/JPEG/WEBP")

        dist = palette_distance(target, palette)
        qc["palette_distance"] = round(dist, 1)
        qc["palette_ok"] = dist <= args.palette_threshold
        if not qc["palette_ok"]:
            reasons.append(
                f"dominant palette distance {dist:.1f} exceeds threshold {args.palette_threshold:.1f} "
                "from the style profile palette"
            )

        qc["reasons"] = reasons
        item["status"] = "pass" if not reasons else "failed"
        results.append((item, target, reasons))
        print(f"{'PASS' if not reasons else 'FAIL'} {item['file_stem']}" + ("" if not reasons else ": " + "; ".join(reasons)))

    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    passed = sum(1 for it in manifest["items"] if it["status"] == "pass")
    failed = [it for it in manifest["items"] if it["status"] != "pass"]
    lines = [
        f"# QC Report - {set_dir.name}",
        "",
        f"Items: {len(manifest['items'])} | Passed: {passed} | Failed: {len(failed)}",
        f"Palette threshold: {args.palette_threshold:.1f} | Ratio tolerance: 2% | Min file size: {MIN_BYTES} bytes",
        "",
        "## Failures",
        "",
    ]
    if failed:
        for it in failed:
            lines.append(f"- {it['file_stem']} - " + "; ".join(it["qc"]["reasons"]))
    else:
        lines.append("- None. Every item passed.")
    lines += ["", "## Results", "", "| # | File | Status | Palette distance |", "|---|------|--------|------------------|"]
    for item, target, _ in results:
        name = target.name if target else "(missing)"
        dist = item["qc"]["palette_distance"]
        lines.append(f"| {item['index']} | {name} | {item['status']} | {dist if dist is not None else '-'} |")
    lines.append("")
    report_path = set_dir / "qc-report.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote QC report: {report_path} ({passed} pass, {len(failed)} failed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
