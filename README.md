# Rent Calculator

A Python command-line program that splits rent, utility bills and other shared costs among flatmates. It shows an itemized breakdown of what each person owes and can save the summary to a CSV or text file.

## Features

- **Rent splitting**: split equally, or by custom shares such as room size or percentage.
- **Utility bills**: electricity, water and internet, each split equally among everyone.
- **Other shared expenses**: add as many as you need (groceries, cleaning and so on) and choose who shares each one.
- **Accurate to the cent**: amounts are rounded to the cent and any leftover cents are assigned, so each bill's shares always add up exactly to the bill.
- **Itemized summary**: a table showing every expense, each person's share of it, and the total each person owes.
- **Export**: save the summary as CSV (for spreadsheets), TXT (for sharing), or both.
- **Input checks**: rejects invalid months, negative amounts, amounts with more than 2 decimal places, duplicate names and unknown flatmates, then asks again.

## Requirements

- Python 3.8 or later
- Only the standard library is used, so there is nothing to install.

## Usage

```
cd rent_calculator
python rent_calculator.py
```

The program asks for:

1. **Month** in `YYYY-MM` format. Press Enter to use the current month.
2. **Flatmate names**, separated by commas, e.g. `Alice, Bob, Carol`.
3. **Total rent**, and whether to split it equally. If not, enter each person's share (e.g. `40`, `30`, `30`).
4. **Electricity, water and internet bills.** Leave a bill blank to skip it.
5. **Other shared expenses**: a name, an amount, and who shares it (blank means everyone). Leave the name blank to finish.
6. **Export**: type `csv`, `txt`, `both` or `no`.

Press `Ctrl+C` at any time to cancel.

## Example

```
Expense summary for 2026-12
-------------------------------------------------------
Category  Item           Amount   Alice     Bob   Carol
-------------------------------------------------------
Rent      Rent         1,000.00  400.00  300.00  300.00
Utility   Electricity    100.00   33.34   33.33   33.33
Utility   Water           33.33   11.11   11.11   11.11
Utility   Internet        50.00   16.67   16.67   16.66
Shared    Groceries       90.00   45.00   45.00    0.00
Shared    Cleaning        10.00    3.34    3.33    3.33
-------------------------------------------------------
          TOTAL        1,283.33  509.46  409.44  364.43

Amount due:
  Alice: 509.46
  Bob: 409.44
  Carol: 364.43
```

In this example the rent is split 40/30/30 and Carol is not part of the groceries.

## Export files

Exported files are saved in the folder you run the program from:

| File | Contents |
|---|---|
| `rent_summary_YYYY-MM.csv` | The breakdown table, ready to open in Excel or Google Sheets |
| `rent_summary_YYYY-MM.txt` | The formatted summary shown above |

## How the split works

1. Each expense is divided according to its shares: equal shares, or the custom rent shares you entered.
2. Each person's portion is rounded **down** to the cent.
3. Any cents left over go one at a time to the people whose portions were rounded down the most. If there's a tie, the cent goes to whoever comes first in the name list.

This keeps each bill's shares adding up exactly to the bill, so nothing is lost or added through rounding.

## Files

| File | Description |
|---|---|
| `rent_calculator.py` | The application |
| `README.md` | This file |
