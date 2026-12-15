# Design System — SevaMitra AI

## 1. Colour & Background System (`frontend/src/styles/tokens.css`)

### Brand Five (Buttons, Links, Icons, Borders, Text)
| Token | Value | Role |
|---|---|---|
| `--ink` | `#2C3531` | Primary text and headings on light surfaces |
| `--ink-muted` | `rgba(44, 53, 49, 0.78)` | Secondary/helper copy |
| `--ink-soft` | `rgba(44, 53, 49, 0.62)` | Tertiary metadata |
| `--teal` | `#116466` | Links, active nav pill, focus border, hero highlight |
| `--teal-dark` | `#0C4B4D` | Eyebrow labels on light surfaces, primary button hover |
| `--gradient-teal` | `linear-gradient(180deg, #157678 0%, #0C4B4D 100%)` | Primary button top-light fill |
| `--sand` | `#D9B08C` | Warm card borders (`--border-warm`, `--border-warm-soft`), `Sample data` badge |
| `--peach` | `#FFCB9A` | Section underline bar (`48×4px`), category icon circles, active language pill, focus ring |
| `--mist` | `#D1E8E2` | Light text on dark surfaces, subtle borders |

### Background System (Surfaces Only)
| Token | Value | Role |
|---|---|---|
| `--bg-page` | `#FBF7F1` | Default warm ivory page background, Categories & Results sections |
| `--bg-cream` | `#F3EBDD` | Hero gradient start, warm feature panels |
| `--bg-sage` | `#EAF3F0` | Hero gradient end, How It Works band, sticky summary panels |
| `--bg-sage-deep` | `#DCEBE6` | Form input fills, quick example chips, subtle panels |
| `--bg-peach-tint` | `#FFF1E0` | Advisory banner, warm notices, error alerts |
| `--bg-deep-teal` | `#0B3B3D` | Trust band dark surface |
| `--bg-deep-ink` | `#1F2926` | Two-tier header and footer dark surface |
| `--surface` | `#FFFFFF` | Elevated cards sitting on tinted backgrounds |

### Contrast Guardrails
- Light backgrounds (`--bg-page`, `--bg-cream`, `--bg-sage`, `--bg-sage-deep`, `--bg-peach-tint`, `--surface`): always use `--ink` (`#2C3531`) or `--teal` / `--teal-dark` text.
- Dark backgrounds (`--bg-deep-teal`, `--bg-deep-ink`): always use `--surface` (`#FFFFFF`), `--mist`, `--peach`, or `--sand` text. Never place `--ink` or `--teal` on dark surfaces.
- Eligibility never relies on colour alone: `EligibilityChip` renders an inline SVG icon + text (`Likely eligible`, `More information needed`, `Not eligible`, `Met`, `Unmet`, `Unknown`).

---

## 2. Typography V2 (`frontend/src/styles/tokens.css` & `base.css`)
- **Self-hosted `@fontsource` fonts:** `Plus Jakarta Sans` (`600`, `700`, `800`), `Inter` (`400`, `500`, `600`), `Noto Sans Telugu` (`400`, `600`), `Noto Sans Devanagari` (`400`, `600`).
- **Fluid Scale:**
  - `--fs-display`: `clamp(2.5rem, 4.5vw, 3.5rem)` · weight `800` · line-height `1.1` (Hero title only)
  - `--fs-h1`: `clamp(2rem, 3.4vw, 2.5rem)` · weight `700` · line-height `1.2`
  - `--fs-h2`: `clamp(1.625rem, 2.6vw, 2rem)` · weight `700` · line-height `1.25` (with `48×4px` `--peach` underline bar)
  - `--fs-h3`: `1.375rem` · weight `700` · line-height `1.3`
  - `--fs-lead`: `1.3125rem` · weight `400` · line-height `1.6`
  - `--fs-body`: `1.125rem` · weight `400` · line-height `1.65` (`68ch` max width, `text-wrap: pretty`)
  - `--fs-ui`: `1.0625rem` · weight `600` · line-height `1.4`
  - `--fs-small`: `1rem` · weight `400` · line-height `1.55`
  - `--fs-eyebrow`: `0.9375rem` · weight `700` · line-height `1.3` · uppercase `0.1em` tracking in `--teal-dark`
- **Indic scripts (`html[lang='te']`, `html[lang='hi']`):** line-height `1.8`, heading weight `600`, `0` letter-spacing, `+1px` body size.

---

## 3. Spacing, Radii, Shadows, Motion & Components
- **8px Spacing grid:** `--sp-1` (`8px`) through `--sp-12` (`96px`), max container `1200px`.
- **Radii:** `--radius-card: 20px`, `--radius-control: 14px`, `--radius-pill: 999px`.
- **Shadows:** Layered soft `--ink` shadows (`6–12%` alpha) for `--shadow-sm`, `--shadow-md`, `--shadow-lg`; `--search-halo` (`0 0 0 4px rgba(17, 100, 102, 0.22)`) on search bar focus.
- **Section Rhythm:** Header (`--bg-deep-ink`) → Hero (`--bg-cream` → `--bg-sage` with radial `--peach` glow and curved `--bg-page` SVG divider) → Categories (`--bg-page`) → How It Works (`--bg-sage`) → Trust Band (`--bg-deep-teal`) → Footer (`--bg-deep-ink`).
- **Motion:** Hero staggered entry (`60ms` stagger), `4px` card hover lift, `2px` primary button hover lift, `180ms ease-out` transitions, disabled automatically under `@media (prefers-reduced-motion: reduce)`.
