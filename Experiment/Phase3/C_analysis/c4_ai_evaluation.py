"""Question 3. Compare fixed AI predictions to four references on the same 300 images."""
import numpy as np
import pandas as pd

from common import P2, readings, save, summarize


def main():
    d, patients = readings()
    primary = d.loc[d.primary.eq(1)]
    shared = ['pid', 'old_RB', 'new_RB', 'ai_RB']
    cohort = primary[['uid', *shared]].drop_duplicates().set_index('uid')
    assert len(cohort) == 300 and cohort.index.is_unique
    external = primary.pivot(index='uid', columns='reader_id', values='ext_RB').reindex(cohort.index)
    assert external.shape == (300, 2) and external.notna().all().all()
    references = {'original': cohort.old_RB, 'reread': cohort.new_RB, **external.to_dict('series')}
    baseline = pd.read_csv(P2 / 'c5_ai_linkage.csv')
    baseline = baseline.loc[baseline.record_type.eq('statistic')].set_index('metric')
    rows = []
    for name, ref in references.items():
        error = cohort.ai_RB - ref
        values = dict(ACC=error.eq(0), MAE=error.abs(), below=error.lt(0), above=error.gt(0))
        assert values['ACC'].sum() + values['below'].sum() + values['above'].sum() == len(cohort)
        if name in ('original', 'reread'):
            prefix = 'old' if name == 'original' else 'new'
            for metric in ('ACC', 'MAE'):
                record = baseline.loc[f'{prefix}_AI_{metric}']
                assert record.denominator == len(cohort) and record.numerator == values[metric].sum()
                np.testing.assert_allclose(record.estimate, values[metric].mean(), rtol=0, atol=1e-12)
        rows.extend(summarize(cohort, patients, values, population='primary', reference=name))
    save(rows, 'c4_ai_evaluation')


if __name__ == '__main__':
    main()
