"""Run from QC_Drift with python Experiment/Phase3/C_analysis/c6_paired_cross.py.

The same 33 patients have four readings. For each of five patient splits,
assign reading A to 16 patients and B to the other 17. Fit both directions
and the matched in-domain models. Only D uses both readings of every image.
"""
import sys
from hashlib import sha256
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from Experiment.Phase1.A_analysis import common as phase1
from Experiment.Phase3.C_analysis import common as phase3

ROI = phase1.ROI
NAMES = ('original', 'reread', 'reader1', 'reader2')
PAIRS = tuple(combinations(range(4), 2))
CACHE = ROOT / 'checkpoint/Phase3/c6_paired_cross'


def load_data(manifest):
    readings, patients = phase3.readings()
    first, second = [g.set_index('uid', verify_integrity=True).sort_index()
                     for _, g in readings[readings.primary == 1].groupby('reader_id', sort=True)]
    shared = ['pid'] + [f'{t}_{r}' for t in ('old', 'new') for r in ROI]
    if len(first) != 300 or not first[shared].equals(second[shared]) or set(first.pid) != set(patients):
        raise ValueError('Expected two complete readings of the same 300 images from 33 patients')
    df = pd.read_csv(manifest, usecols=['uid', 'patient_id', *ROI])
    df = df.set_index('uid', verify_integrity=True).loc[first.index].reset_index()
    labels = np.stack([d[[f'{t}_{r}' for r in ROI]].to_numpy()
                       for d, t in [(first, 'old'), (first, 'new'), (first, 'ext'), (second, 'ext')]])
    if not np.array_equal(df.patient_id, first.pid) or not np.array_equal(df[ROI], labels[0]):
        raise ValueError('Patient IDs or original grades differ between the manifest and Phase 3')
    if not np.isin(labels, range(5)).all():
        raise ValueError('All four ROI grades must be in 0..4')
    return df, labels.astype(np.int64)


def plan(df, labels):
    """Key each fit by training/validation labels, seed, split and ordered image IDs.

    Test labels only enter epoch logging. Re-score each saved prediction using
    the requested target reading, even when several pairs share the same fit.
    """
    jobs, comparisons = {}, {}
    patients = np.unique(df.patient_id)
    frame = df.assign(patient=df.patient_id)

    def register(part, src, dst, seed, kind):
        idx = part.index.to_numpy()
        split = part.split.to_numpy(dtype=str)
        test = split == 'test'
        key = sha256(f'{kind}/{src}/{seed}'.encode())
        key.update(part[['uid', 'patient_id', 'split']].to_csv(index=False).encode())
        key.update(labels[src, idx[~test]].tobytes())
        name = f'{kind}_{NAMES[src]}_s{seed}_{key.hexdigest()[:20]}'
        jobs.setdefault(name, (idx, split, src, dst, seed))
        return name

    def cross(year, src, dst):
        pool = np.unique(frame.loc[frame.year == year, 'patient'])
        np.random.default_rng(0).shuffle(pool)
        runs = []
        for k in range(5):
            frame['split'] = np.where(frame.year != year, 'test',
                                      np.where(frame.patient.isin(pool[k::5]), 'val', 'train'))
            runs.append(register(frame, src, dst, k + 1, 'E1'))
        return runs

    def matched(year, src, keep):
        subset = frame[frame.patient.isin(keep)]
        runs = []
        for _, test in phase1.kfold_patient_folds(subset, year, 5, 0):
            part, _, _ = phase1.indomain_fold_splitter(year, test, 0, keep)(frame, 0)
            for seed in (42, 1, 2):
                runs.append(register(part, src, src, seed, 'E2'))
        return runs

    for rep in range(5):
        group = np.random.default_rng(rep).permutation(patients)[:16]
        # The original matching helper uses year as a two-group identifier.
        frame['year'] = np.where(frame.patient.isin(group), 2024, 2026)
        for a, b in PAIRS:
            frame[ROI] = np.where(frame.year.to_numpy()[:, None] == 2024, labels[a], labels[b])
            ma, mb = phase1.match_two_cohorts(frame, seed=0, n_bins=5)
            comparisons[rep, a, b] = (cross(2024, a, b), cross(2026, b, a),
                                      matched(2024, a, ma), matched(2026, b, mb))
    return jobs, comparisons


def train(rank, workers, df, labels, jobs):
    import torch
    from Experiment.Phase1.A_analysis import core

    torch.cuda.set_device(rank)
    for i in range(rank, len(jobs), workers):
        name, (idx, split, src, dst, seed) = jobs[i]
        path = CACHE / name / 'test_preds.npz'
        if path.is_file():
            continue
        print(f'[GPU {rank}] {i + 1}/{len(jobs)} {name}', flush=True)
        part = df.loc[idx].copy()
        part['split'] = split
        test = split == 'test'
        part[ROI] = np.where(test[:, None], labels[dst, idx], labels[src, idx])
        pred = core.run_one_dorga(name, seed, core.EPOCHS, CACHE, arm=name,
                                  prepared=(part, NAMES[src], NAMES[dst]))
        tmp = path.with_suffix('.tmp.npz')
        np.savez(tmp, uid=part.uid.to_numpy(dtype=str)[test], preds=pred)
        tmp.replace(path)


