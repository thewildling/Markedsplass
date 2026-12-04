"""Find lines in meeting notes that look like action items.

Usage: python extract_actions.py <notes-file>
Prints one candidate action per line. No external dependencies.
"""
import re
import sys

PATTERNS = [
    r"\baction\b",
    r"\btodo\b",
    r"\bto do\b",
    r"\bwill\b",
    r"\bneeds? to\b",
    r"\bfollow[- ]?up\b",
    r"\bby (monday|tuesday|wednesday|thursday|friday|next week|end of)",
    r"^\s*\[ \]",
]
REGEX = re.compile("|".join(PATTERNS), re.IGNORECASE)


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("Usage: python extract_actions.py <notes-file>")
    with open(sys.argv[1], encoding="utf-8") as f:
        lines = [line.strip(" -*\t\n") for line in f]
    hits = [line for line in lines if line and REGEX.search(line)]
    if not hits:
        print("No obvious action items found.")
    for line in hits:
        print(f"- {line}")


if __name__ == "__main__":
    main()
