# Midnight Engineering — Motion Design

Status: **v1.0 (Phase 3, as built)**. Timings below are the ones implemented in `scripts/components/*.py` and
`scripts/lib/activity.py`; the code is the source of truth and this document explains the intent.

## 1. Platform constraints (verified on GitHub, Phase 1)

- Assets are SVGs rendered through `<img>`: CSS keyframes and SMIL run; no scripts, no hover, no external resources.
- Every animation starts when the page loads, not when it scrolls into view. Lower plates are met mid-cycle, so
  every cycle holds ≥ 40 % of its time still and reads as a finished composition at any frame.
- Reduced motion is honoured twice: `<picture media="(prefers-reduced-motion: reduce)">` serves a static twin, and
  every animated file carries `@media (prefers-reduced-motion: reduce)` (CSS stops on the resting state, SMIL layers
  `.smil` are hidden, static twins `.rm` are shown).

## 2. Principles

1. **Meaning first.** Every motion shows a process: cutting stone, a request being served, a year being read, a climb toward light.
2. **One protagonist per viewport.** The hero intro owns the first 15 s; the focus roll starts when it ends.
3. **Rhythm 3 · 5 · 7, cycles of 21 s and 35 s.** In the hero the proportion lives in the *pauses* between cuts.
4. **Rest is part of the design** (≥ 40 % of every cycle).
5. **Seamless loops.** Cyclic positions (focus), fades into an underdrawing (blueprint), dusk (philosophy), full-mark fade (signature).
6. **Cheap to render.** Filters never sit on moving geometry (grain on moving stone is a tiled pattern); ≤ 40 animated nodes per asset.
7. **Attributes hold the final frame.** Static builds and reduced motion show the finished composition.

## 3. Easing

| Name | Curve | Use |
|---|---|---|
| chisel | `cubic-bezier(.7,0,.2,1)` | Cuts: decisive start, precise stop |
| settle | `cubic-bezier(.2,.8,.2,1)` | Arrivals: terms, labels, risers, compass |
| drift | `cubic-bezier(.45,0,.55,1)` | Fades, orbits, walking |
| out | `cubic-bezier(.16,1,.3,1)` | Strokes drawing on, light arriving |
| linear | — | Pulses (synchronised with their energised connectors), the reading line |

## 4. Assets

| Tier | Asset | Timeline | Cycle |
|---|---|---|---|
| T1 | **Hero — The Ashlar** | 0–1.6 s floor and construction lines · cuts at 2.75–3.20, 4.95–5.55, 8.00–8.80 s (holds 1.05 / 1.75 / 2.45 s = 3:5:7), each preceded by a violet cut line; the shell of the original block dims under a veil; motto points light as each cut lands · 9.6–11.0 light arrives · 10.8–12.5 edges catch the light (top face, breath, sides) · 12.6–14.0 compass opens and measures · 14.1–14.9 ∴ closes the name. Idle: glint along the arris at 2–4 s, light breathes 4–9 s, one orbit 10–17 s. | Intro 15 s once, idle 21 s |
| T3 | **Focus roll** | Starts at 15 s. 7 terms on a cyclic track: 4.3 s hold, 0.7 s settle to the next; the reading mark breathes with each change. | 35 s |
| T2 | **Blueprint** | Pencil underdrawing always at 15 % · axes 0.2–1.8 · hidden edges 1–3.6 (mask reveal) · visible edges by face: top 3.2, right 4.75, left 6.1 · faces 6.6 · dimensions 7 → 5 → 3 at 8, 9, 10 · compass 11.2–13.2 · right angle 13 · ink fades into the underdrawing 30.5–33.5. | 35 s |
| T2 | **How I Build** | Request pulse dwells inside each node while it works; connectors energise in sync; async branch to queue → AI orchestrator → retrieval → external model → result written back; observability ticks per hop. Activity ≈ 11.6 s. | 21 s |
| T3 | **Stack** | Courses catch the light from the foundation up (1–3.8 s), the AI-assisted buttress last. | 35 s |
| T3 | **Activity** | Reading line crosses the year at constant speed (2–7 s) with a faint wake; each monthly total brightens as it is read. Cell colours never change. | 21 s |
| T2 | **Philosophy** | A point of light climbs; each flight gathers pace (0.70 → 0.55 s per step), 0.9 s held breath on landings; treads catch the light; Design / Build / Refine named when complete; trajectory to the light; long hold; dusk 30.5–33.5. | 35 s |
| T3 | **Signature** | A legs and H stems together (0.6–1.7) · arc, crossbar, right angle as one gesture (1.9–2.8) · ∴ point by point (3.1–4.2) · hold · whole mark incl. guide circle fades 19.4–20.6. | 21 s |
| T4 | **Divider** | One point walks the hairline at 16–23 s; ∴ stays still. | 35 s |

## 5. Resting frames (static twins and reduced motion)

Hero: true stone inside the dimmed rough shell, compass arc closed, light on the stone, ∴ present. Focus: first term
on the reading line. Blueprint: complete drawing. Flow: three pulses mid-path. Stack, activity, philosophy (all steps
lit), signature (complete mark) and divider (no travelling point) as composed.

## 6. Budget (measured)

Hero ≈ 80 KB, activity ≈ 70 KB (pinned glyph set), every other asset ≤ 50 KB. rAF on the GitHub page stayed at
58–60 fps in headless Chrome without GPU (Phase 1 stress probe: 19 fps).
