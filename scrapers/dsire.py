"""
scrapers/dsire.py

Fetches solar incentive programs from DSIRE (Database of State Incentives
for Renewables & Efficiency) at dsireusa.org.

IMPORTANT: This uses an older, undocumented DSIRE API endpoint. It may stop
working at any time. If it returns a non-200 response, this scraper will
log a warning and return an empty list — the overall run.py will continue.

For reliable, supported access to DSIRE data, consider their paid API:
  https://dsireusa.org/dsire-api/

The official robots.txt specifies a 10-second crawl delay, which we respect.
"""

from datetime import date

import config
from utils.http_client import get_with_retry

DSIRE_API_URL = "http://programs.dsireusa.org/api/v1/getprograms/json"
DSIRE_PROGRAM_URL = "https://programs.dsireusa.org/system/program/detail/{program_id}"

# Program type names that represent grants or rebates (not loans, tax credits, etc.)
GRANT_TYPES = {"grant", "rebate", "production incentive", "performance-based incentive"}

# Sector names that include commercial/business applicants
COMMERCIAL_SECTORS = {"commercial", "industrial", "commercial/industrial", "nonprofit"}


def _is_grant_type(program: dict) -> bool:
    """Return True if the program is a grant or rebate (not a loan or tax credit)."""
    ptype = (program.get("programType", {}) or {})
    name = ptype.get("name", "") if isinstance(ptype, dict) else str(ptype)
    return any(g in name.lower() for g in GRANT_TYPES)


def _is_commercial_eligible(program: dict) -> bool:
    """Return True if the program is open to commercial/business applicants."""
    sectors = program.get("sectors", []) or []
    if not sectors:
        return True  # If no sector info, include by default

    for sector in sectors:
        sector_name = (sector.get("name", "") if isinstance(sector, dict) else str(sector)).lower()
        if any(s in sector_name for s in COMMERCIAL_SECTORS):
            return True
    return False


def _is_solar_related(program: dict) -> bool:
    """Return True if the program covers solar photovoltaic technology."""
    # Check technologies field
    technologies = program.get("technologies", []) or []
    for tech in technologies:
        tech_name = (tech.get("name", "") if isinstance(tech, dict) else str(tech)).lower()
        if "solar" in tech_name or "photovoltaic" in tech_name or "pv" in tech_name:
            return True

    # Also check program name and summary as fallback
    name = (program.get("name", "") or "").lower()
    summary = (program.get("summary", "") or "").lower()
    combined = name + " " + summary
    return "solar" in combined or "photovoltaic" in combined


def _get_state_name(program: dict) -> str:
    """Extract state abbreviation or name from a DSIRE program record."""
    state = program.get("state", {}) or {}
    if isinstance(state, dict):
        return state.get("abbreviation", state.get("name", "Unknown"))
    return str(state) if state else "Unknown"


def _normalize_program(program: dict) -> dict:
    """
    Convert a raw DSIRE program dict into our standard data schema.
    Note: DSIRE field names are inferred from live API responses.
    They are not officially documented and may vary.
    """
    program_id = program.get("id", "")
    url = DSIRE_PROGRAM_URL.format(program_id=program_id) if program_id else "https://dsireusa.org"

    ptype = program.get("programType", {}) or {}
    grant_type = ptype.get("name", "Grant/Rebate") if isinstance(ptype, dict) else str(ptype)

    # Try to get funding amounts
    funding_max_raw = program.get("maximumIncentive", None) or program.get("maxIncentive", None)
    try:
        funding_max = float(funding_max_raw) if funding_max_raw not in (None, "", "N/A") else None
    except (ValueError, TypeError):
        funding_max = None

    # Status
    active = program.get("active", True)
    status = "Open" if active else "Closed"

    return {
        "source": "DSIRE",
        "grant_name": (program.get("name", "") or "").strip(),
        "agency_or_org": (program.get("administrator", "") or program.get("implementingContact", "") or "").strip(),
        "grant_type": grant_type,
        "state": _get_state_name(program),
        "funding_min": None,
        "funding_max": funding_max,
        "deadline": program.get("enactedDate", "Ongoing") or "Ongoing",
        "url": url,
        "eligibility": "",  # DSIRE doesn't always surface this cleanly in the API
        "description": (program.get("summary", "") or "")[:600].strip(),
        "aln_number": None,
        "status": status,
        "scraped_date": date.today().isoformat(),
    }


def get_dsire_data(session) -> list[dict]:
    """
    Fetch all programs from the DSIRE API and filter for:
    - Grant or rebate type
    - Commercial/business eligible
    - Solar PV related

    Returns a list of normalized dicts, or an empty list if the API is unavailable.
    """
    print(f"  Fetching from DSIRE API (10s delay required per robots.txt)...")

    resp = get_with_retry(
        session,
        DSIRE_API_URL,
        delay=config.DSIRE_DELAY_SECONDS,
        max_retries=2,
    )

    if resp is None:
        print(
            "  [WARNING] DSIRE API is unavailable (403, 404, or network error).\n"
            "  You can browse state incentives manually at: https://www.dsireusa.org\n"
            "  For reliable API access, see: https://dsireusa.org/dsire-api/"
        )
        return []

    try:
        data = resp.json()
    except Exception:
        print("  [WARNING] DSIRE returned a non-JSON response. Skipping DSIRE.")
        return []

    # The response may be a list directly or wrapped in a key
    if isinstance(data, list):
        programs = data
    elif isinstance(data, dict):
        # Try common wrapper keys
        programs = (
            data.get("programs", [])
            or data.get("data", [])
            or data.get("results", [])
            or []
        )
    else:
        print("  [WARNING] Unexpected DSIRE response format. Skipping DSIRE.")
        return []

    print(f"  DSIRE returned {len(programs)} total programs. Filtering...")

    filtered = []
    for p in programs:
        if _is_grant_type(p) and _is_commercial_eligible(p) and _is_solar_related(p):
            filtered.append(_normalize_program(p))

    print(f"  {len(filtered)} programs match filters (grant type + commercial + solar PV).")
    return filtered
