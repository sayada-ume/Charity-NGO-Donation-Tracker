# Charity NGO Donation & Beneficiary Welfare Tracker

A Python Tkinter + SQLite mini-project for MCA III Semester.

## Features
- Donor management: add, view, search, update and delete donors.
- Cause management: add, view, search, update and delete fundraising causes.
- Donation management: record, view, search, update and delete donations.
- Automatic receipt number generation.
- Optional 80G certificate flag.
- Donor contribution ledger.
- Input validation and SQLite exception handling.
- Parameterized SQL queries using `?` placeholders.

## Requirements
- Python 3.9 or later
- Tkinter (normally included with Python on Windows)
- SQLite (included with Python)

No third-party Python packages are required.

## Run on Windows
1. Extract the ZIP file.
2. Open Command Prompt in the extracted folder.
3. Run:

   ```bash
   python app.py
   ```

4. The database `charity_ngo.db` is created automatically in the same folder.

To initialize the database separately:

```bash
python database.py
```

## Project files
- `app.py` – Tkinter GUI and CRUD event handlers.
- `database.py` – SQLite connection and table creation.
- `charity_ngo.db` – database file (created automatically on first run).

## Database schema
- `donors(donor_id, name, pan_number, email, phone, city)`
- `causes(cause_id, title, target_amount, raised_amount)`
- `donations(donation_id, donor_id, cause_id, amount, donation_date, receipt_no, is_80g_issued)`

All tables use an `INTEGER PRIMARY KEY AUTOINCREMENT`. Donations reference donors and causes through foreign keys.

## Demonstration video plan (5–10 minutes)
1. Introduce the project and its purpose (30 seconds).
2. Run `python app.py` and show the GUI (1 minute).
3. Add a donor, search for the donor, update details, and delete a test donor (1–2 minutes).
4. Add a cause, update its target, and show the causes table (1 minute).
5. Record a donation, show the generated receipt and 80G checkbox (1–2 minutes).
6. Search, update and delete a test donation; show the raised amount changing (1 minute).
7. Open the Contribution Ledger and explain the donor's donation history (1 minute).
8. Briefly show `database.py`, parameterized SQL (`?`), validation, and exception handling (1 minute).

## Important demo tip
Use fictional test donor information. Do not enter real PAN numbers or personal donor information during your recording.
