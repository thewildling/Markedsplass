# Demo Plugin Marketplace

A small Claude Code plugin marketplace with two everyday example plugins, made for demos.

| Plugin | What it does |
|--------|--------------|
| **meeting-minutes** | Turns messy meeting notes into clear minutes with decisions and action items. |
| **budget-buddy** | Summarises a list of personal transactions into a simple monthly spending overview. |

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
```

## Try it

In Claude Code:

```
/plugin marketplace add <path-or-git-url-to-this-repo>
/plugin install meeting-minutes@demo-marketplace
/plugin install budget-buddy@demo-marketplace
```

Then ask, for example:
- *"Write up the minutes from these notes: …"*
- *"Where did my money go this month?"* (use `plugins/budget-buddy/skills/budget-buddy/assets/sample-transactions.csv`)
