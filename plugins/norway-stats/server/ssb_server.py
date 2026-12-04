"""A tiny MCP server for Statistics Norway's open API (https://data.ssb.no).

Speaks the Model Context Protocol over stdio (JSON-RPC, one message per line)
using only the Python standard library, so there is nothing to install.

Tools:
  - latest_inflation:  the newest 12-month change in the consumer price index
  - price_then_and_now: what an amount from one year is worth in another year
  - mortgage_rates:    latest average interest rates on new mortgages
  - search_tables:     find SSB tables about any topic
"""
import json
import sys
import urllib.parse
import urllib.request

API = "https://data.ssb.no/api/pxwebapi/v2"
PROTOCOL_VERSION = "2025-06-18"


# --------------------------------------------------------------------------- #
# SSB helpers
# --------------------------------------------------------------------------- #
def ssb_get(path: str, params: dict) -> dict:
    url = f"{API}{path}?{urllib.parse.urlencode({'lang': 'en', **params})}"
    req = urllib.request.Request(url, headers={"User-Agent": "ssb-mcp-demo"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.load(resp)


def time_series(table: str, params: dict) -> dict:
    """Return {period: value} for a json-stat2 response with a single series."""
    data = ssb_get(f"/tables/{table}/data", params)
    index = data["dimension"]["Tid"]["category"]["index"]
    periods = sorted(index, key=index.get)
    return dict(zip(periods, data["value"]))


# --------------------------------------------------------------------------- #
# Tools
# --------------------------------------------------------------------------- #
def latest_inflation(_: dict) -> str:
    cpi = time_series("14710", {
        "valueCodes[ContentsCode]": "KpiIndMnd",
        "valueCodes[Tid]": "top(13)",
    })
    periods = list(cpi)
    now, year_ago = periods[-1], periods[0]
    change = (cpi[now] / cpi[year_ago] - 1) * 100
    return (
        f"Inflation in Norway (consumer price index, 12-month change) for {now}: "
        f"{change:.1f}%.\n"
        f"Index {year_ago}: {cpi[year_ago]}, index {now}: {cpi[now]} (2025=100).\n"
        "Source: Statistics Norway, table 14710."
    )


def price_then_and_now(args: dict) -> str:
    amount = float(args["amount"])
    from_year = str(int(args["from_year"]))
    to_year = str(int(args["to_year"])) if args.get("to_year") else None
    cpi = time_series("14711", {
        "valueCodes[ContentsCode]": "KpiAar",
        "valueCodes[Tid]": "*",
    })
    to_year = to_year or list(cpi)[-1]
    for year in (from_year, to_year):
        if cpi.get(year) is None:
            first, last = list(cpi)[0], list(cpi)[-1]
            return f"No data for {year}. Available years: {first}-{last}."
    value = amount * cpi[to_year] / cpi[from_year]
    return (
        f"NOK {amount:,.0f} in {from_year} is worth about NOK {value:,.0f} in {to_year} "
        f"(prices changed by {(value / amount - 1) * 100:+.0f}%).\n"
        "Source: Statistics Norway, table 14711 (annual consumer price index)."
    )


def mortgage_rates(_: dict) -> str:
    data = ssb_get("/tables/10748/data", {
        "valueCodes[Utlanstype]": "70",          # repayment loans secured on dwellings
        "valueCodes[Sektor]": "04b",             # households
        "valueCodes[Rentebinding]": "08,12",     # floating / fixed
        "valueCodes[ContentsCode]": "RenterNyeBolig",
        "valueCodes[Tid]": "top(1)",
    })
    period = next(iter(data["dimension"]["Tid"]["category"]["index"]))
    bind = data["dimension"]["Rentebinding"]["category"]
    codes = sorted(bind["index"], key=bind["index"].get)
    lines = [f"- {bind['label'][c]}: {v}%" for c, v in zip(codes, data["value"])]
    return (
        f"Average interest rate on new mortgages for households, {period}:\n"
        + "\n".join(lines)
        + "\nSource: Statistics Norway, table 10748."
    )


def search_tables(args: dict) -> str:
    data = ssb_get("/tables", {"query": args["query"], "pageSize": 10})
    tables = data.get("tables", [])
    if not tables:
        return "No tables found. Try an English search term, e.g. 'population' or 'electricity price'."
    lines = [f"- {t['label']} (latest: {t.get('lastPeriod', '?')})" for t in tables]
    return f"Found {data['page']['totalElements']} tables. Top results:\n" + "\n".join(lines)


TOOLS = {
    "latest_inflation": (latest_inflation, {
        "description": "Get the latest inflation rate in Norway (12-month change in the consumer price index).",
        "inputSchema": {"type": "object", "properties": {}},
    }),
    "price_then_and_now": (price_then_and_now, {
        "description": "Calculate what an amount of Norwegian kroner from one year is worth in another year, "
                       "adjusted for inflation. Data from 1865 onwards.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "amount": {"type": "number", "description": "Amount in NOK"},
                "from_year": {"type": "integer", "description": "Year the amount is from, e.g. 1990"},
                "to_year": {"type": "integer", "description": "Year to compare with (default: latest year)"},
            },
            "required": ["amount", "from_year"],
        },
    }),
    "mortgage_rates": (mortgage_rates, {
        "description": "Get the latest average interest rates on new mortgages for Norwegian households "
                       "(floating vs. fixed rate).",
        "inputSchema": {"type": "object", "properties": {}},
    }),
    "search_tables": (search_tables, {
        "description": "Search Statistics Norway's tables by topic (English keywords work best).",
        "inputSchema": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "Search words, e.g. 'population'"}},
            "required": ["query"],
        },
    }),
}


# --------------------------------------------------------------------------- #
# Minimal MCP (JSON-RPC over stdio)
# --------------------------------------------------------------------------- #
def handle(msg: dict):
    method, params = msg.get("method"), msg.get("params") or {}
    if method == "initialize":
        return {
            "protocolVersion": params.get("protocolVersion", PROTOCOL_VERSION),
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "ssb", "version": "1.0.0"},
        }
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [{"name": n, **spec} for n, (_, spec) in TOOLS.items()]}
    if method == "tools/call":
        name = params.get("name")
        if name not in TOOLS:
            raise ValueError(f"Unknown tool: {name}")
        try:
            text, is_error = TOOLS[name][0](params.get("arguments") or {}), False
        except Exception as exc:  # report tool failures to the model, not as protocol errors
            text, is_error = f"Could not fetch data from SSB: {exc}", True
        return {"content": [{"type": "text", "text": text}], "isError": is_error}
    raise LookupError(method)


def main() -> None:
    for line in sys.stdin:
        if not line.strip():
            continue
        msg = json.loads(line)
        if "id" not in msg:          # notifications (e.g. notifications/initialized) need no reply
            continue
        reply = {"jsonrpc": "2.0", "id": msg["id"]}
        try:
            reply["result"] = handle(msg)
        except LookupError:
            reply["error"] = {"code": -32601, "message": f"Method not found: {msg.get('method')}"}
        except Exception as exc:
            reply["error"] = {"code": -32602, "message": str(exc)}
        sys.stdout.write(json.dumps(reply) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
