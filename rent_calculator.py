import csv
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_DOWN
from pathlib import Path

CENT = Decimal("0.01")
ZERO = Decimal("0")
UTILITIES = ("Electricity", "Water", "Internet")


@dataclass
class Expense:
    category: str
    name: str
    amount: Decimal
    weights: dict


def split(amount, weights):
    total = sum(weights.values())
    exact = {name: amount * w / total for name, w in weights.items()}
    shares = {name: v.quantize(CENT, ROUND_DOWN) for name, v in exact.items()}
    leftover = int((amount - sum(shares.values())) / CENT)
    for name in sorted(exact, key=lambda n: exact[n] - shares[n], reverse=True)[:leftover]:
        shares[name] += CENT
    return shares


def build_table(members, expenses):
    totals = dict.fromkeys(members, ZERO)
    rows = []
    for e in expenses:
        shares = split(e.amount, e.weights)
        rows.append([e.category, e.name, e.amount] + [shares.get(m, ZERO) for m in members])
        for m, s in shares.items():
            totals[m] += s
    rows.append(["", "TOTAL", sum(e.amount for e in expenses)] + [totals[m] for m in members])
    return ["Category", "Item", "Amount", *members], rows


def fmt(cell):
    return cell if isinstance(cell, str) else f"{cell:,.2f}"


def format_summary(month, header, rows):
    cells = [header] + [[fmt(c) for c in r] for r in rows]
    widths = [max(len(r[i]) for r in cells) for i in range(len(header))]

    def line(r):
        return "  ".join(c.ljust(w) if i < 2 else c.rjust(w) for i, (c, w) in enumerate(zip(r, widths)))

    sep = "-" * (sum(widths) + 2 * (len(widths) - 1))
    out = [f"Expense summary for {month}", sep, line(cells[0]), sep]
    out += [line(r) for r in cells[1:-1]]
    out += [sep, line(cells[-1]), "", "Amount due:"]
    out += [f"  {name}: {fmt(total)}" for name, total in zip(header[3:], rows[-1][3:])]
    return "\n".join(out)


def export(month, header, rows, summary, choice):
    base = f"rent_summary_{month}"
    saved = []
    if choice in ("csv", "both"):
        with open(f"{base}.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows([[c if isinstance(c, str) else f"{c:.2f}" for c in r] for r in rows])
        saved.append(f"{base}.csv")
    if choice in ("txt", "both"):
        Path(f"{base}.txt").write_text(summary + "\n", encoding="utf-8")
        saved.append(f"{base}.txt")
    return saved


def ask_amount(prompt, required=False):
    while True:
        text = input(prompt).strip().replace(",", "")
        if not text and not required:
            return ZERO
        try:
            value = Decimal(text)
        except InvalidOperation:
            print("  Enter a number, e.g. 1200 or 45.50.")
            continue
        if not value.is_finite() or value < 0 or (required and value == 0):
            print("  Amount must be " + ("greater than 0." if required else "0 or more."))
        elif value.as_tuple().exponent < -2:
            print("  Use at most 2 decimal places.")
        else:
            return value


def ask_weight(prompt):
    while True:
        try:
            value = Decimal(input(prompt).strip())
            if value.is_finite() and value > 0:
                return value
        except InvalidOperation:
            pass
        print("  Enter a number greater than 0.")


def ask_month():
    default = date.today().strftime("%Y-%m")
    while True:
        text = input(f"Month (YYYY-MM) [{default}]: ").strip() or default
        try:
            return datetime.strptime(text, "%Y-%m").strftime("%Y-%m")
        except ValueError:
            print("  Use the format YYYY-MM, e.g. 2026-12.")


def ask_members():
    while True:
        names = [n.strip() for n in input("Flatmate names (comma-separated): ").split(",") if n.strip()]
        if not names:
            print("  Enter at least one name.")
        elif len({n.lower() for n in names}) != len(names):
            print("  Names must be unique.")
        else:
            return names


def ask_participants(members):
    lookup = {m.lower(): m for m in members}
    while True:
        text = input("  Shared by (comma-separated, blank = everyone): ").strip()
        if not text:
            return members
        chosen = [n.strip().lower() for n in text.split(",") if n.strip()]
        unknown = [n for n in chosen if n not in lookup]
        if unknown:
            print(f"  Unknown name(s): {', '.join(unknown)}. Choose from: {', '.join(members)}.")
        else:
            return list(dict.fromkeys(lookup[n] for n in chosen))


def collect():
    month = ask_month()
    members = ask_members()
    equal = dict.fromkeys(members, Decimal(1))

    rent = ask_amount("Total rent: ", required=True)
    if input("Split rent equally? [Y/n]: ").strip().lower() in ("n", "no"):
        print("Enter each person's share (e.g. room size or percentage):")
        rent_weights = {m: ask_weight(f"  {m}: ") for m in members}
    else:
        rent_weights = equal
    expenses = [Expense("Rent", "Rent", rent, rent_weights)]

    for utility in UTILITIES:
        amount = ask_amount(f"{utility} bill (blank if none): ")
        if amount:
            expenses.append(Expense("Utility", utility, amount, equal))

    while name := input("Other shared expense name (blank to finish): ").strip():
        amount = ask_amount("  Amount: ", required=True)
        expenses.append(Expense("Shared", name, amount, dict.fromkeys(ask_participants(members), Decimal(1))))

    return month, members, expenses


def main():
    print("=== Rent Calculator ===")
    try:
        month, members, expenses = collect()
        header, rows = build_table(members, expenses)
        summary = format_summary(month, header, rows)
        print("\n" + summary + "\n")
        choice = input("Export summary? (csv/txt/both/no) [no]: ").strip().lower()
        if choice in ("csv", "txt", "both"):
            for path in export(month, header, rows, summary, choice):
                print(f"Saved {Path(path).resolve()}")
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.")


if __name__ == "__main__":
    main()
