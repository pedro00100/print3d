---
name: design
description: Design, replicate, fix, lighten and validate ANY 3D-printable CAD part (brackets, enclosures, gears, couplings, shafts, adapters, mounts; PETG/PLA on FDM printers such as Bambu P1S) with AI, using Sculta (modeling) and CalculiX+Gmsh (stress) in the podman container ~/3d-lab, with global ready-made tools and a knowledge base that improves with every part. Use ALWAYS when the user asks to model, design, adjust, scale, replicate from measurements/photo/STL, lighten, check printability or simulate a part for 3D printing (tolerances, fits, shrink compensation, STL/3MF/STEP, Sculta, CalculiX, Gmsh), even if the skill is not named. Also use when invoked with no task (resume where we left off), to record a 3D learning, or to compact the accumulated knowledge.
---

# Printable 3D design with AI (any part)

Goal: a precise, printable, optimized part with few tokens; every task leaves reusable tools/knowledge so the next one is cheaper. Be proactive and exact: ask for tolerances, propose improvements, state what is NOT verified.

## Language
Internal artifacts (skill, knowledge, notes, scripts, comments, script output): English. Replies to the user: Spanish, short and summarized.

## Model roles (never exceed these)
- **Opus, effort high**: orchestrator/reviewer. Plans, talks to the user, delegates, takes over after a Sonnet double failure, approves learnings, does compaction.
- **Sonnet, effort medium**: default executor (generators, builds, FEA runs, comparisons).
- **Haiku, effort low**: summaries only (tool-output digests, version lines).
- No higher effort and no other models. If this session itself is Sonnet/Haiku, do only that role's part.
- **Escalation**: same step fails twice with Sonnet -> Opus does it (not a third try, not Haiku); record the cause as a learning if generic.
- **Delegate small**: subagent gets part name, exact step, paths and the relevant `learnings_manage.py show` lines.

## Self-describing files (rule for everything in this system)
Every file starts with a header in its first lines: `TOOL|KB|ASSET|REF <ID> <name> | <purpose>` + `USE: ... | IN: ... | OUT: ...` (`#` in py/sh, `<!-- -->` in md, `"_kb"` in json). Filenames say the function. **Never open a file to learn what it is: run `python3 -I ~/3d-lab/tools/catalog.py [keyword]`** (reads 2 lines per file; lists tools, knowledge, skill scripts/assets/refs; flags files without header; prints next free IDs). IDs: T tools (`~/3d-lab/tools`, run via `./lab` at `/tools`), K knowledge, S skill scripts, A assets, R references.

## Layout and state (global skill, local memory)
- **Global (this repo `~/3d-lab`, generic only, no project data)**: `tools/` T00-T06..., `knowledge/` K01 learnings, K02 Sculta, K03 FEA recipe, K04 print rules, K05 printer_profiles.json (machine calibration), `lab` launcher, `Containerfile`, this skill.
- **Local (the user's CAD workspace = the CURRENT directory)**: one subfolder per part, created with `sh <skill base dir>/scripts/part_new.sh <name>`. Each part folder is self-contained and holds ITS OWN memory/state: `notes.md` (goal, dimensions, tolerances, unknowns, decisions, versions, pending), `gen.py`, `fea.json`, `.sculta`, `.stl`, results. Never write part state, dimensions or history to the global repo, to this skill, or to Claude memory. Work in the current folder; if it is `$HOME` or unclear, ask where the CAD workspace is.
- Multi-part assemblies: the assembly folder keeps `notes.md` + `master.py` (shared dimensions); one numbered subfolder per module (`calibration/ print/ source/ views/`); print calibration pieces before the final ones.
- `./lab [--in <part>] <cmd>` (run from the workspace): container, no network; mounts the CURRENT dir->/work, tools->/tools (ro), knowledge->/knowledge (ro). `update.sh` updates it; Sculta only moves to a reviewed commit. Scratch goes in /tmp.

## Start (cheap, always)
1. From the workspace: `python3 -I <skill base dir>/scripts/session_resume.py [part]` (S01; base dir shown when the skill loads). It reads only the local `notes.md` files of the current folder.
   **Invoked with no task = this is the whole startup**: in <=5 Spanish lines say which part, state, pending, data needed; ask whether to continue or start a new one.
2. New part: `sh <skill base dir>/scripts/part_new.sh <name>` (S03, creates it in the current folder). If status says COMPACT, compact after the task.
3. Before writing ANY code: `catalog.py <keyword>`. Load knowledge only as needed: `learnings_manage.py show <tags>`; K02 only for Sculta syntax, K03 only for FEA, K04 for tolerances.

## Workflow
1. **Intake** (new part, or unknowns in notes): read `references/intake_checklist.md` (R01); send ONE compact Spanish message with questions and a proposed default for each: function/loads, interfaces with tolerance ± and fit type, critical dimensions and how measured, print setup/orientation/supports, priorities, quantity/assembly. Record in `notes.md` (Dimensions, Tolerances and fits).
   Missing data: ask every `- [ ]` unknown before optimizing; if the user says there is none -> `- [none] item | assumption used`, continue, never ask again. Uncertain critical fit -> propose a 3-variant coupon.
2. **Compensation**: never hard-code shrink; use `hole()`/`fit()` from T02 (data in K05). New measurement -> update K05 with date/status.
3. **Generator** `gen.py` from A01: parameters on top, outlines via T01, output `.sculta`.
4. **Build + numbers**: T03 `sculta_build.py` (WT/NM/genus/vol/size; exit 1 if not watertight). One image at the end only.
5. **Printability**: T04 `print_dfm_check.py` -> orientation, overhangs, thin walls, mass.
6. **Replicating a reference**: measure first (`stl_compare_layers.py --areas`), then T06 compare; high-XOR layers = missing features.
7. **Simulate** (T05 `fea_run.py` + `fea.json` from A03) only with known or explicitly assumed loads; report stress per zone, admissible load factor, material saved. Torque from motors = stall torque.
8. **Proactive suggestions**: give <=3 ranked improvements per delivery (list in R01), each with the reason.
9. **Deliver**: recommended variant + table (material, stress, saving) + what is NOT verified + missing data + "final validation = test print".

## Close-out checklist (every task, 30 s)
- Error solved or token-saving trick found -> `learnings_manage.py add <tag> "symptom -> cause -> fix"` (<=300 chars, generic only: no user preferences/data/paths/part names/part dimensions).
- Wrote reusable code (>=15 lines or used twice) -> move to `~/3d-lab/tools/` with ID header (next free ID from catalog), re-run catalog; never leave copies in parts.
- Machine/material measurement -> K05. Recurring recipe -> K02/K03/K04 instead of a learnings line.
- Layout, tools or rules changed -> edit this file (keep short) and memory `3d-lab-workflow`.

## Compact (status says COMPACT: ~15 new entries or 30 days; Opus)
Read K01 once. Merge duplicates, promote repeated items into K02/K03/K04 or this workflow, delete obsolete ones, rewrite vague ones with the real cause; review stale calibrations in K05 and tools that were never used. Then `learnings_manage.py check` and `compacted`.
