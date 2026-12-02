# Tvijor design system

## Color and type

| Token | Dark | Light | Role |
| --- | --- | --- | --- |
| Background | `#151619` | `#faf9f5` | Page |
| Panel | `#1b1d21` | `#ffffff` | Terminal, table and controls |
| Ink | `#f3f0e7` | `#17181b` | Primary text |
| Muted ink | `#b9b7b0` | `#53565f` | Body text on panels and subdued headlines |
| Line | `#72747c` | `#777982` | Boundaries and dividers |
| Accent ink | `#f5db56` | `#665100` | Links, prompts and focus rings |
| Accent fill | `#f5db56` | `#f5db56` | Primary controls with `#17181b` text |

Use Arial / Helvetica as the grotesk stack and DejaVu Sans Mono / system monospace for prompts, states, labels and filenames. Local fonts keep the prototype self-contained. Body is 16px with a 1.55 line height. Large type scales between 48px and 84px. Supporting headings scale from 32px to 52px.

WCAG AA targets are 4.5:1 for normal text and 3:1 for large text and relevant control boundaries. The dark and light token pairs used for text and controls are checked against those thresholds. State always has a text label.

## Layout

- Twelve-column desktop grid within 1,160px. The hero uses two equal tracks with a 36px gap.
- Sections use a short left rail and an open content area. Each major section starts on a rule.
- Spacing scale is 8, 12, 16, 24, 32, 48, 64 and 88px. Below 800px, sections stack and gutters shrink to at least 16px.
- The comparison uses a semantic table with a scoped horizontal scrolling region at narrow widths. The rest of the page reflows without horizontal scrolling.
- Respect the system color scheme until the reader chooses a theme. Keep theme state in the open page only.

## Components and states

- **Copy control.** The repository commands remain selectable. Copy confirms with a label and live status, with a manual selection fallback. Planned installation is text only.
- **Terminal.** Use a single framed panel, square geometry, two command blocks and a labeled fixture output. Wrap long paths on small screens. No blinking cursor.
- **Roadmap.** Three ruled rows. Use the same state vocabulary for future entries: Shipped, In progress and Planned. The prototype uses Shipped and Planned.
- **Comparison.** Compact headers, row labels and cell text with visible separators. Narrow screens keep the region keyboard-focusable.
- **FAQ.** Native disclosure controls, visible keyboard focus and a static layout.

## Brand assets

- **Index bracket** — an open bracket and two aligned transcript lines. Primary mark.
- **Split log** — two stacked log rows with separate gutters. Alternate.
- **Review corner** — a geometric check framed by document corners. Alternate.
- **Favicon** — a compact index bracket on graphite with lemon ink.
- **GitHub social preview** — 1280 × 640 PNG, with title and the shipped local workflow.
- **README hero** — 1280 × 480 PNG, with a terminal excerpt from synthetic fixtures.

The graphic assets use original geometric marks and no third-party brand artwork.
