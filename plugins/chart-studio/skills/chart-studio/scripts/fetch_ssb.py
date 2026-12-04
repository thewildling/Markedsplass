"""Download data from Statistics Norway (SSB) as a CSV ready for make_chart.py.

Usage:
  python fetch_ssb.py <table-id> Dim=codes [Dim=codes ...] [--out data.csv]

Example:
  python fetch_ssb.py 14711 ContentsCode=KpiAar Tid=from:2000 --out data.csv

Codes: a comma list (08,12), * for all, top:N for the latest N, from:X for X onwards.
(SSB's own top(N)/from(X) syntax also works, but parentheses can break some shells.)

Rows are time periods; each combination of the other selected codes becomes a column.
No external dependencies.
"""
import csv
import itertools
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://data.ssb.no/api/pxwebapi/v2/tables"


def main() -> None:
    args = sys.argv[1:]
    out = None
    if "--out" in args:
        i = args.index("--out")
        out = args[i + 1]
        del args[i:i + 2]
    if not args:
        sys.exit(__doc__)
    table, selections = args[0], args[1:]

    params = [("lang", "en")]
    for sel in selections:
        dim, _, codes = sel.partition("=")
        codes = re.sub(r"^(top|from|to|bottom):(.+)$", r"\1(\2)", codes)
        params.append((f"valueCodes[{dim}]", codes))
    url = f"{API}/{table}/data?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": "chart-studio-demo"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.load(resp)
    except urllib.error.HTTPError as err:
        sys.exit(
            f"SSB rejected the request ({err.code}): {err.read().decode('utf-8', 'replace')[:500]}\n"
            f"Check the dimension codes at {API}/{table}/metadata?lang=en"
        )

    dims = data["id"]
    cats = {}
    for d in dims:
        c = data["dimension"][d]["category"]
        codes = sorted(c["index"], key=c["index"].get)
        cats[d] = [(code, c["label"][code]) for code in codes]

    time_dim = (data.get("role", {}).get("time") or ["Tid"])[0]
    others = [d for d in dims if d != time_dim]
    varying = [d for d in others if len(cats[d]) > 1]

    # Map each full combination to its value (json-stat2 values are row-major).
    values = {}
    for combo, value in zip(itertools.product(*(cats[d] for d in dims)), data["value"]):
        values[tuple(code for code, _ in combo)] = value

    series = list(itertools.product(*(cats[d] for d in others)))
    if varying:
        headers = [" / ".join(lbl for (code, lbl), d in zip(s, others) if d in varying) for s in series]
    else:
        headers = [" / ".join(lbl for _, lbl in s) for s in series]

    rows = []
    for t_code, t_label in cats[time_dim]:
        row = [t_label]
        for s in series:
            key = tuple(
                t_code if d == time_dim else s[others.index(d)][0] for d in dims
            )
            v = values.get(key)
            row.append("" if v is None else v)
        rows.append(row)

    f = open(out, "w", newline="", encoding="utf-8") if out else sys.stdout
    w = csv.writer(f)
    w.writerow([data["dimension"][time_dim]["label"]] + headers)
    w.writerows(rows)
    if out:
        f.close()
        print(f"Saved {len(rows)} rows x {len(headers)} series to {out}  ({data['label']})")


if __name__ == "__main__":
    main()
