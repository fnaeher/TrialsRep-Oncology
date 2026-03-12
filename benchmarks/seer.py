# -*- coding: utf-8 -*-
"""
SEER benchmark module.

Computes cancer-incidence-based population shares from SEER data files:
  A.csv  — incidence by Cancer Site / Year / Sex / Age Group
  B.csv  — incidence by Cancer Site / Year / Sex / Race

All shares are fractions (0-1), keyed by Year (str), using the
all-cancer aggregate (Cancer Sites Code == '0').

Output columns added to trials_df:
    seer_Female   — female share of all new cancer cases that year
    seer_Age65    — share of new cancer cases in patients aged >= 65
    seer_Black    — Black share of new cancer cases (Black / (Black + White))

Merge key: comp_Year (str)

Notes
-----
SEER B.csv only captures Black and White. seer_Black is therefore
Black / (Black + White), analogous to the Census Black share used in
the research letter.
"""

import pandas as pd

# Age-group labels in A.csv that correspond to >= 65 years
_AGE65_GROUPS = {
    '65-69 years', '70-74 years', '75-79 years',
    '80-84 years', '85+ years',
}


def _build_sex_age(a_path):
    """
    From A.csv: compute seer_Female and seer_Age65 by Year.
    """
    a = pd.read_csv(a_path)
    a = a[a['Cancer Sites Code'] == '0'].copy()
    a['Year'] = a['Year'].astype(str)
    a['Count'] = pd.to_numeric(a['Count'], errors='coerce')
    a = a.dropna(subset=['Count'])

    # Strip whitespace from age group labels (A.csv has trailing spaces)
    a['Age Groups'] = a['Age Groups'].str.strip()

    by_year = a.groupby('Year')['Count'].sum().rename('total')

    female = (
        a[a['Sex'] == 'Female']
        .groupby('Year')['Count'].sum()
        .rename('female')
    )

    age65 = (
        a[a['Age Groups'].isin(_AGE65_GROUPS)]
        .groupby('Year')['Count'].sum()
        .rename('age65')
    )

    result = pd.concat([by_year, female, age65], axis=1).reset_index()
    result['seer_Female'] = result['female'] / result['total']
    result['seer_Age65']  = result['age65']  / result['total']

    return result[['Year', 'seer_Female', 'seer_Age65']]


def _build_race(b_path):
    """
    From B.csv: compute seer_Black by Year.
    SEER B.csv only contains Black and White counts.
    """
    b = pd.read_csv(b_path)
    b = b[b['Cancer Sites Code'] == '0'].copy()
    b['Year'] = b['Year'].astype(str)
    b['Count'] = pd.to_numeric(b['Count'], errors='coerce')
    b = b.dropna(subset=['Count'])

    totals = (
        b[b['Race'].isin(['Black or African American', 'White'])]
        .groupby('Year')['Count'].sum()
        .rename('bw_total')
    )

    black = (
        b[b['Race'] == 'Black or African American']
        .groupby('Year')['Count'].sum()
        .rename('black')
    )

    result = pd.concat([totals, black], axis=1).reset_index()
    result['seer_Black'] = result['black'] / result['bw_total']

    return result[['Year', 'seer_Black']]


def load(a_path, b_path):
    """
    Build the full SEER benchmark table by year.

    Returns
    -------
    pd.DataFrame
        Columns: Year (str), seer_Female, seer_Age65, seer_Black
    """
    sex_age = _build_sex_age(a_path)
    race    = _build_race(b_path)
    return pd.merge(sex_age, race, on='Year', how='inner')


def apply(trials_df, a_path, b_path):
    """
    Merge SEER benchmark shares onto trials_df by comp_Year.

    Parameters
    ----------
    trials_df : pd.DataFrame
        Must contain comp_Year (str or int — will be coerced to str).
    a_path : str
        Path to A.csv (SEER sex/age by year).
    b_path : str
        Path to B.csv (SEER race by year).

    Returns
    -------
    pd.DataFrame
        trials_df extended with seer_Female, seer_Age65, seer_Black.
    """
    benchmarks = load(a_path, b_path)
    trials_df = trials_df.copy()
    trials_df['comp_Year'] = trials_df['comp_Year'].astype(str)
    return pd.merge(trials_df, benchmarks, left_on='comp_Year',
                    right_on='Year', how='left').drop(columns=['Year'])
