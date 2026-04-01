# ============================================================
# config.py — Edit this file to customize the scraper
# ============================================================

# Keywords used when searching grants.gov
# Add or remove terms to broaden or narrow results
KEYWORDS = [
    "solar photovoltaic",
    "solar energy",
    "Rural Energy for America",
    "solar installer",
    "photovoltaic system",
]

# Federal ALN (formerly CFDA) numbers for solar/energy-related programs.
# These are searched in addition to keywords for more precise results.
# 10.868 = USDA Rural Energy for America Program (REAP)
# 81.087 = DOE Renewable Energy Research
# 81.049 = DOE Office of Science
# 66.309 = EPA Energy Star / environmental programs
ALN_NUMBERS = ["10.868", "81.087", "81.049", "66.309"]

# Which grant statuses to include.
# "posted"     = currently open for applications
# "forecasted" = announced but not yet open
# Set INCLUDE_CLOSED = True to also include archived/closed grants
OPP_STATUSES = "forecasted|posted"
INCLUDE_CLOSED = False

# Maximum results per grants.gov search page (max allowed: 100)
PAGE_SIZE = 100

# Seconds to wait between HTTP requests (be polite to servers)
API_DELAY_SECONDS = 1.5       # grants.gov API calls
DSIRE_DELAY_SECONDS = 10.0    # DSIRE requires 10s per their robots.txt

# Where to save output files (created automatically if it doesn't exist)
OUTPUT_DIR = "output"