def predictions(df, jobs):
    outputs = {}
    for name, (idx, split, *_) in jobs.items():
        rows = idx[split == 'test']
        with np.load(CACHE / name / 'test_preds.npz') as data:
            pred = data['preds']
            if not np.array_equal(data['uid'], df.uid.to_numpy()[rows]) or pred.shape != (len(rows), 4):
                raise ValueError(f'Unexpected test rows in {name}')
            outputs[name] = (rows, pred)
    return outputs


def summarize(df, labels, comparisons, outputs):
    patients, pid = np.unique(df.patient_id, return_inverse=True)
    size = np.bincount(pid)
    paired = phase3.draws(tuple(patients))
    # A patient can recur across outer splits. Use the same patient counts in
    # all five splits and all four ROIs, then average within each replicate.
    draws = np.random.default_rng(0).multinomial(len(size), np.full(len(size), 1 / len(size)), 5000)

    def bias(runs, target, cross):
        idx = np.concatenate([outputs[key][0] for key in runs])
        err = np.vstack([outputs[key][1] for key in runs]) - labels[target, idx]
        p, inv, n = np.unique(pid[idx], return_inverse=True, return_counts=True)
        means = np.zeros((len(p), 4))
        np.add.at(means, inv, err)
        means /= n[:, None]
        # Phase 1 E1 averages image bias across the five validation folds.
        # E2 averages each matched patient's out-of-fold bias across seeds.
        point = err.mean(0) if cross else means.mean(0)
        w = draws[:, p]
        return point, (w @ means) / w.sum(1, keepdims=True), np.unique(idx)

    def interval(boot, point):
        return np.percentile(boot, [2.5, 97.5], axis=0) - boot.mean(0) + point

    rows = []
    for a, b in PAIRS:
        diff = labels[b] - labels[a]
        totals = np.zeros((len(size), 4))
        np.add.at(totals, pid, diff)
        d = diff.mean(0)
        dl, dh = np.percentile((paired @ totals) / (paired @ size)[:, None], [2.5, 97.5], axis=0)
        estimates, obs_boot, corr_boot = [], [], []
        for rep in range(5):
            fwd, rev, ma, mb = comparisons[rep, a, b]
            f, bf, ib = bias(fwd, b, True)
            r, br, ia = bias(rev, a, True)
            ga, ba, _ = bias(ma, a, False)
            gb, bb, _ = bias(mb, b, False)
            naive = labels[b, ib].mean(0) - labels[a, ia].mean(0)
            estimates.append([naive, f, r, ga - gb])
            obs_boot.append((br - bf) / 2)
            corr_boot.append(obs_boot[-1] + (ba - bb) / 2)
        naive, f, r, dg = np.mean(estimates, axis=0)
        obs = (r - f) / 2
        corr = obs + dg / 2
        ol, oh = interval(np.mean(obs_boot, axis=0), obs)
        cl, ch = interval(np.mean(corr_boot, axis=0), corr)
        for j, roi in enumerate(ROI):
            rows.append(dict(A=NAMES[a], B=NAMES[b], roi=roi, D=d[j], D_low=dl[j], D_high=dh[j],
                             naive=naive[j], fwd=f[j], rev=r[j], delta_obs=obs[j], obs_low=ol[j],
                             obs_high=oh[j], delta_gamma=dg[j], delta_corr=corr[j], corr_low=cl[j],
                             corr_high=ch[j], obs_same_direction=np.sign(obs[j]) == np.sign(d[j]),
                             corr_same_direction=np.sign(corr[j]) == np.sign(d[j])))
    return pd.DataFrame(rows)


def main():
    import torch
    from Experiment.Phase1.A_analysis import core

    df, labels = load_data(core.CSV_PATH)
    jobs, comparisons = plan(df, labels)
    pending = [(k, v) for k, v in jobs.items() if not (CACHE / k / 'test_preds.npz').is_file()]
    print(f'{len(jobs)} models, {len(pending)} remaining', flush=True)
    if pending:
        if not core.MRM_W.is_file():
            raise FileNotFoundError(core.MRM_W)
        for uid in df.uid:
            core._resolve_img(uid)
            core._resolve_mask(uid)
        workers = min(torch.cuda.device_count(), len(pending))
        if not workers:
            raise RuntimeError('DORGA training requires a visible CUDA GPU')
        if workers == 1:
            train(0, 1, df, labels, pending)
        else:
            torch.multiprocessing.spawn(train, args=(workers, df, labels, pending), nprocs=workers)
    summary = summarize(df, labels, comparisons, predictions(df, jobs))
    phase3.save(summary, 'c6_paired_cross')
    print(summary.to_string(index=False, float_format='{:+.4f}'.format))


if __name__ == '__main__':
    main()
