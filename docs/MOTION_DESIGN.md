# Midnight Engineering — Motion Design

Status: **draft v0.2 (Phase 2)** — specification for Phase 3. Phase-1 constraints are binding:
animations start when the page loads (not on scroll), CSS and SMIL both work, external resources do not,
and filters must never sit on animated layers.

## 1. Principles

1. **One protagonist per viewport.** Only one T1/T2 animation should compete for attention at a time.
2. **Meaning first.** Every motion shows a process: cutting stone, a request travelling, a week of work, light found.
3. **Beats of 3 · 5 · 7 seconds**, cycles of **21 s** or **35 s**, with long holds. Nothing loops faster than 3 s.
4. **Rest is part of the design.** Each loop spends ≥ 40 % of its cycle still, so the plate reads as a finished drawing.
5. **Cheap to render.** ≤ 40 animated nodes per asset; animate `transform`, `opacity`, `stroke-dashoffset`, SMIL `points`; no animated filters or blend modes.
6. **Reduced motion is a designed state**, not an absence: the final frame is composed to stand alone (CSS `@media (prefers-reduced-motion)` inside every SVG + `<picture>` static source for T1/T2).

## 2. Hierarchy

| Tier | Asset | Motion | Cycle |
|---|---|---|---|
| T1 | Hero — The Ashlar | Construction lines draw (3 s) → chisel passes remove material in 3, 5, 7 cuts (vertex morph rough → hewn → true, 7 s) → light arrives on the top face, compass arc closes (3 s) → hold. Idle: a light pulse travels the specular edge every 21 s. | Intro 13 s once, idle 21 s |
| T2 | System flow — Build | Request pulses travel the request path; one async pulse branches to queue → AI orchestrator → model APIs and returns. Staggered so at most 3 pulses are visible. | 21 s |
| T2 | Blueprint — Design | Axes → hidden edges (dashed) → visible edges → dimensions 7, 5, 3 → compass arc; hold; fade construction to 30 % and redraw. | 35 s |
| T2 | Philosophy — Knowledge into action | Steps light up group by group (Design → Build → Refine), the trajectory reaches the light, then everything holds. Orbits turn only during the climb (≥ 40 % of the cycle is still). | 35 s |
| T3 | Identity strip | Vertical ticker through the 7 focus terms; 3 s on each term, 0.6 s transition. **Starts after the hero intro (13 s delay)** so the first viewport has one protagonist. | 7 × 3 s = 21 s |
| T3 | Activity | Energy sweep: a translucent band (≤ 16 % opacity) crosses the calendar left → right; cells never change colour. Monthly bars do not move. | 21 s (sweep 5 s) |
| T3 | Signature | Monogram strokes draw (A legs, arc, H, square mark) then ∴ appear one by one; long hold. Kept as a long cycle (approved) because a one-shot animation at the bottom of the page would already be finished when the reader arrives (Phase 1, T09). | 21 s (draw 3 s, hold 18 s) |
| T4 | Divider | One point travels the hairline. | 35 s |

## 3. Easing

| Name | Curve | Use |
|---|---|---|
| chisel | `0.7 0 0.2 1` | Cuts and morph steps: decisive start, precise stop |
| settle | `0.2 0.8 0.2 1` | Labels, dimensions, arrival of light |
| drift | `0.45 0 0.55 1` | Orbits, ticker, sweeps |

## 4. Ashlar morph specification

- One `Block(1,1,1,n=3)` vertex model: 8 corners + 3 points per edge, shared by the three visible faces.
- Keyframes: `roughen(1.0)` → `roughen(0.6)` → `roughen(0.28)` → `roughen(0)`, each reached through a visible cut line (construction stroke) 0.4 s before the vertices move.
- Rough stone carries static grain; grain fades out as the stone becomes true (opacity, not filter animation).
- SMIL `<animate attributeName="points">` per face with identical `keyTimes` so faces stay closed.

## 5. Reduced-motion and static states

| Asset | Static frame |
|---|---|
| Hero | True stone inside the grained rough block, compass arc closed, light on the top face |
| Identity strip | First term large, next term quiet below; no motion |
| System flow | Pulses frozen at mid-path on the main edges |
| Blueprint | Complete drawing with dimensions |
| Philosophy | All steps lit; light with orbits |
| Activity | Calendar without sweep |
| Signature | Complete monogram with ∴ |

The Phase-2 sketches are these static frames; Phase 3 builds the motion on top of them without changing composition.

## 6. Performance budget

- ≤ 120 KB hero, ≤ 80 KB other assets, ≤ 600 KB total README payload.
- Measure in Phase 3 with GPU: target ≥ 50 fps while two animated assets are in view.
