# 3d-printing-models: notes for Claude

Owner: Luke Quinn (GitHub `lquinn1`).

## Commits and pushes

- Committing model work and pushing it **directly to `main`** of this repository is the normal workflow, and the owner pre-approves it. No branch or pull request is needed. Push when a change is complete; don't stop to ask first.
- Never force-push, rewrite published history, or delete other models' folders.

## Repo conventions

- Every model lives in its own folder under `models/`, copied from `models/_template`, with a `README.md` that has the template's front matter (title, category, status, material, printer, tags, thumbnail, summary).
- Typical layout: `files/` (STL + STEP), `source/` (CadQuery scripts), `images/` (renders).
- After adding or changing a model, rebuild the root index with `python3 scripts/build_index.py` and commit it in the same change.
- Printer: Voron 2.4 R2, 350 mm bed. Deliverables are STL and STEP.
