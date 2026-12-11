# PyLedger

PyLedger is a Python command-line personal finance application for tracking income and expenses in Jamaican dollars (JMD). Transactions are stored locally in JSON, with `Decimal` used for monetary amounts.

Budget management, spending analysis, and financial anomaly detection are planned features.

## Requirements

- Python 3.10 or newer (the code uses `match` statements and union type annotations).
- A terminal with write access to the directory where you run the app.

PyLedger uses only the Python standard library. No third-party packages are required.

## Setup and run

Download or clone this repository, then open a terminal in the project directory containing `main.py`.

On macOS or Linux:

```bash
python3 --version
python3 main.py
```

On Windows:

```powershell
py -3 --version
py -3 main.py
```

Check that the reported Python version is at least 3.10. A virtual environment is optional because there are no external dependencies.

You do not need to create `transactions.json`. If the file is missing, the app starts with an empty ledger and creates it when a transaction is saved.

## Usage

The menu provides these options:

| Option | Action | Current status |
| --- | --- | --- |
| `1` | Add a transaction | Implemented |
| `2` | View all transactions | Implemented |
| `3` | Search by transaction ID | Implemented |
| `4` | Edit a transaction | CLI integration needs repair; currently crashes |
| `5` | Delete a transaction | CLI integration needs repair; currently crashes |
| `0` | Exit | Implemented |

To add a transaction, select `1` and enter values such as:

```text
Description: Lunch
Enter amount (JMD): 1500.25
Type (Income or expense): expense
Category: Food
Enter the date of transaction (YYYY-MM-DD): 2026-12-10
```

The app assigns an ID and saves the transaction automatically. Press Enter to return to the menu, then select `2` to view it or `3` to search for its ID. Enter `0` at an ID prompt to cancel that operation.

### Input rules

- Description and category must contain non-whitespace text.
- Amount must be a positive, finite number with no more than two decimal places. Enter `1500.25`, without a currency symbol or thousands separator.
- Type must be `income` or `expense`; capitalization is ignored.
- Date must be a valid calendar date in `YYYY-MM-DD` format.

## Data storage

`transactions.json` contains the next available ID and the saved transaction records. Amounts are stored as strings to preserve decimal precision.

The storage path is relative to your terminal's current working directory. Run the app from the same project directory each time to use the same ledger.

Saving writes to `transactions.tmp` before replacing `transactions.json`. Loading validates the saved data and stops with an error if the file is empty, malformed, or invalid, preserving the original file.

If loading fails, back up the file before repairing it. To intentionally start a new ledger, move the existing file to a backup location and restart the app. Do not create an empty placeholder JSON file.

## Project structure

```text
PyLedger/
├── main.py                 # Menu, input handling, and JSON persistence
├── models/
│   ├── init.py             # Existing placeholder file
│   └── transaction.py      # Transaction model, validation, and serialization
├── services/
│   └── ledger.py           # Transaction collection and CRUD operations
├── README.md
└── transactions.json       # Created when transactions are saved
```

## Development status

The app is being refactored to separate the command-line interface from the `Transaction` model and `Ledger` service.

Known remaining issues:

- Editing an amount passes a string where the model requires a `Decimal`.
- Saving an edit incorrectly calls the ledger's list and integer attributes as functions.
- Deleting from the menu still references removed functions and variables.
- Invalid edit values need a visible error message before retrying.
- `Ledger.edit_transaction()` returns a transaction on success despite its `bool` return annotation.

## Testing

There is currently no automated test suite checked into this repository. Earlier temporary test results predate the current refactor and do not establish that this version passes.

To check Python syntax:

```bash
python3 -m compileall -q main.py models services
```

On Windows, replace `python3` with `py -3`. Syntax checks do not verify runtime behavior.

Permanent tests should cover model validation, ledger operations, saving and loading, invalid or corrupted data, and complete menu workflows. Use temporary directories for test data to avoid modifying a real ledger.

## Roadmap

- [ ] Complete the edit and delete menu integration.
- [ ] Add permanent automated tests for the refactored application.
- [ ] Separate JSON persistence from the command-line interface.
- [ ] Add income, expense, balance, and category/monthly summaries.
- [ ] Add budget limits and spending comparisons.
- [ ] Define and implement unusual-transaction detection.
