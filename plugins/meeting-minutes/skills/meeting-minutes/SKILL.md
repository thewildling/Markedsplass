---
name: meeting-minutes
description: Turn raw meeting notes or a transcript into clean, structured minutes with a summary, decisions and action items (owner + due date). Use when the user shares meeting notes, a transcript, or asks to "write up", "summarise" or "get the action items from" a meeting.
---

# Meeting Minutes

Turn messy meeting notes into minutes that someone who missed the meeting can read in one minute.

## Steps

1. **Read the notes** the user provided (pasted text or a file).
2. **Find candidate action items** by running the helper script on the notes file:
   ```bash
   python scripts/extract_actions.py <notes-file>
   ```
   Treat its output as a starting point only — also read the notes yourself for actions phrased in other ways.
3. **Write the minutes** using the template in `assets/minutes-template.md`.
4. **Follow the writing rules** in `references/writing-guidelines.md` (plain language, no jargon, every action has an owner and a due date).
5. If an action has no owner or due date in the notes, write `TBD` and list it under **Open questions** — never invent names or dates.

## Output

Return the finished minutes as Markdown. Keep the summary to 3 sentences or fewer.
