"""Run from QC_Drift with python Experiment/Phase3/C_analysis/c6_paired_cross.py.

The same 33 patients have four readings. For each of five patient splits,
assign reading A to 16 patients and B to the other 17. Fit both directions
and the matched in-domain models. Only D uses both readings of every image.
Finish one pair at a time within each patient split. All visible GPUs can
work on the current pair, and completed predictions are shared across pairs.
Load the 300 image/ROI inputs into shared CPU memory once per training run.
"""
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from contextlib import redirect_stdout
from hashlib import sha256
from itertools import chain, combinations
from multiprocessing import get_context
from os import getpid
from pathlib import Path
from time import perf_counter, strftime

import numpy as np
import pandas as pd
from tqdm import tqdm

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from Experiment.Phase1.A_analysis import common as phase1
from Experiment.Phase3.C_analysis import common as phase3

ROI = phase1.ROI
NAMES = ('original', 'reread', 'reader1', 'reader2')
PAIRS = tuple(combinations(range(4), 2))
SPLITS = range(5)
CACHE = ROOT / 'checkpoint/Phase3/c6_paired_cross'
IMAGE_CACHE = None


def manifest_rows(path, uids):
    cols = ['uid', 'patient_id', 'src_frame', *ROI]
    rows = pd.read_csv(path, usecols=lambda col: col in cols, dtype=str, keep_default_na=False)
    rows['uid'] = rows.uid.str.strip()
    rows = rows[rows.uid.isin(uids)].set_index('uid', verify_integrity=True)
    if len(rows) != len(uids):
        raise ValueError(f'{path}: missing {len(uids) - len(rows)} Phase 3 image UIDs')
    rows['patient_id'] = rows.patient_id.str.strip()
    rows[ROI] = rows[ROI].apply(pd.to_numeric, errors='coerce')
    return rows.loc[uids]


def load_data(manifest):
    readings, patients = phase3.readings()
    first, second = [g.set_index('uid', verify_integrity=True).sort_index()
                     for _, g in readings[readings.primary == 1].groupby('reader_id', sort=True)]
    shared = ['pid'] + [f'{t}_{r}' for t in ('old', 'new') for r in ROI]
    if len(first) != 300 or not first[shared].equals(second[shared]) or set(first.pid) != set(patients):
        raise ValueError('Expected two complete readings of the same 300 images from 33 patients')
    labels = np.stack([d[[f'{t}_{r}' for r in ROI]].to_numpy()
                       for d, t in [(first, 'old'), (first, 'new'), (first, 'ext'), (second, 'ext')]])
    if not np.isin(labels, range(5)).all():
        raise ValueError('All four ROI grades must be in 0..4')

    # Phase 2 selected these images from unified_labels. Phase 3 supplies all
    # four readings and the patient groups used for every split.
    def differences(rows):
        counts = (rows[ROI].to_numpy() != labels[0]).sum(axis=0)
        return dict(patient_id=int((rows.patient_id != first.pid).sum()), **dict(zip(ROI, map(int, counts))))

    source = manifest_rows(ROOT / 'CXR/unified_labels.csv', first.index)
    mismatch = differences(source)
    if any(mismatch.values()):
        raise ValueError(f'unified_labels.csv vs Phase 3 mismatch counts: {mismatch}')

    merged = manifest_rows(manifest, first.index)
    print(f'Phase 3: 300 images, 33 patients | Merged vs Phase 3 mismatch counts: {differences(merged)}',
          flush=True)
    # UID identifies the normalized PNG and mask. Reject conflicting source
    # images or a split/merge of patient identities even if the UIDs match.
    if 'src_frame' in merged:
        changed = merged.src_frame.str.strip().str.lower() != source.src_frame.str.strip().str.lower()
        if changed.any():
            raise ValueError(f'Merged source frame differs for {changed.sum()} Phase 3 image UIDs')
    links = pd.concat([first.pid, merged.patient_id], axis=1).drop_duplicates()
    if links.patient_id.eq('').any() or not links.pid.is_unique or not links.patient_id.is_unique:
        raise ValueError('Merged and Phase 3 patient groups differ for the matched image UIDs')
    df = first[['pid']].rename(columns={'pid': 'patient_id'}).reset_index()
    df[ROI] = labels[0]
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

    for rep in SPLITS:
        group = np.random.default_rng(rep).permutation(patients)[:16]
        # The original matching helper uses year as a two-group identifier.
        frame['year'] = np.where(frame.patient.isin(group), 2024, 2026)
        for a, b in PAIRS:
            frame[ROI] = np.where(frame.year.to_numpy()[:, None] == 2024, labels[a], labels[b])
            ma, mb = phase1.match_two_cohorts(frame, seed=0, n_bins=5)
            comparisons[rep, a, b] = (cross(2024, a, b), cross(2026, b, a),
                                      matched(2024, a, ma), matched(2026, b, mb))
    return jobs, comparisons


def input_views(uids, buffers):
    """Views of the same FP32 storage in the parent and each spawned worker."""
    import torch
    tensors = [torch.frombuffer(buf, dtype=torch.float32).view(len(uids), *shape) for buf, shape in buffers]
    return dict(zip(uids, zip(*tensors)))


def preload_inputs(ctx, uids):
    from Experiment.Phase1.A_analysis import core

    uids = tuple(map(str, uids))
    size, r = core.IMG_SIZE, core.R
    shapes = ((1, size, size), (r, 4), (r, size, size))
    buffers = [(ctx.RawArray('f', len(uids) * int(np.prod(shape))), shape) for shape in shapes]
    for uid, dest in tqdm(input_views(uids, buffers).items(), desc='Loading shared inputs', unit='image'):
        for target, value in zip(dest, core.load_dorga_input(uid)):
            target.copy_(value)
    return uids, buffers


