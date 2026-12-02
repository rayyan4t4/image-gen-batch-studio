# Image Gen Batch Studio

## Start every set with a style profile

- Never generate a set without a style profile. Scaffold one first with `scripts/new_style_profile.py` and fill in every section before any image is made.

- Write the style profile once per set: composition, lighting, palette with hex values, medium and finish, exclusions, and golden references.

- Never edit the style profile mid-set. If the style must change, close the set, edit the profile, and start a new set under a new folder.

- Treat the first approved outputs of a set as golden references and list them in the profile so later items can be matched against them.

## Build the set from a manifest

- List every item in a scenes CSV with the columns slug, subject, aspect, mode and reference before generating anything.

- Compile the manifest with `scripts/build_manifest.py`. Every item enters the manifest with status "planned" and its QC fields null.

- Use only the aspect presets the manifest builder knows: 1:1, 16:9, 9:16, 4:3, 3:4, 3:2, 2:3, 4:5, 21:9, youtube-thumb and og-image.

- Generate items in manifest order and save each output under its manifest file stem, never under a timestamp or a free-form name.

## Keep generate and edit prompts apart

- For a generate item, compile the prompt as the style block pasted verbatim from the style profile, followed by the subject slot for that item only.

- Never re-describe the style in your own words inside a generate prompt. Rewording the style per item is how a set drifts.

- For an edit item, require a reference file. An edit item with no reference in the manifest does not run.

- Write every edit prompt in the edit shape: "change only X, keep Y identical" — name the one change, then name everything that must stay identical, including composition, lighting, palette and medium.

- Never use a generate-shaped prompt to change an existing image, and never use an edit-shaped prompt for a fresh image.

## Use the set folder layout

- Keep one folder per set and nothing outside it: `manifest.json`, `style-profile.md`, the numbered outputs `NN-slug.ext`, and `qc-report.md`.

- Number outputs with two digits in manifest order, starting at 01, so the folder sorts the way the set was planned.

- Keep the scenes CSV in the set folder as the record of what was asked for.

## Run deterministic QC before calling a set done

- Run `scripts/qc_set.py` on the set folder after generation. It checks dimensions against the aspect preset ratio within 2 percent, file format, file size over 5 KB, dominant-palette distance from the profile palette, and the filename convention.

- Let the QC script flip manifest statuses to "pass" or "failed" and write `qc-report.md`. Never mark an item passed by eye alone.

- Read every failure reason in `qc-report.md` before regenerating anything, and fix the cause the reason names: wrong size, off-palette, bad format, undersized file, wrong name or missing file.

## Resume by regenerating only what failed

- On a resume, re-run QC first so the manifest reflects the files actually on disk.

- Regenerate only the items whose status is "failed" or whose output file is missing. Never regenerate a passed item to "improve" it inside the same set.

- Re-run QC after each regeneration round and stop when every item passes or the user accepts a named failure.

- Report a set plainly as complete, or as incomplete with the failed items and their QC reasons listed.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Generate one proof item first and get it approved as a golden reference before running the rest of a large set.

- Shrink a drifting set back to the profile: compare the drifted item against a golden reference, then regenerate it with the verbatim style block rather than adding more style words.

- Split a set when one profile cannot honestly cover it, instead of stretching the profile mid-set.
