# Design System — SevaMitra AI

## 1. Colour System (`frontend/src/styles/tokens.css`)

| Token | Value | Role |
|---|---|---|
| `--ink` | `#2C3531` | Primary text, headings, header and footer bands |
| `--ink-muted` | `rgba(44, 53, 49, 0.78)` | Secondary/helper copy |
| `--teal` | `#116466` | Primary buttons, links, active nav pill, focus border |
| `--teal-dark` | `#0C4B4D` | Primary button hover state |
| `--sand` | `#D9B08C` | Warm card borders, `Sample data` badge |
| `--peach` | `#FFCB9A` | Advisory banner, category icon circles, active language pill, focus outer ring |
| `--mist` | `#D1E8E2` | Hero panel, sticky summary cards, subtle surfaces |
| `--bg` | `#EEF6F4` | Page canvas background |
| `--surface` | `#FFFFFF` | Card and form surface |

### Contrast Guardrails
- Always use `--ink` (`#2C3531`) on `--surface`, `--mist`, `--peach`, and `--sand`.
- Always use `--surface` (`#FFFFFF`) on `--teal` / `--teal-dark`.
- Never place `--ink` on `--teal`, `--surface` on `--sand`, or `--surface` on `--peach`.
- Eligibility never relies on colour alone: `EligibilityChip` renders an inline SVG icon + text (`Likely eligible`, `More information needed`, `Not eligible`, `Met`, `Unmet`, `Unknown`).

---

## 2. Typography Scale (`frontend/src/styles/tokens.css` & `base.css`)
- **Self-hosted `@fontsource` fonts:** `Poppins` (`600`, `700`), `Inter` (`400`, `500`, `600`), `Noto Sans Telugu` (`400`, `600`), `Noto Sans Devanagari` (`400`, `600`).
- `--fs-hero`: `clamp(2.25rem, 5vw, 3.75rem)`
- `--fs-h1`: `2.25rem` | `--fs-h2`: `1.75rem` | `--fs-h3`: `1.375rem`
- `--fs-lead`: `1.25rem` | `--fs-body`: `1.125rem` (`18px` base, `1.6` line-height; `1.75` for `html[lang='te']` & `html[lang='hi']`)
- `--fs-label`: `1.0625rem` | `--fs-sm`: `1rem` (`16px` minimum everywhere)

---

## 3. Spacing, Radii, Motion & Components
- **8px Spacing grid:** `--sp-1` (`8px`) through `--sp-12` (`96px`), max container `1200px`.
- **Radii:** `--radius-card: 16px`, `--radius-control: 12px`, `--radius-pill: 999px`.
- **Shadows:** `--shadow-sm`, `--shadow-md`, `--shadow-lg` using `--ink` at low opacity.
- **Motion:** `180ms ease-out` hover/focus transitions and `200ms–220ms` card rise, disabled automatically under `@media (prefers-reduced-motion: reduce)`.
- **Reusable primitives (`frontend/src/components/`):** `Header`, `Notice`, `Footer`, `Hero`, `CategoryTile`, `SchemeCard` (`RankedSchemeCard`), `EligibilityChip`, `Button`, `FormField`, `Icon`.
