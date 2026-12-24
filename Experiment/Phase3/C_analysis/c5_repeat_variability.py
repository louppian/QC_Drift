"""Within-reader agreement between designated and additional presentations of the same RB."""
from common import readings, save, summarize


def main():
    d, patients = readings()
    keys = ['reader_id', 'primary_uid2', 'uid', 'pid']
    primary = d.loc[d.primary.eq(1), keys + ['ext_RB']].rename(columns={'ext_RB': 'primary_RB'})
    pairs = d.loc[d.primary.eq(0)].merge(primary, on=keys, how='left', validate='one_to_one')
    assert len(pairs) == 58 and pairs.primary_RB.notna().all()
    rows = []
    for reader, group in pairs.groupby('reader_id'):
        assert len(group) == group.uid.nunique() == 29 and group.pid.nunique() == 11
        error = (group.ext_RB - group.primary_RB).abs()
        stats = summarize(group, patients, dict(ACC=error.eq(0), MAE=error),
                          population='hidden_duplicate', reader_id=reader)
        for r in stats:
            r.update(images=group.uid.nunique(), pairs=len(group))
        rows.extend(stats)
    save(rows, 'c5_repeat_variability')


if __name__ == '__main__':
    main()
