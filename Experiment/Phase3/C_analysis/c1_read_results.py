"""Link completed external presentations to their exact Phase 2 context and saved AI prediction."""
import pandas as pd

from common import P2, P3, changed_43, save

ROIS = ('RT', 'LT', 'RB', 'LB')


def link_readings():
    mapping = pd.read_json(P3 / 'internal_mapping.json')
    ext = pd.read_csv(P3 / 'QC_Drift_P3B.csv', encoding='utf-8-sig')
    assert len(mapping) == 329 and mapping.uid2.is_unique and mapping.phase2_uid2.is_unique
    assert mapping.uid.nunique() == 300 and mapping.pid.nunique() == 33
    mapping['primary'] = mapping.primary.astype(int)
    first = mapping.loc[mapping.primary.eq(1)].set_index('uid')
    assert len(first) == 300 and first.index.is_unique and mapping.uid.isin(first.index).all()
    mapping['primary_uid2'] = mapping.uid.map(first.uid2)
    assert mapping.ms_id.nunique() == mapping.phase2_ms_id.nunique() == 47
    groups = mapping.groupby('ms_id')
    assert groups.size().eq(7).all() and groups.phase2_ms_id.nunique().eq(1).all()
    assert groups.seq2.apply(lambda s: sorted(s) == list(range(1, 8))).all()
    assert (mapping.primary.eq(1) | (mapping.ms_id > mapping.uid.map(first.ms_id))).all()
    order = mapping.ms_id.str.extract(r'^P3_M(\d+)$', expand=False).astype(int)
    for key in ('pid', 'uid'):
        gaps = mapping.assign(order=order).drop_duplicates([key, 'order']).sort_values('order').groupby(key).order.diff()
        assert gaps.min() >= 5

    # A reader may finish sequences out of order. Use the designated presentation, never the timestamp.
    keys = ['ms_id', 'uid2', 'seq2', 'primary', 'primary_uid2', 'phase2_ms_id', 'phase2_uid2']
    assert ext.reader_id.notna().all() and ext.groupby('reader_id').size().tolist() == [329, 329]
    assert not ext.duplicated(['reader_id', 'uid2']).any()
    assert pd.to_datetime(ext.completed_at_utc, utc=True).notna().all()
    assert ext.groupby(['reader_id', 'ms_id']).completed_at_utc.nunique().eq(1).all()
    joined = ext.merge(mapping, on=keys, how='left', validate='many_to_one')
    assert joined[['uid', 'pid']].notna().all().all(), 'External presentation differs from internal mapping'

    p2 = pd.read_csv(P2 / 'c1_read_results.csv')
    p2 = p2.loc[p2.record_type.eq('presentation') & p2.year.eq(2026)]
    primary = p2.loc[p2.read_type.eq('first_read') & p2.pi_uid.notna()]
    assert primary.pi_uid.eq(1).all() and set(primary.uid2) == set(first.phase2_uid2)
    assert len(primary) == 300 and primary.uid.is_unique
    grades = [f'{source}_{roi}' for source in ('old', 'new') for roi in ROIS]
    p2 = p2.rename(columns={'uid2': 'phase2_uid2', 'ms_id': 'phase2_ms_id'})
    on = ['phase2_uid2', 'phase2_ms_id', 'seq2', 'uid', 'pid']
    joined = joined.merge(p2[on + grades], on=on, how='left', validate='many_to_one')
    ai = pd.read_csv(P2 / 'c5_ai_linkage.csv')
    ai = ai.loc[ai.record_type.eq('observation'), ['uid', 'pid', 'old_RB', 'new_RB', 'ai_RB']]
    assert ai.uid.is_unique and set(ai.uid) == set(first.index)
    assert len(primary.merge(ai, on=['uid', 'pid', 'old_RB', 'new_RB'], validate='one_to_one')) == 300
    joined = joined.merge(ai[['uid', 'pid', 'ai_RB']], on=['uid', 'pid'], how='left', validate='many_to_one')
    scores = grades + [f'ext_{roi}' for roi in ROIS] + ['ai_RB']
    assert joined[scores].isin(range(5)).all().all(), 'Missing linkage or invalid ROI grade'
    joined[scores] = joined[scores].astype(int)
    for reader, d in joined.groupby('reader_id'):
        main = d.loc[d.primary.eq(1)]
        target = changed_43(main)
        repeat = d.loc[d.primary.eq(0)]
        assert len(main) == main.uid.nunique() == 300 and main.pid.nunique() == 33
        assert len(target) == 28 and target.pid.nunique() == 12 and target.ms_id.nunique() == 14
        assert len(repeat) == repeat.uid.nunique() == 29 and repeat.pid.nunique() == 11
        print(f'{reader}: 47 sequences, 300 primary, 28 changed 4 to 3, 29 pairs, 1316 valid scores')
    return joined.sort_values(['reader_id', 'ms_id', 'seq2']).reset_index(drop=True)


def main():
    save(link_readings(), 'c1_read_results')


if __name__ == '__main__':
    main()
