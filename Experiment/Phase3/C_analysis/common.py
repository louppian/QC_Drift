"""Phase 3C. Equal image weights, paired patient bootstrap for both readers."""
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

RESULT = Path(__file__).resolve().parents[3] / 'Result'
P2 = RESULT / 'Phase2/C_analysis'
P3 = RESULT / 'Phase3/B_export'
OUT = RESULT / 'Phase3/C_analysis'
B, SEED = 20_000, 20261224


def save(frame, name):
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(frame).dropna(axis=1, how='all').to_csv(OUT / f'{name}.csv', index=False, encoding='utf-8-sig')
    print(f'{name}: {len(frame)} rows')


def readings():
    d = pd.read_csv(OUT / 'c1_read_results.csv')
    patients = tuple(sorted(d.pid.unique()))
    assert len(patients) == 33 and d.groupby('reader_id').size().tolist() == [329, 329]
    return d, patients


def changed_43(d):
    return d.loc[d.old_RB.eq(4) & d.new_RB.eq(3)]


@lru_cache(maxsize=1)
def draws(patients):
    n = len(patients)
    return np.random.default_rng(SEED).multinomial(n, np.full(n, 1 / n), size=B)


def summarize(d, patients, values, *, population, reader_id=None, reference=None):
    """Average per-image scores or paired differences, then take percentile intervals."""
    scores = pd.DataFrame(values, index=d.index).astype('int64')
    assert len(d) and d.pid.isin(patients).all()
    totals = scores.assign(n=1).groupby(d.pid).sum().reindex(patients, fill_value=0)
    # Keep every patient in the draw, even for the 28 changed images and the 29 pairs.
    sums = draws(patients) @ totals.to_numpy()
    valid = sums[:, -1] > 0
    boot = sums[valid, :-1] / sums[valid, -1:]
    low, high = np.quantile(boot, [.025, .975], axis=0)
    rows = []
    for i, metric in enumerate(scores):
        unit = '%p' if metric in ('delta_ACC', 'p3_minus_p4') else '%'
        if 'MAE' in metric:
            unit = 'grade'
        scale = 1 if unit == 'grade' else 100
        num = int(scores[metric].sum())
        row = dict(reader_id=reader_id, population=population, roi='RB', reference=reference, metric=metric,
                   numerator=num, denominator=len(d), patients=d.pid.nunique(), unit=unit, estimate=scale*num/len(d),
                   ci_low=scale*low[i], ci_high=scale*high[i], valid=len(boot), bootstrap=B, seed=SEED, cluster='patient')
        if unit == '%':
            row['event_patients'] = int(totals[metric].gt(0).sum())
            row['boot_at_0'] = int((boot[:, i] == 0).sum())
            row['boot_at_1'] = int((boot[:, i] == 1).sum())
        rows.append(row)
    return rows
