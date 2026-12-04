# Design guide

## Colours
| Role | Colour | Use |
|------|--------|-----|
| Navy | `#0B2545` | First / most important series |
| Blue | `#2E6DB4` | Second series |
| Light blue | `#8DB8E2` | Third series |
| Soft orange | `#E8915B` | Accent: highlight one value (e.g. the latest), or fourth series |
| Beige / sand | `#C9A27A`, `#F2E8D8` | Fifth series; background panels |
| Warm white | `#FBF8F3` | Page background |

Blues carry the data. Soft orange is used sparingly — for the one thing the viewer should notice.

## Choosing a chart
- **Line** — anything over time with more than ~8 points (inflation per month, prices per year).
- **Bar** — comparing categories, or a short time series (≤ 12 points).
- Do not use pie charts, 3D or dual axes.

## Text
- Title: the finding, in plain words. Max ~60 characters.
- Subtitle: what is measured and the unit, e.g. "Consumer price index, 2025 = 100".
- Source line at the bottom, always.
- Numbers use thin-space thousand separators and at most one decimal.
