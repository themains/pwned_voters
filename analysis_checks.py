"""Check the denominator and saved outcomes before reporting any rates."""

import re
from pathlib import Path

import pandas as pd

COUNTS = [
    "total_breaches",
    "serious_breaches",
    "non_fab_breaches",
    "non_null_uniques",
]


def address_key(path):
    # rstrip(".json") also removes trailing letters from the address.
    return Path(path).stem.lower()


def saved_results(path):
    """An unreadable or empty saved result cannot support a zero."""
    try:
        data = pd.read_json(path)
    except (OSError, ValueError):
        raise ValueError("Unreadable saved result") from None
    if data.empty or "Name" not in data:
        raise ValueError("Empty or malformed saved result")
    return data[["Name"]].assign(email=address_key(path))


def read_outcomes(lines):
    """Read explicit outcomes from one run."""
    saved, absent = set(), set()
    no_match = re.compile(r" - ERROR - Error processing (.+?): 404\b")
    for line in lines:
        if " - INFO - Saved " in line:
            saved.add(line.split(" - INFO - Saved ", 1)[1].strip().lower())
        else:
            match = no_match.search(line)
            if match:
                absent.add(match[1].strip().lower())
    return saved, absent


def attach_metadata(records, metadata):
    if records.duplicated(["email", "Name"]).any():
        raise ValueError("Repeated address and breach pair")
    data = records.merge(
        metadata, on="Name", how="left", validate="many_to_one", indicator=True
    )
    if (data["_merge"] != "both").any() or data["Name"].isna().any():
        raise ValueError("Missing breach metadata")
    if data[["IsFabricated", "DataClasses"]].isna().any().any():
        raise ValueError("Incomplete breach metadata")
    return data.drop(columns="_merge")


def reconcile(eligible, counts, lines):
    """Require one known outcome per eligible row before filling zeros."""
    if eligible.empty:
        raise ValueError("No eligible rows")
    eligible = eligible.assign(email=eligible["email"].str.lower())
    counts = counts.assign(email=counts["email"].str.lower())
    for frame in (eligible, counts):
        if frame["email"].isna().any() or frame["email"].eq("").any():
            raise ValueError("Missing address key")

    joined = eligible.merge(
        counts, on="email", how="left", validate="one_to_one", indicator=True
    )
    saved, absent = read_outcomes(lines)
    recorded = joined["email"].isin(saved)
    zero = joined["email"].isin(absent)
    matched = joined["_merge"] == "both"
    unresolved = (recorded == zero) | (matched != recorded)
    if unresolved.any():
        raise ValueError(
            f"{unresolved.sum()} of {len(joined)} eligible rows have missing "
            "or conflicting outcomes. Check the run log and saved results."
        )
    if joined.loc[matched, COUNTS].isna().any().any():
        raise ValueError("Incomplete counts for matched results")
    joined.loc[zero, COUNTS] = 0
    return joined.drop(columns="_merge")


def age_groups(age):
    return pd.cut(
        age,
        bins=[0, 25, 50, 65, 120],
        labels=["1–25", "26–50", "51–65", "66–120"],
    )
