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
2. **Short, coherent loops.** Every asset repeats within ~5–10 s; each loop ends where it began.
3. **Rhythm 3 · 5 · 7.** In the hero the proportion lives in the *pauses* between cuts.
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

## 4. Assets — short loops (owner's direction: every cycle within ~5–10 s)

Components are authored on a design timeline and played through `svg.timescale`, so proportions between beats are
kept when a loop is shortened. Every asset loops; nothing plays once.

| Tier | Asset | Loop | What happens |
|---|---|---|---|
| T1 | **Hero — The Ashlar** | 10 s | Three chisel passes at 0.6, 1.65 and 3.1 s (pauses 0.45 / 0.75 / 1.05 s = 3:5:7), motto points light as each lands · 3.6–6.1 s the light swells, edges catch it, the compass measures · 6.4–8.6 s one orbit and a glint over the still stone · 9.0–9.8 s the true stone gives way to a new rough block (seamless restart) |
| T3 | **Focus roll** | 2.2 s per term (7 terms, 15.4 s track) | Cyclic track, 1.6 s hold + 0.6 s settle; the reading mark breathes with each change |
| T2 | **Blueprint** | 8 s | Axes, hidden edges, edges by face, faces, dimensions 7 → 5 → 3, compass, right angle (~3.2 s) · hold · ink returns to the 15 % pencil underdrawing |
| T2 | **How I Build** | 8 s | Request through the nodes, async branch to AI, retrieval, external model, result to PostgreSQL (~4.4 s) · rest |
| T3 | **Stack** | 6 s | Courses catch the light from the foundation up, then the AI-assisted buttress |
| T3 | **Activity** | 6 s | Reading line crosses the year (0.6–3.6 s); monthly totals brighten as read; cells never change |
| T2 | **Philosophy** | 10 s | Climb with paced flights and held landings (~3.7 s), trajectory to the light, hold, dusk |
| T3 | **Signature** | 7 s | A and H together, one construction gesture, ∴ point by point (~1.4 s) · hold · fade and re-sign |
| T4 | **Divider** | 8 s | One point walks the hairline at 1–4.6 s |

## 5. Resting frames (static twins and reduced motion)

Hero: true stone inside the dimmed rough shell, compass arc closed, light on the stone, ∴ present. Focus: first term
on the reading line. Blueprint: complete drawing. Flow: three pulses mid-path. Stack, activity, philosophy (all steps
lit), signature (complete mark) and divider (no travelling point) as composed.

## 6. Budget (measured)

Hero ≈ 80 KB, activity ≈ 70 KB (pinned glyph set), every other asset ≤ 50 KB. rAF on the GitHub page stayed at
58–60 fps in headless Chrome without GPU (Phase 1 stress probe: 19 fps).
