"""Question 2. Paired differences are reread minus original, using the same external grades."""
from common import changed_43, readings, save, summarize


def main():
    d, patients = readings()
    rows = []
    for reader, primary in d.loc[d.primary.eq(1)].groupby('reader_id'):
        for population, group in [('primary', primary), ('changed_4_to_3', changed_43(primary))]:
            y = group.ext_RB
            old, new = (group.old_RB - y).abs(), (group.new_RB - y).abs()
            acc_delta = new.eq(0).astype(int) - old.eq(0).astype(int)
            mae_delta = new - old
            if population == 'changed_4_to_3':
                # Image-level identities also hold for every patient resample.
                assert acc_delta.eq(y.eq(3).astype(int) - y.eq(4).astype(int)).all()
                assert mae_delta.eq(2*y.eq(4) - 1).all()
            values = dict(old_ACC=old.eq(0), new_ACC=new.eq(0), delta_ACC=acc_delta,
                          old_MAE=old, new_MAE=new, delta_MAE=mae_delta)
            stats = summarize(group, patients, values, population=population, reader_id=reader)
            for r in stats:
                if r['metric'].startswith('delta_'):
                    low, high = r['ci_low'], r['ci_high']
                    if r['metric'] == 'delta_MAE':
                        low, high = -high, -low
                    r['favored_by_95ci'] = 'reread' if low > 0 else 'original' if high < 0 else 'inconclusive'
            rows.extend(stats)
    save(rows, 'c3_reading_agreement')


if __name__ == '__main__':
    main()
