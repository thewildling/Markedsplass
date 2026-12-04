# Demo Plugin Marketplace

A small Claude Code plugin marketplace with five everyday example plugins, made for demos.

| Plugin | What it does |
|--------|--------------|
| **meeting-minutes** | Turns messy meeting notes into clear minutes with decisions and action items. |
| **budget-buddy** | Summarises a list of personal transactions into a simple monthly spending overview. |
| **norway-stats** | MCP server with live data from [Statistics Norway (SSB)](https://data.ssb.no): inflation, what money was worth in earlier years, and mortgage rates. |
| **chart-studio** | Draws line and bar charts from SSB data (or any CSV) in a fixed design of blues with beige/soft-orange accents. |
| **plain-language** | Rewrites complicated text into short, clear plain language (a skill with only a `SKILL.md`). |

## Structure

```
.claude-plugin/marketplace.json      # Lists the plugins in this marketplace
plugins/
  <plugin-name>/
    .claude-plugin/plugin.json       # Plugin metadata
    skills/<skill-name>/
      SKILL.md                       # Instructions Claude follows
      assets/                        # Templates and sample files
      references/                    # Guidelines Claude reads when needed
      scripts/                       # Small helper scripts
    .mcp.json                        # (norway-stats) MCP server config
    server/                          # (norway-stats) MCP server code
```

The scripts and the MCP server need Python 3 and nothing else (standard library only).

## Try it

In Claude Code:

```
/plugin marketplace add thewildling/Markedsplass
/plugin install meeting-minutes@demo-marketplace
/plugin install budget-buddy@demo-marketplace
/plugin install norway-stats@demo-marketplace
/plugin install chart-studio@demo-marketplace
/plugin install plain-language@demo-marketplace
```

Then ask, for example:
- *"Write up the minutes from these notes: …"*
- *"Where did my money go this month?"* (use `plugins/budget-buddy/skills/budget-buddy/assets/sample-transactions.csv`)
- *"What is inflation in Norway right now, and what would 100 kr from 1990 be worth today?"*
- *"What are mortgage rates at the moment?"*
- *"Show me a chart of mortgage rates since 2020, floating vs. fixed."*
- *"Rewrite this letter in plain language: …"*
