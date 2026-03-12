# -*- coding: utf-8 -*-
"""
Benchmark-agnostic gap calculator.

A "representativeness gap" is defined as:
    gap = trial_share (%) - benchmark_share (fraction) * 100
    = percentage points relative to the reference population.

Positive values  → overrepresentation vs. benchmark.
Negative values  → underrepresentation vs. benchmark.

Supported benchmarks
--------------------
'census'
    Uses comp_Female, comp_Black, comp_>65 years from the Census
    benchmark merge (benchmarks/census.py). These are fractions (0-1).

'seer'
    Uses seer_Female, seer_Black, seer_Age65 from the SEER benchmark
    merge (benchmarks/seer.py). These are fractions (0-1).

Trial share columns expected (percentage, 0-100):
    Perc_Female, Perc_Black, Perc_>65 years
"""

import pandas as pd

# Maps benchmark name → {gap_col: (trial_perc_col, benchmark_frac_col)}
_BENCHMARK_MAP = {
    'census': {
        'gap_Female': ('Perc_Female',    'comp_Female'),
        'gap_Black':  ('Perc_Black',     'comp_Black'),
        'gap_Age65':  ('Perc_>65 years', 'comp_>65 years'),
    },
    'seer': {
        'gap_Female': ('Perc_Female',    'seer_Female'),
        'gap_Black':  ('Perc_Black',     'seer_Black'),
        'gap_Age65':  ('Perc_>65 years', 'seer_Age65'),
    },
}


def compute(trials_df, benchmark='census'):
    """
    Add gap columns to trials_df.

    Parameters
    ----------
    trials_df : pd.DataFrame
        Must contain Perc_Female, Perc_Black, Perc_>65 years and
        the relevant benchmark columns for the chosen benchmark.
    benchmark : str
        'census' or 'seer'.

    Returns
    -------
    pd.DataFrame
        trials_df with gap_Female, gap_Black, gap_Age65 columns added
        (in percentage points).
    """
    if benchmark not in _BENCHMARK_MAP:
        raise ValueError(f"benchmark must be one of {list(_BENCHMARK_MAP)}, "
                         f"got '{benchmark}'")

    out = trials_df.copy()
    col_map = _BENCHMARK_MAP[benchmark]

    for gap_col, (trial_col, bm_col) in col_map.items():
        missing = [c for c in [trial_col, bm_col] if c not in out.columns]
        if missing:
            raise KeyError(f"Missing columns for gap '{gap_col}': {missing}")
        out[gap_col] = out[trial_col] - out[bm_col] * 100

    return out
