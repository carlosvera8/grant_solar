# Solar PV Grant Scraper

A Python script that searches multiple sources for solar photovoltaic grant
opportunities available to **businesses and companies** that build or install
solar systems.

## What it does

Searches these sources and combines the results into a single spreadsheet:

| Source | What it covers |
|---|---|
| **grants.gov** | All federal grants (DOE, USDA REAP, EPA, etc.) |
| **DSIRE** | State-level solar grants and rebates by state |
| **Curated list** | Major known programs that always appear in output |

Output columns: `grant_name`, `agency_or_org`, `grant_type`, `state`,
`funding_min`, `funding_max`, `deadline`, `url`, `eligibility`,
`description`, `status`, `aln_number`, `source`, `scraped_date`

---

## Setup (do this once)

### 1. Make sure Python is installed

You need Python 3.10 or newer. Check by running:
```
python --version
```
Download from https://www.python.org if needed.

### 2. Create a virtual environment

A virtual environment keeps the libraries for this project separate from
everything else on your computer.

**Windows:**
```
python -m venv venv
venv\Scripts\activate
```

**Mac / Linux:**
```
python -m venv venv
source venv/bin/activate
```

You'll see `(venv)` at the start of your terminal prompt when it's active.

### 3. Install dependencies

```
pip install -r requirements.txt
```

---

## Running the scraper

Make sure your virtual environment is active (you see `(venv)` in the prompt),
then run:

```
python run.py
```

This will:
1. Search grants.gov using configured keywords and federal program numbers
2. Query DSIRE for state-level incentive programs (may be unavailable)
3. Include the hardcoded curated list of major federal programs
4. Deduplicate all results
5. Save two files in the `output/` folder:
   - `solar_grants_YYYY-MM-DD.csv` — open in any spreadsheet app
   - `solar_grants_YYYY-MM-DD.xlsx` — open in Excel directly

The script takes **5–15 minutes** to run because it fetches details for each
grant one at a time (with delays to be polite to the servers).

---

## Customizing the search

Edit `config.py` to change:

- **`KEYWORDS`** — search terms sent to grants.gov
- **`ALN_NUMBERS`** — federal program numbers to search (like `10.868` for USDA REAP)
- **`INCLUDE_CLOSED`** — set to `True` to also retrieve closed/expired grants
- **`OPP_STATUSES`** — which grant statuses to include

---

## Known limitations

- **DSIRE**: Uses an unofficial, undocumented API endpoint. It may stop working
  without notice. If it fails, you'll see a warning message and the script
  continues without DSIRE data. Browse state programs manually at
  https://www.dsireusa.org or contact DSIRE for paid API access.

- **Utility programs**: Individual utility company rebate programs are not
  included — there's no unified database. Check your state's utility commission
  website or DSIRE for utility-specific programs.

- **NGO / foundation grants**: No structured public data source exists for
  private foundation solar grants. Search Foundation Directory Online
  (https://fconline.foundationcenter.org) separately.

- **Data freshness**: Grants.gov data is live. DSIRE data may lag. Re-run
  the script periodically (weekly or monthly) to get current data.

---

## Project structure

```
grant_solar/
├── config.py               <- Edit this to change search settings
├── run.py                  <- Run this to start the scraper
├── requirements.txt        <- Python package dependencies
|
├── scrapers/
|   ├── grants_gov.py       <- Searches the federal grants.gov API
|   ├── dsire.py            <- Searches DSIRE state incentive database
|   └── static_programs.py <- Hardcoded major programs (always included)
|
├── utils/
|   ├── http_client.py      <- Shared HTTP session, retries, rate limiting
|   └── deduplication.py   <- Removes duplicate grants across sources
|
└── output/                 <- Created automatically; CSV and Excel files saved here
```
