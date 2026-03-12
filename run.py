# -*- coding: utf-8 -*-
"""
TrialsRep-Oncology — Workflow 3: Oncology paper analysis.

Takes the processed trial dataset from TrialsRep-Core, filters to
Neoplasms trials, enriches with endpoint/site classification, and
computes representativeness gaps against SEER cancer incidence benchmarks.

Usage
-----
    py run.py
    py run.py --input path/to/CTD_processed.csv

Output
------
    Data/V_oncology.csv
"""

import argparse
import os
import pandas as pd

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Oncology pipeline')
    parser.add_argument(
        '--input',
        default=os.path.join('Data', 'CTD_processed.csv'),
        help='Path to CTD_processed.csv from TrialsRep-Core.',
    )
    args = parser.parse_args()

    import benchmarks.seer as seer_bm
    from analysis.gaps import compute as compute_gaps
    from ctd_processing.ctg_enrich import enrich as ctg_enrich

    # 1. Load core output
    print(f"Loading: {args.input}")
    CTD = pd.read_csv(args.input)
    print(f"  {len(CTD):,} trials loaded")

    # 2. Merge SEER benchmark
    a_path = os.path.join('Data', 'A.csv')
    b_path = os.path.join('Data', 'B.csv')
    CTD = seer_bm.apply(CTD, a_path, b_path)
    print("Benchmark: SEER incidence merged by comp_Year")

    # 3. Filter to Neoplasms
    n_before = len(CTD)
    CTD = CTD[CTD['Clinical_Cat'].apply(
        lambda x: 'Neoplasms' in str(x)
    )].copy()
    print(f"Filter: {n_before:,} -> {len(CTD):,} trials (Neoplasms only)")

    # 4. Enrich with endpoint and site classification
    print("Enriching: classifying endpoints and site types")
    CTD = ctg_enrich(CTD)

    # 5. Compute representativeness gaps
    CTD = compute_gaps(CTD, benchmark='seer')
    print("Gaps computed: gap_Female, gap_Black, gap_Age65 (percentage points)")

    # 6. Save
    out_path = os.path.join('Data', 'V_oncology.csv')
    CTD.to_csv(out_path, index=False)
    print(f"\n  Saved: {out_path}")
    print(f"  Rows: {len(CTD):,}  |  Columns: {len(CTD.columns)}")
