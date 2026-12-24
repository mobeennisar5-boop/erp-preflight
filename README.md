# ERP Preflight

An MCP server that checks if data is clean enough to move into a new ERP.

Ask Claude, "Is this data ready for go-live?" The server runs 11 fixed rules and returns **READY**, **NOT READY** or **INCOMPLETE**, with the exact bad records.

## Why I built it

Old data often moves into a new ERP with duplicates, empty fields and totals that do not match. These problems are cheaper to fix before go-live than after.

Python rules decide the result. The AI only explains it, so the same data always gives the same result.

## Tools

| Tool | What it does |
|---|---|
| `find_duplicates` | Finds customers, suppliers or items that may be entered twice |
| `find_missing_fields` | Finds records with important empty fields |
| `match_modules` | Compares sales orders, invoices and invoice lines |
| `go_live_report` | Runs every check and gives one result |

## Rules

| Rule | Level | What it finds |
|---|---|---|
| D1 | Problem | Same tax ID (customers, suppliers) |
| D2 | Problem | Same name after removing capitals, dots, dashes and words like "Pvt Ltd" |
| D3 | Warning | Names that are at least 90% similar |
| M1 | Problem | Supplier or company customer with no tax ID |
| M2 | Warning | Customer with no group or territory |
| M3 | Problem | Item with no group or unit |
| M4 | Warning | Item with no price |
| X1 | Problem | Invoice points to an order that does not exist |
| X2 | Problem | Invoice and order have different customers |
| X3 | Problem | Invoices add up to more than the order |
| X4 | Problem | Invoice lines do not add up to the invoice total |

One problem makes the result NOT READY. Warnings need a person to decide. If a check cannot run, for example because a file is missing, the result is INCOMPLETE and never READY.

## Benchmark

`make_test_data.py` creates fake data with 50 planted errors and an answer key. `score.py` compares the results with the key.

| Error type | Found |
|---|---|
| Exact duplicates | 10 of 10 |
| Missing fields | 15 of 15 |
| Orders and invoices that do not match | 15 of 15 |
| Tricky duplicates | 5 of 10 |

On the clean data set, it gave no problems and no warnings.

The errors were planted for this test, so the score shows that the rules work. It does not show that they catch every problem in real data.

The missed duplicates had changed word order, short forms or extra words, such as "Pakistan Steel Works" and "PSW".

## Setup (Windows)

You need Python 3.11 or later.

```powershell
git clone https://github.com/mobeennisar5-boop/erp-preflight.git
cd erp-preflight
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest -q
```

To run the benchmark:

```powershell
.venv\Scripts\python make_test_data.py
.venv\Scripts\python score.py
```

## Connect to Claude Desktop

Open **Settings > Developer > Edit Config** and add this. Change the paths to your own folder.

```json
{
  "mcpServers": {
    "erp-preflight": {
      "command": "C:\\Projects\\erp-preflight\\.venv\\Scripts\\python.exe",
      "args": ["C:\\Projects\\erp-preflight\\server.py"]
    }
  }
}
```

Quit Claude Desktop fully, open it again and ask:

> Is this data ready for go-live? Use erp-preflight.

## Limits

- It reads CSV files from the `data` folder. Reading from ERPNext is planned.
- It does not check stock, opening balances or user permissions.
- It only reads data and never changes it.
- All data in this repository is fake.
