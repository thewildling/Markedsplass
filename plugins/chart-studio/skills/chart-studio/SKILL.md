---
name: chart-studio
description: Create a chart (line or bar) from Statistics Norway (SSB) data or a CSV, in the house design of blues with beige/soft-orange accents. Use when the user asks to show, plot, graph, chart or visualise numbers such as inflation, prices, interest rates or population.
---

# Chart Studio

Make one clear chart that a non-specialist understands in five seconds.

## Steps

1. **Find the data.**
   - If the user already has a CSV, use it. Format: first column = labels (years, months, categories), other columns = one series each.
   - Otherwise fetch it from SSB. Find a table with the `search_tables` tool (norway-stats plugin) or pick one from `references/ssb-tables.md`, then run:
     ```bash
     python scripts/fetch_ssb.py <table-id> <Dimension>=<codes> ... --out data.csv
     ```
     Example: `python scripts/fetch_ssb.py 14711 ContentsCode=KpiAar Tid=from:2000 --out data.csv`
2. **Pick the chart type** using `references/design-guide.md`: `line` for change over time, `bar` for comparing categories or a short series.
3. **Draw the chart:**
   ```bash
   python scripts/make_chart.py data.csv --type line --title "..." --subtitle "..." --source "Statistics Norway, table 14711" --out chart.html
   ```
   Add `--highlight-last` to mark the newest value with the accent colour.
4. **Tell the user** where the file is (it opens in any browser) and give a one-sentence takeaway of what the chart shows.

## Rules

- Always use the design in `assets/palette.json` — never other colours.
- Titles state the finding ("Prices have doubled since 2000"), subtitles state the measure and unit.
- Always include the source line.
- Max 4 series in one chart. If there are more, ask which ones matter or make several charts.
