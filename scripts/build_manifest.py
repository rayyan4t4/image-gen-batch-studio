#!/usr/bin/env python3
import argparse
import csv
import json
import re
import sys
from pathlib import Path

ASPECT_PRESETS = {
    "1:1": (1080, 1080),
    "16:9": (1920, 1080),
    "9:16": (1080, 1920),
    "4:3": (1440, 1080),
    "3:4": (1080, 1440),
    "3:2": (1620, 1080),
    "2:3": (1080, 1620),
    "4:5": (1080, 1350),
    "21:9": (2520, 1080),
    "youtube-thumb": (1280, 720),
    "og-image": (1200, 630),
}


def extract_style_block(profile_text):
    parts = []
    current = None
    buf = []
    for line in profile_text.splitlines():
        m = re.match(r"^##\s+(.*)$", line)
        if m:
            if current is not None and not current.lower().startswith("golden"):
                body = "\n".join(buf).strip()
                if body:
                    parts.append(f"## {current}\n{body}")
            current = m.group(1).strip()
            buf = []
        elif current is not None:
            buf.append(line)
    if current is not None and not current.lower().startswith("golden"):
        body = "\n".join(buf).strip()
        if body:
            parts.append(f"## {current}\n{body}")
    return "\n\n".join(parts)


def main():
    ap = argparse.ArgumentParser(description="Compile a scenes CSV + style profile into manifest.json")
    ap.add_argument("scenes", help="scenes CSV with columns slug,subject,aspect,mode,reference")
    ap.add_argument("profile", help="style-profile.md for the set")
    ap.add_argument("--out", default="manifest.json", help="output manifest path (default: manifest.json)")
    args = ap.parse_args()

    profile_path = Path(args.profile)
    style_block = extract_style_block(profile_path.read_text(encoding="utf-8"))
    if not style_block:
        print(f"error: no style sections found in {profile_path}", file=sys.stderr)
        return 1

    items = []
    with open(args.scenes, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for i, row in enumerate(rows, start=1):
        slug = (row.get("slug") or "").strip()
        subject = (row.get("subject") or "").strip()
        aspect = (row.get("aspect") or "").strip()
        mode = (row.get("mode") or "generate").strip().lower()
        reference = (row.get("reference") or "").strip() or None
        if not slug or not subject:
            print(f"error: row {i} is missing slug or subject", file=sys.stderr)
            return 1
        if aspect not in ASPECT_PRESETS:
            print(f"error: row {i} ({slug}): unknown aspect '{aspect}'", file=sys.stderr)
            return 1
        if mode not in ("generate", "edit"):
            print(f"error: row {i} ({slug}): mode must be generate or edit", file=sys.stderr)
            return 1
        if mode == "edit" and not reference:
            print(f"error: row {i} ({slug}): edit mode requires a reference file", file=sys.stderr)
            return 1
        width, height = ASPECT_PRESETS[aspect]
        if mode == "edit":
            prompt = (
                f"Edit the reference image ({reference}). "
                f"Change only: {subject}. "
                "Keep everything else identical - composition, lighting, palette, "
                "medium and all other elements unchanged.\n\n"
                f"Style block (verbatim):\n{style_block}"
            )
        else:
            prompt = f"{style_block}\n\nSubject: {subject}"
        items.append({
            "index": i,
            "slug": slug,
            "subject": subject,
            "aspect": aspect,
            "width": width,
            "height": height,
            "mode": mode,
            "reference": reference,
            "prompt": prompt,
            "file_stem": f"{i:02d}-{slug}",
            "status": "planned",
            "qc": {
                "dimensions_ok": None,
                "format_ok": None,
                "size_ok": None,
                "palette_ok": None,
                "palette_distance": None,
                "naming_ok": None,
                "reasons": [],
            },
        })

    manifest = {
        "style_profile": profile_path.name,
        "items": items,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"wrote manifest with {len(items)} items: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