def bind_gpu(ranks, lock, shared):
    import torch
    global IMAGE_CACHE
    torch.cuda.set_device(ranks.get())
    tqdm.set_lock(lock)
    IMAGE_CACHE = input_views(*shared)


def train(df, labels, name, job):
    from Experiment.Phase1.A_analysis import core

    idx, split, src, dst, seed = job
    path = CACHE / name / 'test_preds.npz'
    if path.is_file():
        return
    started = perf_counter()
    part = df.loc[idx].copy()
    part['split'] = split
    test = split == 'test'
    part[ROI] = np.where(test[:, None], labels[dst, idx], labels[src, idx])
    # Keep verbose epoch metrics out of the shared progress and ROI tables.
    path.parent.mkdir(parents=True, exist_ok=True)
    with (path.parent / 'train.log').open('a', encoding='utf-8', buffering=1) as log, redirect_stdout(log):
        print(f"[{strftime('%Y-%m-%d %H:%M:%S %z')}] START {name} pid={getpid()}", flush=True)
        pred = core.run_one_dorga(name, seed, core.EPOCHS, CACHE, arm=name,
                                  prepared=(part, NAMES[src], NAMES[dst]), image_cache=IMAGE_CACHE)
        tmp = path.with_suffix('.tmp.npz')
        np.savez(tmp, uid=part.uid.to_numpy(dtype=str)[test], preds=pred)
        tmp.replace(path)
        print(f"[{strftime('%Y-%m-%d %H:%M:%S %z')}] DONE {name} total={perf_counter() - started:.2f}s", flush=True)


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


def summarize(df, labels, comparisons, outputs, pairs=PAIRS, reps=SPLITS):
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
    for a, b in pairs:
        diff = labels[b] - labels[a]
        totals = np.zeros((len(size), 4))
        np.add.at(totals, pid, diff)
        d = diff.mean(0)
        dl, dh = np.percentile((paired @ totals) / (paired @ size)[:, None], [2.5, 97.5], axis=0)
        estimates, obs_boot, corr_boot = [], [], []
        for rep in reps:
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


def run_splits(pool, df, labels, jobs, comparisons, pending):
    outputs = {}
    for rep in SPLITS:
        print(f'\n=== Patient split {rep + 1}/{len(SPLITS)} ===', flush=True)
        for number, (a, b) in enumerate(PAIRS, 1):
            title = f'Split {rep + 1}/{len(SPLITS)} | Pair {number}/{len(PAIRS)} {NAMES[a]} vs {NAMES[b]}'
            keys = list(dict.fromkeys(chain.from_iterable(comparisons[rep, a, b])))
            todo = [k for k in keys if k in pending]
            reused = len(keys) - len(todo)
            print(f'{title} | {len(todo)} new, {reused} reused', flush=True)
            # Submit only this pair. A fast GPU cannot start the next split.
            with tqdm(total=len(keys), initial=reused, desc=title, unit='model', dynamic_ncols=True) as bar:
                futures = [pool.submit(train, df, labels, k, jobs[k]) for k in todo]
                for future in as_completed(futures):
                    future.result()
                    bar.update()
            pending.difference_update(todo)
            outputs.update(predictions(df, {k: jobs[k] for k in keys if k not in outputs}))
            result = summarize(df, labels, comparisons, outputs, pairs=[(a, b)], reps=[rep])
            cols = ['roi', 'D', 'D_low', 'D_high', 'naive', 'delta_obs', 'obs_low', 'obs_high',
                    'delta_corr', 'corr_low', 'corr_high']
            table = result[cols].to_string(index=False, float_format='{:+.4f}'.format)
            print(f'{title} complete | {len(jobs) - len(pending)}/{len(jobs)} models | current split, 95% CI\n{table}',
                  flush=True)
    return summarize(df, labels, comparisons, outputs)


def main():
    import torch
    from Experiment.Phase1.A_analysis import core

    df, labels = load_data(core.CSV_PATH)
    jobs, comparisons = plan(df, labels)
    pending = {k for k in jobs if not (CACHE / k / 'test_preds.npz').is_file()}
    print(f'{len(jobs)} models, {len(pending)} remaining', flush=True)
    workers = min(torch.cuda.device_count(), len(pending))
    if pending:
        if not core.MRM_W.is_file():
            raise FileNotFoundError(core.MRM_W)
        if not workers:
            raise RuntimeError('DORGA training requires a visible CUDA GPU')
        ctx = get_context('spawn')
        shared = preload_inputs(ctx, df.uid)
        ranks, lock = ctx.SimpleQueue(), ctx.RLock()
        for rank in range(workers):
            ranks.put(rank)
        tqdm.set_lock(lock)
        with ProcessPoolExecutor(workers, mp_context=ctx, initializer=bind_gpu, initargs=(ranks, lock, shared)) as pool:
            summary = run_splits(pool, df, labels, jobs, comparisons, pending)
    else:
        summary = run_splits(None, df, labels, jobs, comparisons, pending)
    phase3.save(summary, 'c6_paired_cross')
    print('\n=== Final results across all five patient splits ===', flush=True)
    print(summary.to_string(index=False, float_format='{:+.4f}'.format), flush=True)


if __name__ == '__main__':
    main()
