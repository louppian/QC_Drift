"""Question 1. External RB grades for the 28 original 4 to reread 3 images."""
from common import changed_43, readings, save, summarize


def main():
    d, patients = readings()
    rows = []
    for reader, group in changed_43(d.loc[d.primary.eq(1)]).groupby('reader_id'):
        y = group.ext_RB
        values = dict(p3=y.eq(3), p4=y.eq(4), p_other=y.le(2),
                      p0=y.eq(0), p1=y.eq(1), p2=y.eq(2), p3_minus_p4=y.eq(3).astype(int) - y.eq(4).astype(int))
        assert len(group) == 28 and sum(values[k].sum() for k in ('p3', 'p4', 'p_other')) == 28
        rows.extend(summarize(group, patients, values, population='changed_4_to_3', reader_id=reader))
    save(rows, 'c2_external_support')


if __name__ == '__main__':
    main()
