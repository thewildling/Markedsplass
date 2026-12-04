"""Summarise a transactions CSV (date,description,amount) by category.

Usage: python summarize_spending.py <transactions.csv>
No external dependencies.
"""
import csv
import sys
from collections import defaultdict

CATEGORIES = {
    "Groceries": ["grocery", "supermarket", "market", "bakery"],
    "Eating out": ["restaurant", "cafe", "coffee", "pizza", "burger", "takeaway"],
    "Transport": ["bus", "train", "taxi", "uber", "fuel", "parking", "metro"],
    "Housing": ["rent", "mortgage", "electricity", "power", "water", "internet"],
    "Subscriptions": ["netflix", "spotify", "subscription", "gym", "streaming"],
    "Shopping": ["clothing", "store", "online shop", "electronics"],
    "Income": ["salary", "refund", "transfer in"],
}


def categorise(description: str) -> str:
    text = description.lower()
    for category, keywords in CATEGORIES.items():
        if any(k in text for k in keywords):
            return category
    return "Other"


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("Usage: python summarize_spending.py <transactions.csv>")

    totals = defaultdict(float)
    expenses = []
    money_in = money_out = 0.0

    with open(sys.argv[1], newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            amount = float(row["amount"])
            desc = row["description"]
            if amount >= 0:
                money_in += amount
            else:
                money_out += -amount
                totals[categorise(desc)] += -amount
                expenses.append((-amount, row["date"], desc))

    print(f"Money in:  {money_in:>12,.2f}")
    print(f"Money out: {money_out:>12,.2f}")
    print(f"Left over: {money_in - money_out:>12,.2f}\n")

    print("Spending by category:")
    for category, total in sorted(totals.items(), key=lambda x: -x[1]):
        share = total / money_out * 100 if money_out else 0
        print(f"  {category:<14}{total:>12,.2f}  ({share:4.1f}%)")

    print("\nLargest expenses:")
    for amount, date, desc in sorted(expenses, reverse=True)[:3]:
        print(f"  {date}  {desc:<32}{amount:>10,.2f}")


if __name__ == "__main__":
    main()
