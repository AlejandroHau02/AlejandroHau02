# Midnight Engineering — Motion Design

Status: **v2.0**. Timings below are the ones implemented in `scripts/components/*.py` and
`scripts/lib/activity.py`; the code is the source of truth and this document explains the intent.

## 1. Platform constraints (verified on GitHub, Phase 1)

- Section plates are SVGs rendered through `<img>`: CSS keyframes and SMIL run; no scripts, no hover, no external resources.
- Every animation starts when the page loads, not when it scrolls into view. Lower plates are met mid-cycle, so
  every cycle holds ≥ 40 % of its time still and reads as a finished composition at any frame.
- Reduced motion is honoured twice: `<picture media="(prefers-reduced-motion: reduce)">` serves a static twin, and
  every animated file carries `@media (prefers-reduced-motion: reduce)` (CSS stops on the resting state, SMIL layers
  `.smil` are hidden, static twins `.rm` are shown).

## 2. Principles

1. **Meaning first.** Every motion shows a process: cutting stone, a request being served, a year being read.
2. **Short, coherent loops.** Every asset repeats within ~5–10 s; each loop ends where it began.
3. **Rhythm 3 · 5 · 7.** In the cover the blows come in series of three, five and seven.
4. **Rest is part of the design** (≥ 40 % of every cycle).
5. **Seamless loops.** Cyclic positions (focus), dust that becomes stone again (cover), full-mark fade (contact).
6. **Cheap to render.** Filters never sit on moving geometry (grain on moving stone is a tiled pattern); dust shares a few keyframe sets.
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
| T1 | **Cover** | 9.8 s | 0.6–4.8 s fifteen gentle blows (3 · 5 · 7) with dust and falling chips · 4.95–5.8 s the last shell turns to particles and frees the polished cube · the same dust draws square and compass · 7.75–9.4 s the cube turns to dust and the rough stone forms again |
| T3 | **Focus roll** | 2.2 s per term (7 terms) | 1.6 s hold + 0.6 s settle; the cube turns course by course |
| T2 | **Featured project** | 7 s | Two stones lift apart (0.5–1.3 s) and are set on the same base (2.0 and 2.45 s) with dust |
| T2 | **Stack** | 8 s | The wall opens (0.5 s) and settles from the foundation up (1.7–3.5 s) with dust · a light crosses it · hold |
| T2 | **How I build** | 8 s | Request through the nodes, async branch to AI and back, over a steady trickle on every link |
| T3 | **Activity** | 7 s | A light crosses the year and lifts each busy week; heights never change |
| T3 | **Contact** | 7 s | Monogram drawn as one mark; the stone with the address is lifted and set down |

## 5. Resting frames (static twins and reduced motion)

Cover: the finished cube with square and compass. Everything else: the complete composition, exactly as the animated
version shows it at rest.

## 6. Budget

Cover ≤ 5 MB per version (WebP). Activity ≤ 120 KB, every other SVG ≤ 90 KB; `validate_assets.py` enforces the SVG limits.
