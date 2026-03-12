# -*- coding: utf-8 -*-
"""
AACT-based enrichment classifier.

All data comes from AACT (via AACT_queries.py) — no external API calls.

Input columns (already in trials_df after data_prep.merge()):
    q_9_desc        design_outcomes text (measure + description) — from CTD_6
    facility_names  semicolon-joined facility names              — from CTD_7
    n_sites         count of registered locations                — from CTD_7
    criteria        full eligibility criteria text               — from CTD_1

Output columns added by enrich():
    has_pro_endpoint  bool  Any outcome measure contains PRO/ePRO keywords.
    site_type         str   'academic' | 'industry' | 'mixed' | 'unknown'

Note: n_sites and criteria pass through as-is; no transformation needed.

Usage (from trials.py)
----------------------
    from ctd_processing.ctg_enrich import enrich
    CTD = enrich(CTD)
"""

import pandas as pd

# ---------------------------------------------------------------------------
# Keyword sets
# ---------------------------------------------------------------------------

_PRO_KEYWORDS = {
    "patient-reported", "patient reported", "pro", "epro",
    "promis", "eq-5d", "eq5d", "sf-36", "sf36", "fact-",
    "eortc", "diary", "questionnaire", "symptom scale",
    "quality of life", "qol", "prom",
}

_ACADEMIC_TOKENS = {
    "university", "université", "universität", "hospital",
    "medical center", "medical centre", "clinic", "institute",
    "college", "school of medicine", "health system",
    "cancer center", "cancer centre",
}

_INDUSTRY_TOKENS = {
    "llc", "inc", "corp", "ltd", "gmbh", "s.a.", "s.p.a.",
    "pharma", "biosciences", "therapeutics", "research site",
}


# ---------------------------------------------------------------------------
# Classifiers (row-level, applied via .apply())
# ---------------------------------------------------------------------------

def _classify_pro(text):
    """True if outcomes text contains any PRO keyword."""
    if not isinstance(text, str) or not text:
        return False
    t = text.lower()
    return any(kw in t for kw in _PRO_KEYWORDS)


def _classify_site(names_text):
    """
    'academic' | 'industry' | 'mixed' | 'unknown'
    from semicolon-separated facility_names string.
    """
    if not isinstance(names_text, str) or not names_text:
        return "unknown"
    t = names_text.lower()
    is_ac = any(tok in t for tok in _ACADEMIC_TOKENS)
    is_in = any(tok in t for tok in _INDUSTRY_TOKENS)
    if is_ac and is_in:
        return "mixed"
    if is_ac:
        return "academic"
    if is_in:
        return "industry"
    return "unknown"


# ---------------------------------------------------------------------------
# Public interface
# ---------------------------------------------------------------------------

def enrich(trials_df):
    """
    Add has_pro_endpoint and site_type to trials_df using AACT columns.

    Parameters
    ----------
    trials_df : pd.DataFrame
        Output of data_prep.merge() — must contain q_9_desc and
        facility_names (present when CTD_6 and CTD_7 were loaded).

    Returns
    -------
    pd.DataFrame
        trials_df with has_pro_endpoint and site_type columns added.
        Missing source columns produce False / 'unknown' gracefully.
    """
    out = trials_df.copy()

    if 'q_9_desc' in out.columns:
        out['has_pro_endpoint'] = out['q_9_desc'].apply(_classify_pro)
    else:
        out['has_pro_endpoint'] = False

    if 'facility_names' in out.columns:
        out['site_type'] = out['facility_names'].apply(_classify_site)
    else:
        out['site_type'] = 'unknown'

    n_pro  = out['has_pro_endpoint'].sum()
    n_ac   = (out['site_type'] == 'academic').sum()
    n_ind  = (out['site_type'] == 'industry').sum()
    n_mix  = (out['site_type'] == 'mixed').sum()
    print(f"  PRO endpoints: {n_pro:,} trials")
    print(f"  Site type — academic: {n_ac:,}  industry: {n_ind:,}  "
          f"mixed: {n_mix:,}  unknown: {len(out) - n_ac - n_ind - n_mix:,}")

    return out
