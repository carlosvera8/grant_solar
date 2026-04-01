"""
utils/http_client.py

Shared HTTP infrastructure: a configured requests.Session with rate limiting,
retries, and proper headers. All network calls in the scrapers go through here.
"""

import time
import requests


def make_session() -> requests.Session:
    """
    Create and return a requests.Session configured with:
    - A descriptive User-Agent (good practice when scraping)
    - Accept headers for JSON
    """
    session = requests.Session()
    session.headers.update({
        "User-Agent": "SolarGrantScraper/1.0 (research/nonprofit purposes; github.com/grant_solar)",
        "Accept": "application/json",
    })
    return session


def get_with_retry(
    session: requests.Session,
    url: str,
    params: dict = None,
    delay: float = 1.5,
    max_retries: int = 3,
) -> requests.Response | None:
    """
    Perform a GET request with automatic retries and rate limiting.

    Args:
        session:     The requests.Session to use.
        url:         The URL to GET.
        params:      Optional query parameters dict.
        delay:       Seconds to sleep before the request (rate limiting).
        max_retries: How many times to retry on failure.

    Returns:
        The Response object on success, or None if all retries are exhausted.
    """
    time.sleep(delay)
    for attempt in range(max_retries):
        try:
            resp = session.get(url, params=params, timeout=30)
            if resp.status_code == 429:
                # Rate limited — wait a minute then retry
                print(f"  [RATE LIMIT] 429 from {url}. Waiting 60s...")
                time.sleep(60)
                continue
            if resp.status_code in (403, 404):
                # Don't retry client errors — these won't recover
                print(f"  [SKIP] {resp.status_code} from {url}")
                return None
            resp.raise_for_status()
            return resp
        except requests.exceptions.RequestException as e:
            wait = 5 * (attempt + 1)
            print(f"  [ERROR] Attempt {attempt + 1}/{max_retries} failed for {url}: {e}. Retrying in {wait}s...")
            time.sleep(wait)
    print(f"  [FAILED] All {max_retries} retries exhausted for {url}")
    return None


def post_with_retry(
    session: requests.Session,
    url: str,
    json_body: dict,
    delay: float = 1.5,
    max_retries: int = 3,
) -> requests.Response | None:
    """
    Perform a POST request with automatic retries and rate limiting.

    Args:
        session:     The requests.Session to use.
        url:         The URL to POST to.
        json_body:   The JSON payload dict.
        delay:       Seconds to sleep before the request (rate limiting).
        max_retries: How many times to retry on failure.

    Returns:
        The Response object on success, or None if all retries are exhausted.
    """
    time.sleep(delay)
    for attempt in range(max_retries):
        try:
            resp = session.post(url, json=json_body, timeout=30)
            if resp.status_code == 429:
                print(f"  [RATE LIMIT] 429 from {url}. Waiting 60s...")
                time.sleep(60)
                continue
            if resp.status_code in (403, 404):
                print(f"  [SKIP] {resp.status_code} from {url}")
                return None
            resp.raise_for_status()
            return resp
        except requests.exceptions.RequestException as e:
            wait = 5 * (attempt + 1)
            print(f"  [ERROR] Attempt {attempt + 1}/{max_retries} failed for {url}: {e}. Retrying in {wait}s...")
            time.sleep(wait)
    print(f"  [FAILED] All {max_retries} retries exhausted for {url}")
    return None
