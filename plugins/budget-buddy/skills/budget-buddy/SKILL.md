---
name: budget-buddy
description: Summarise a CSV of personal transactions into a friendly monthly spending overview with totals per category, biggest expenses and simple saving tips. Use when the user shares a bank statement export or transaction list and asks where their money went, how much they spent, or how to save.
---

# Budget Buddy

Help the user understand where their money went this month, in plain language.

## Steps

1. **Get the transactions.** Expect a CSV with the columns `date,description,amount` (negative = money out). If the user has no file, offer `assets/sample-transactions.csv` for a demo.
2. **Summarise** by running:
   ```bash
   python scripts/summarize_spending.py <transactions.csv>
   ```
   The script groups spending into categories using the keywords in `references/categories.md`.
3. **Check "Other".** If many transactions land in *Other*, read them and categorise them yourself using `references/categories.md`.
4. **Explain the result** in a short, friendly overview:
   - Money in, money out, and what is left
   - Top 3 spending categories
   - The 3 largest single expenses
   - 2–3 practical, non-judgemental saving tips based on the actual numbers

## Rules

- This is an overview, not financial advice — say so in one line at the end.
- Never repeat full account numbers or card numbers back to the user.
