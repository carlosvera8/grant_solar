"""
utils/deduplication.py

Removes duplicate grant records across sources.

Strategy:
  1. Exact dedup: normalize (grant_name + agency_or_org) → composite key,
     keep the most information-complete row per key.
  2. Near-dedup: use difflib.SequenceMatcher to catch obvious near-duplicates
     (e.g. same grant, slightly different title from two searches).

No third-party fuzzy matching libraries required — uses Python's built-in difflib.
"""

import difflib
import re

import pandas as pd


def _normalize_text(text: str) -> str:
    """Lowercase, strip whitespace, collapse multiple spaces."""
    if not isinstance(text, str):
        return ""
    return re.sub(r"\s+", " ", text.lower().strip())


def _completeness_score(row: pd.Series) -> int:
    """Count the number of non-null, non-empty fields in a row."""
    score = 0
    for val in row:
        if val is not None and val != "" and not (isinstance(val, float) and pd.isna(val)):
            score += 1
    return score


def _exact_deduplicate(df: pd.DataFrame) -> pd.DataFrame:
    """
    Remove exact duplicates based on normalized grant_name + agency_or_org.
    When duplicates exist, keep the row with the most filled-in fields.
    """
    df = df.copy()
    df["_norm_name"] = df["grant_name"].apply(_normalize_text)
    df["_norm_agency"] = df["agency_or_org"].apply(_normalize_text)
    df["_dedup_key"] = df["_norm_name"] + "|" + df["_norm_agency"]
    df["_score"] = df.apply(_completeness_score, axis=1)

    # Sort by score descending so the most complete row is first
    df = df.sort_values("_score", ascending=False)

    # Drop duplicates keeping first (most complete) occurrence
    before = len(df)
    df = df.drop_duplicates(subset="_dedup_key", keep="first")
    after = len(df)

    removed = before - after
    if removed > 0:
        print(f"  Exact dedup: removed {removed} duplicate(s).")

    # Clean up helper columns
    df = df.drop(columns=["_norm_name", "_norm_agency", "_dedup_key", "_score"])
    return df.reset_index(drop=True)


def _near_deduplicate(df: pd.DataFrame, threshold: float = 0.88) -> pd.DataFrame:
    """
    Remove near-duplicate rows where grant names are very similar
    (similarity >= threshold) and from the same source category.

    Uses Python's built-in difflib — no extra dependencies.
    Only compares pairs within the same 'state' to limit comparisons.
    """
    norm_names = [_normalize_text(n) for n in df["grant_name"].tolist()]
    to_drop = set()

    for i in range(len(norm_names)):
        if i in to_drop:
            continue
        for j in range(i + 1, len(norm_names)):
            if j in to_drop:
                continue
            # Only compare grants in the same state to reduce false positives
            if df.iloc[i]["state"] != df.iloc[j]["state"]:
                continue
            ratio = difflib.SequenceMatcher(
                None, norm_names[i], norm_names[j]
            ).ratio()
            if ratio >= threshold:
                # Keep the one with more complete data (higher score)
                score_i = _completeness_score(df.iloc[i])
                score_j = _completeness_score(df.iloc[j])
                drop_idx = j if score_i >= score_j else i
                to_drop.add(drop_idx)

    if to_drop:
        print(f"  Near-dedup: removed {len(to_drop)} near-duplicate(s) (similarity >= {threshold}).")
        df = df.drop(index=list(to_drop)).reset_index(drop=True)

    return df


def deduplicate(df: pd.DataFrame) -> pd.DataFrame:
    """
    Run exact and near-duplicate removal on the combined DataFrame.
    Returns a cleaned DataFrame.
    """
    if df.empty:
        return df

    print(f"  Running deduplication on {len(df)} records...")
    df = _exact_deduplicate(df)
    df = _near_deduplicate(df)
    print(f"  Deduplication complete. {len(df)} records remaining.")
    return df
