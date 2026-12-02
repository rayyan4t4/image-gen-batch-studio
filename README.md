# Image Gen Batch Studio

An agent skill for batch image generation where every image in a set actually looks like it belongs in the set.

## The problem: style drift across a set

Ask an image model for ten images one at a time and you get ten cousins, not ten siblings. Every generation is an independent sample, and a style described in words underdetermines the pixels — so when the style is re-described fresh for each prompt, the wording shifts a little each time and the set drifts: the palette warms up, the lighting hardens, the medium slides from illustration toward render. By image seven the set no longer matches image one, and the usual fix is to start over.

## How this skill is better

Existing image-gen skills focus on model selection and prompt dialect for a single image. Existing batch tools focus on job throughput: a manifest of prompts in, files out, resume by skipping files that exist. Neither treats style consistency or output quality as something to enforce. This skill does:

- **Style-lock contract.** A set starts with a written `style-profile.md` — composition, lighting, palette with hex values, medium/finish, exclusions, golden references. The profile is pasted *verbatim* into every prompt in the set and is never edited mid-set. Most drift comes from re-describing style per image; the contract removes that variable.
- **QC-tracked manifest.** A scenes CSV compiles into `manifest.json` where every item carries its compiled prompt, its aspect preset, its mode (generate or edit), and a QC status that moves from `planned` to `pass` or `failed`. The manifest tracks quality, not just jobs.
- **Deterministic QC.** A PIL-based script checks the boring, checkable things agents get wrong: actual pixel dimensions vs the requested aspect ratio (2% tolerance), file format, file size, filename convention, and dominant-palette distance from the profile palette. Failures land in `qc-report.md` with reasons — never silently kept.
- **Edit-vs-generate discipline.** Edits and fresh generations get different prompt shapes. An edit requires a reference file and reads "change only X, keep Y identical"; a generation is the verbatim style block plus a subject slot. The two are never blurred into one call.
- **Resumable set layout.** One folder per set: `manifest.json`, `style-profile.md`, numbered outputs `NN-slug.ext`, `qc-report.md`. Resume means re-run QC and regenerate only the failed or missing items — a set is auditable weeks later.

## Usage

```bash
# 1. Scaffold a style profile and fill in every section
python3 scripts/new_style_profile.py my-set/style-profile.md

# 2. Compile a scenes CSV into a manifest with locked prompts
python3 scripts/build_manifest.py scenes.csv my-set/style-profile.md --out my-set/manifest.json

# 3. Generate the items in manifest order, saving each as NN-slug.ext in the set folder

# 4. Run QC: flips manifest statuses and writes qc-report.md
python3 scripts/qc_set.py my-set

# 5. Regenerate only the failed/missing items, then re-run QC
```

Scenes CSV columns: `slug,subject,aspect,mode,reference` — see `examples/scenes.csv` and the complete sample profile in `examples/style-profile.md`.

Aspect presets: 1:1 (1080x1080), 16:9 (1920x1080), 9:16 (1080x1920), 4:3 (1440x1080), 3:4 (1080x1440), 3:2 (1620x1080), 2:3 (1080x1620), 4:5 (1080x1350), 21:9 (2520x1080), youtube-thumb (1280x720), og-image (1200x630).

## Keywords

ai image generation, batch image generation, style consistency, prompt workflow, agent skill — a style-locked, QC-verified workflow for generating coherent image sets with an AI agent.
