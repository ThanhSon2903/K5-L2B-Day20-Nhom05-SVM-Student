# AGENTS.md — Day 20 Road/SVM video labelling lab (student repo)

Context for AI coding assistants used by students in this repo. Students write their own
guideline, labels, reports and decisions; an assistant may explain metrics, debug scripts and
check file formats, but must not fabricate annotation results or agreement numbers.

## Do

- Use only the Python standard library (3.10+). `ffmpeg` is optional and only for `svmlab/make_clips.py`.
- Treat `svmlab/taxonomy.py` as the single source of truth for labels; regenerate `cvat/labels.json` with `make labels`.
- Run `python3 scripts/selftest.py` and `python3 -m unittest discover -s tests -t .` after any change to `svmlab/`.
- Report every conclusion with a number (the rubric deducts 5 points per unsupported conclusion).
- Keep Rule IDs (`R-<GROUP>-<n>`) identical across edge_cases.csv, CR forms, changelog, qc2_sheet.csv.
- Follow the README's assignment commands with the coach's `data/pool.txt` and verify the downloaded `data/clips` against it. Use the session code announced at the start of the lab. Only assigned clips are graded.
- Write decisions as icon + word: `✓ Release`, `⏸ Hold`, `↻ Rework` (never colour alone).
- Follow SUBMISSION.md to scrub copied CVAT XML, generate `gold_report.md`, and check the complete package with `session verify --submission`.

## Do not

- Do not add vehicle or person classes (car, motorbike, truck, bus, pedestrian, cyclist). Road elements only.
- Do not commit video clips, screenshots showing faces or licence plates, `.env` files or personal data.
- Do not add `*.xml` to `.gitignore`: CVAT exports are part of the submission.
- Do not invent agreement numbers, QC counts or pre-label rates; run the scripts on real exports.
- Do not change a guideline rule without a CR form (−5 points).
- Do not guess, brute-force or reuse another session's code, and do not annotate before the session starts: CVAT task creation time is checked.

## Label schema (Road v2.0)

| Label | CVAT shape | Attributes (mutable in bold) |
|---|---|---|
| lane | polyline | position L1/R1/L2/R2/other, style solid/dashed, color white/yellow/other, kind single/double |
| road_curb | polyline | — |
| stop_line | polyline | — |
| crosswalk | polygon | — |
| drivable | polygon | area_type direct/alternative |
| road_arrow | polygon | direction |
| road_text | polygon | — |
| traffic_light | rectangle | **color red/yellow/green/off/unknown**, type vehicle/pedestrian/beacon |
| traffic_sign | rectangle | group prohibitory/mandatory/warning/information/supplementary/other |

Kappa / α attributes: traffic_light.color, lane.style, lane.color, traffic_sign.group.

## Facts the scripts implement

- Clips: 10 s, 5 fps, 50 frames, 1280 px wide, no audio. Export format: CVAT for video 1.1, file name `team_clip_annotator.xml`.
- Matching: box/polygon IoU ≥ 0.5 with Hungarian assignment; polyline matched at mean deviation ≤ 20 px, "good" at ≤ 5 px.
- Cohen's kappa ≥ 0.8 good, < 0.6 rule needs fixing.
- Krippendorff α (nominal, 95% bootstrap CI, seed 20): ≥ 0.800 trust, 0.667–0.800 exploratory only, < 0.667 do not use.
- ID switch: max of the two one-way counts against the other annotator; a split track counts 1, a swap counts 2. Also reported per 100 track-frames.
- Flicker: attribute changes between adjacent frames that are not real changes (a one-frame blip = 2 changes; runs shorter than 3 frames).
- QC video codes: QCV-21 ID (major), QCV-22 attribute flicker (major), QCV-23 geometry jump > 10 px (minor), QCV-24 track lifecycle (major). Day 11 codes QC1-01…QC1-12 and QC2-13…QC2-20 keep their meaning.
- Decision rule in order: ≥ 1 valid severe → Rework; malformed QC rows → fix the sheet and rerun; < 60 distinct checked labels → check more; major > 5% of checked labels → Rework; pending ambiguous case → Hold; else Release. A checked label is identified by clip, frame and track ID in the chosen final export.
- Label-result points (rubric item 5): F1 linear from 0.50 → 0 to 0.85 → 15; average the per-annotator scores from independent v1 exports against team-gold.
- Session assignment: SHA-256 of salt + session code (+ team) seeds the draw from the canonical pool list. The overlap clip depends only on the session code. Six private and two stretch clips depend on team + code. `session_tag` is an 8-hex hash. The output stores this identifier and the pool fingerprint.

## Repo map

- `svmlab/` scripts (`iaa_video`, `prelabel_acceptance`, `check_tracks`, `gold_compare`, `make_clips`, `session`, `synthetic`) and helpers.
- `scripts/selftest.py` end-to-end check on a synthetic clip with known answers.
- `tests/` unit tests. `templates/` submission templates. `cvat/labels.json` CVAT raw labels.
- `lab/AGENTS.md` lab task summary. `Rubric.md` grading. `SUBMISSION.md` how to submit.
