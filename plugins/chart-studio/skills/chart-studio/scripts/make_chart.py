"""Draw a line or bar chart from a CSV in the house design, as a standalone HTML file.

Usage:
  python make_chart.py data.csv --type line|bar --title "..." [--subtitle "..."]
                       [--source "..."] [--highlight-last] [--out chart.html]

CSV: first column = labels (x axis), each further column = one series.
No external dependencies; colours come from ../assets/palette.json.
"""
import argparse
import csv
import html
import json
import math
from pathlib import Path

PALETTE = json.loads((Path(__file__).parent.parent / "assets" / "palette.json").read_text(encoding="utf-8"))
W, H = 900, 520
M = {"left": 70, "right": 30, "top": 110, "bottom": 80}


def nice_ticks(lo: float, hi: float, n: int = 5):
    if lo == hi:
        hi = lo + 1
    step = 10 ** math.floor(math.log10((hi - lo) / n))
    for mult in (1, 2, 2.5, 5, 10):
        if (hi - lo) / (step * mult) <= n:
            step *= mult
            break
    start = math.floor(lo / step) * step
    ticks, t = [], start
    while t < hi + step * 0.999:
        ticks.append(round(t, 10))
        t += step
    return ticks


def fmt(v: float) -> str:
    if abs(v) >= 1000:
        return f"{v:,.0f}".replace(",", "\u2009")
    return f"{v:.1f}".rstrip("0").rstrip(".") if v != int(v) else f"{int(v)}"


def esc(s) -> str:
    return html.escape(str(s))


def build_svg(labels, series, kind, title, subtitle, source, highlight_last):
    P = PALETTE
    pw, ph = W - M["left"] - M["right"], H - M["top"] - M["bottom"]
    all_vals = [v for _, vals in series for v in vals if v is not None]
    lo = min(0, min(all_vals)) if kind == "bar" else min(all_vals)
    ticks = nice_ticks(lo, max(all_vals))
    y0, y1 = ticks[0], ticks[-1]
    y = lambda v: M["top"] + ph - (v - y0) / (y1 - y0) * ph
    n = len(labels)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="{P["font"]}">',
           f'<rect width="{W}" height="{H}" rx="14" fill="{P["background"]}"/>',
           f'<text x="{M["left"]}" y="48" font-size="24" font-weight="600" fill="{P["text"]}">{esc(title)}</text>']
    if subtitle:
        out.append(f'<text x="{M["left"]}" y="76" font-size="15" fill="{P["muted"]}">{esc(subtitle)}</text>')

    for t in ticks:  # gridlines + y labels
        out.append(f'<line x1="{M["left"]}" x2="{W - M["right"]}" y1="{y(t):.1f}" y2="{y(t):.1f}" stroke="{P["grid"]}"/>')
        out.append(f'<text x="{M["left"] - 10}" y="{y(t) + 4:.1f}" font-size="12" text-anchor="end" fill="{P["muted"]}">{fmt(t)}</text>')

    every = max(1, math.ceil(n / 12))  # x labels
    if kind == "line":
        x = lambda i: M["left"] + (i / max(1, n - 1)) * pw
    else:
        band = pw / n
        x = lambda i: M["left"] + band * (i + 0.5)
    for i, lab in enumerate(labels):
        if i % every == 0 or i == n - 1:
            out.append(f'<text x="{x(i):.1f}" y="{M["top"] + ph + 22}" font-size="12" text-anchor="middle" fill="{P["muted"]}">{esc(lab)}</text>')

    colors = P["series"]
    if kind == "line":
        for s, (name, vals) in enumerate(series):
            c = colors[s % len(colors)]
            pts = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(vals) if v is not None)
            out.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>')
            last = max(i for i, v in enumerate(vals) if v is not None)
            dot = P["accent"] if highlight_last else c
            out.append(f'<circle cx="{x(last):.1f}" cy="{y(vals[last]):.1f}" r="5.5" fill="{dot}" stroke="{P["background"]}" stroke-width="2"/>')
            if highlight_last or len(series) == 1:
                out.append(f'<text x="{x(last) - 8:.1f}" y="{y(vals[last]) - 12:.1f}" font-size="13" font-weight="600" text-anchor="end" fill="{P["text"]}">{fmt(vals[last])}</text>')
    else:
        k = len(series)
        bw = band * 0.72 / k
        for s, (name, vals) in enumerate(series):
            for i, v in enumerate(vals):
                if v is None:
                    continue
                c = colors[s % len(colors)]
                if highlight_last and k == 1 and i == n - 1:
                    c = P["accent"]
                bx = x(i) - band * 0.36 + s * bw
                top, base = y(max(v, 0)), y(min(v, 0))
                out.append(f'<rect x="{bx:.1f}" y="{top:.1f}" width="{bw - 2:.1f}" height="{base - top:.1f}" rx="3" fill="{c}"/>')
            if highlight_last and k == 1:
                v = vals[-1]
                out.append(f'<text x="{x(n - 1):.1f}" y="{y(max(v, 0)) - 8:.1f}" font-size="13" font-weight="600" text-anchor="middle" fill="{P["text"]}">{fmt(v)}</text>')

    if len(series) > 1:  # legend
        lx = M["left"]
        for s, (name, _) in enumerate(series):
            out.append(f'<rect x="{lx}" y="88" width="14" height="14" rx="3" fill="{colors[s % len(colors)]}"/>')
            out.append(f'<text x="{lx + 20}" y="100" font-size="13" fill="{P["text"]}">{esc(name)}</text>')
            lx += 40 + len(name) * 7
    if source:
        out.append(f'<text x="{M["left"]}" y="{H - 24}" font-size="12" fill="{P["muted"]}">Source: {esc(source)}</text>')
    out.append("</svg>")
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--type", choices=["line", "bar"], default="line")
    ap.add_argument("--title", required=True)
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--source", default="Statistics Norway (SSB)")
    ap.add_argument("--highlight-last", action="store_true")
    ap.add_argument("--out", default="chart.html")
    a = ap.parse_args()

    with open(a.csv, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    header, body = rows[0], [r for r in rows[1:] if r]
    labels = [r[0] for r in body]
    series = [
        (header[c], [float(r[c]) if c < len(r) and r[c].strip() else None for r in body])
        for c in range(1, len(header))
    ]
    if len(series) > 5:
        raise SystemExit(f"{len(series)} series is too many for one chart; keep 4 or fewer.")

    svg = build_svg(labels, series, a.type, a.title, a.subtitle, a.source, a.highlight_last)
    page = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{esc(a.title)}</title>'
            f'<meta name="viewport" content="width=device-width, initial-scale=1"></head>'
            f'<body style="margin:0;padding:32px;background:{PALETTE["panel"]};display:flex;justify-content:center">'
            f'<div style="width:100%;max-width:{W}px">{svg}</div></body></html>')
    Path(a.out).write_text(page, encoding="utf-8")
    print(f"Chart saved to {Path(a.out).resolve()}")


if __name__ == "__main__":
    main()
