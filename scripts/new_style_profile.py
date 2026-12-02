#!/usr/bin/env python3
import sys
from pathlib import Path

TEMPLATE = """# Style Profile - {name}

## Composition
- TODO: framing, subject placement, margins, viewpoint, layering.

## Lighting
- TODO: light source, direction, softness, contrast, time-of-day feel.

## Palette
- #FFFFFF - TODO: replace with the set's real colours, one hex per line
- #000000 - TODO

## Medium / Finish
- TODO: medium (e.g. flat illustration, photo, 3D render), texture, finish.

## Exclusions
- TODO: what must never appear (text, watermarks, neon colours, extra characters...).

## Golden references
- None yet - the first approved outputs of this set become golden references; list their file paths here.
"""


def main():
    if len(sys.argv) != 2:
        print("usage: new_style_profile.py OUTPUT_PATH")
        return 1
    out = Path(sys.argv[1])
    if out.exists():
        print(f"refusing to overwrite existing profile: {out}")
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    name = out.parent.name or "untitled-set"
    out.write_text(TEMPLATE.format(name=name), encoding="utf-8")
    print(f"wrote style profile scaffold: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
