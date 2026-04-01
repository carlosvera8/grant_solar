"""
scrapers/grants_gov.py

Fetches solar PV grant opportunities from the grants.gov public API.
No API key or account required.

Two-phase approach:
  Phase 1 — Search: POST to search2 endpoint with keywords/ALN numbers
             to get a list of matching opportunity IDs.
  Phase 2 — Enrich: GET fetchOpportunity for each unique ID to retrieve
             award amounts, description, and eligibility details.
"""

import time
from datetime import date

from bs4 import BeautifulSoup

import config
from utils.http_client import get_with_retry, post_with_retry

SEARCH_URL = "https://api.grants.gov/v1/api/search2"
DETAIL_URL = "https://api.grants.gov/v1/api/fetchOpportunity"


def _search_by_keyword(session, keyword: str) -> list[dict]:
    """
    Search grants.gov for opportunities matching a keyword.
    Handles pagination automatically.
    Returns a list of raw opportunity hits (dicts from the API).
    """
    hits = []
    start = 0

    opp_statuses = config.OPP_STATUSES
    if config.INCLUDE_CLOSED:
        opp_statuses = "forecasted|posted|closed|archived"

    while True:
        body = {
            "keyword": keyword,
            "oppStatuses": opp_statuses,
            "rows": config.PAGE_SIZE,
            "startRecordNum": start,
            "fundingInstruments": "G",  # G = Grant only
        }

        print(f"    Searching keyword='{keyword}' offset={start}...")
        resp = post_with_retry(
            session, SEARCH_URL, json_body=body, delay=config.API_DELAY_SECONDS
        )
        if resp is None:
            print(f"    [SKIP] No response for keyword '{keyword}'")
            break

        data = resp.json()
        page_hits = data.get("data", {}).get("oppHits", [])
        total = data.get("data", {}).get("hitCount", 0)
        hits.extend(page_hits)

        # Check if there are more pages
        start += len(page_hits)
        if start >= total or not page_hits:
            break

    return hits


def _search_by_aln(session, aln: str) -> list[dict]:
    """
    Search grants.gov for opportunities matching an ALN (federal program) number.
    Returns a list of raw opportunity hits.
    """
    hits = []
    start = 0

    opp_statuses = config.OPP_STATUSES
    if config.INCLUDE_CLOSED:
        opp_statuses = "forecasted|posted|closed|archived"

    while True:
        body = {
            "alnList": aln,
            "oppStatuses": opp_statuses,
            "rows": config.PAGE_SIZE,
            "startRecordNum": start,
        }

        print(f"    Searching ALN='{aln}' offset={start}...")
        resp = post_with_retry(
            session, SEARCH_URL, json_body=body, delay=config.API_DELAY_SECONDS
        )
        if resp is None:
            break

        data = resp.json()
        page_hits = data.get("data", {}).get("oppHits", [])
        total = data.get("data", {}).get("hitCount", 0)
        hits.extend(page_hits)

        start += len(page_hits)
        if start >= total or not page_hits:
            break

    return hits


def _fetch_opportunity_detail(session, opp_id: str) -> dict | None:
    """
    Fetch full details for a single grants.gov opportunity by ID.
    Returns a normalized dict matching the data schema, or None on failure.
    """
    resp = get_with_retry(
        session,
        DETAIL_URL,
        params={"oppId": opp_id},
        delay=config.API_DELAY_SECONDS,
    )
    if resp is None:
        return None

    raw = resp.json().get("data", {})
    synopsis = raw.get("synopsis", {})
    agency = raw.get("agencyDetails", {})

    # Strip HTML tags from description using BeautifulSoup
    raw_desc = synopsis.get("synopsisDesc", "") or ""
    description = BeautifulSoup(raw_desc, "lxml").get_text(separator=" ").strip()
    if len(description) > 600:
        description = description[:597] + "..."

    # Applicant types come as a list of objects with a "description" key
    applicant_types = synopsis.get("applicantTypes", []) or []
    eligibility = ", ".join(
        a.get("description", "") for a in applicant_types if a.get("description")
    )

    # Map status codes to human-readable strings
    status_map = {
        "posted": "Open",
        "forecasted": "Forecasted",
        "closed": "Closed",
        "archived": "Closed",
    }
    raw_status = (synopsis.get("postingDate") and raw.get("oppStatus", "")) or ""
    status = status_map.get(raw_status.lower(), "Unknown")

    # Build direct URL to grants.gov opportunity page
    url = f"https://www.grants.gov/search-results-detail/{opp_id}"

    # Award amounts (may be None or 0)
    funding_min = synopsis.get("awardFloor")
    funding_max = synopsis.get("awardCeiling")
    if funding_min == 0:
        funding_min = None
    if funding_max == 0:
        funding_max = None

    # ALN numbers come as a list; join them
    aln_list = raw.get("alns", []) or []
    aln_str = ", ".join(
        a.get("programNumber", "") for a in aln_list if a.get("programNumber")
    )

    return {
        "source": "grants.gov",
        "grant_name": raw.get("title", "").strip(),
        "agency_or_org": agency.get("agencyName", synopsis.get("agencyName", "")).strip(),
        "grant_type": "Grant",
        "state": "Federal",
        "funding_min": funding_min,
        "funding_max": funding_max,
        "deadline": synopsis.get("responseDate", ""),
        "url": url,
        "eligibility": eligibility,
        "description": description,
        "aln_number": aln_str,
        "status": status,
        "scraped_date": date.today().isoformat(),
    }


def get_grants_gov_data(session) -> list[dict]:
    """
    Main function: search grants.gov by all configured keywords and ALN numbers,
    then fetch details for each unique opportunity.
    Returns a list of normalized grant dicts.
    """
    # --- Phase 1: Collect all unique opportunity IDs ---
    raw_hits = []

    print("  Searching by keywords...")
    for keyword in config.KEYWORDS:
        hits = _search_by_keyword(session, keyword)
        raw_hits.extend(hits)
        print(f"    '{keyword}': {len(hits)} results")

    print("  Searching by ALN numbers...")
    for aln in config.ALN_NUMBERS:
        hits = _search_by_aln(session, aln)
        raw_hits.extend(hits)
        print(f"    ALN {aln}: {len(hits)} results")

    # Deduplicate by opportunity ID before fetching details
    seen_ids = {}
    for hit in raw_hits:
        opp_id = str(hit.get("id", ""))
        if opp_id and opp_id not in seen_ids:
            seen_ids[opp_id] = hit

    unique_ids = list(seen_ids.keys())
    print(f"  Found {len(unique_ids)} unique opportunities. Fetching details...")

    # --- Phase 2: Fetch details for each unique opportunity ---
    records = []
    for i, opp_id in enumerate(unique_ids, start=1):
        print(f"  Fetching detail {i}/{len(unique_ids)}: ID {opp_id}...")
        detail = _fetch_opportunity_detail(session, opp_id)
        if detail:
            records.append(detail)
        else:
            # Fall back to minimal data from search hit if detail call fails
            hit = seen_ids[opp_id]
            records.append({
                "source": "grants.gov",
                "grant_name": hit.get("title", "").strip(),
                "agency_or_org": hit.get("agencyName", "").strip(),
                "grant_type": "Grant",
                "state": "Federal",
                "funding_min": None,
                "funding_max": None,
                "deadline": hit.get("closeDate", ""),
                "url": f"https://www.grants.gov/search-results-detail/{opp_id}",
                "eligibility": "",
                "description": "",
                "aln_number": "",
                "status": "Unknown",
                "scraped_date": date.today().isoformat(),
            })

    return records
