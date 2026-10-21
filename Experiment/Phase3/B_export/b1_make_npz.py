"""Build Phase 3 NPZ from RAW_IMAGE using the supplied Phase 2 exporter."""
from pathlib import Path
from datetime import datetime
import json
import re
import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'Result/Phase3/B_export'
LOCAL_CXR_ROOT = Path('D:/InhaUH_CXR')
SERVER_CXR_PREFIX = '/shared/home/mai/JeongGeon/Private/CXR/'
TARGET_SIZE = 1024
RAW_EXTS = ('.jpg', '.jpeg', '.png')
SEED = 20261022
ROI_ORDER = ('RT', 'LT', 'RB', 'LB')

def resolve_raw_image(npz_image_path: Path) -> Path | None:
    """NPZ_IMAGE/01_a0001.png -> RAW_IMAGE/A0001.jpg

    The two trees use different naming: NPZ_IMAGE prefixes a sequence number and
    lowercases the id, RAW_IMAGE keeps the plain uppercase id. Cases with split
    studies have NPZ_IMAGE1..4 paired with RAW_IMAGE1..4, but some pair every
    NPZ_IMAGEn with a single RAW_IMAGE, so try the numbered dir first.
    """
    stem = re.sub(r"^\d+_", "", npz_image_path.stem).upper()
    parent = npz_image_path.parent
    candidate_dirs = [
        parent.parent / parent.name.replace("NPZ_IMAGE", "RAW_IMAGE"),
        parent.parent / "RAW_IMAGE",
    ]
    for directory in candidate_dirs:
        for ext in RAW_EXTS:
            candidate = directory / (stem + ext)
            if candidate.exists():
                return candidate
    return None


def remap_image_path(server_path: str) -> Path:
    path = str(server_path).strip()
    if path.startswith(SERVER_CXR_PREFIX):
        rel = path[len(SERVER_CXR_PREFIX):]
        if rel.startswith("2026 CXR/"):
            rel = "2026.05 CXRs/Dataset/" + rel[len("2026 CXR/"):]
        local = LOCAL_CXR_ROOT / Path(rel)
        if local.parent.name.startswith("NPZ_IMAGE"):
            raw = resolve_raw_image(local)
            if raw is None:
                raise FileNotFoundError(f"No RAW_IMAGE counterpart for {local}")
            return raw
        return local
    return Path(path)


def load_image(path: Path) -> np.ndarray:
    suffix = path.suffix.lower()

    if suffix in {".png", ".jpg", ".jpeg"}:
        img = Image.open(path).convert("L")

    elif suffix in {".dcm", ".dicom"}:
        try:
            import pydicom
        except ImportError as exc:
            raise RuntimeError("pydicom is required to load DICOM files") from exc

        ds = pydicom.dcmread(str(path), force=True)
        arr = ds.pixel_array.astype(np.float32)
        lo = float(np.nanmin(arr))
        hi = float(np.nanmax(arr))
        if hi > lo:
            arr = (arr - lo) / (hi - lo) * 255.0
        else:
            arr = np.zeros_like(arr)
        arr = arr.astype(np.uint8)
        img = Image.fromarray(arr).convert("L")

    else:
        raise ValueError(f"Unsupported image file extension: {path}")

    # RAW_IMAGE files are full detector resolution and not square. app.py's
    # preprocess() does the same non-aspect-preserving resize to 1024, and
    # GUNet's fc_mu is wired to inputsize 1024, so 1024 is not negotiable.
    if img.size != (TARGET_SIZE, TARGET_SIZE):
        img = img.resize((TARGET_SIZE, TARGET_SIZE), Image.BILINEAR)

    # Single channel: GUNet takes 1 channel and STN takes 1 channel. Every
    # source is R==G==B, so dropping to L loses nothing.
    return np.array(img, dtype=np.uint8)


def main():
    mapping = pd.read_json(OUT / 'internal_mapping.json')
    d = pd.read_csv(ROOT / 'Result/Phase2/C_analysis/c1_read_results.csv')
    d = d[d.record_type.eq('presentation')].set_index('uid2', verify_integrity=True)
    primary = d[d.year.eq(2026) & d.read_type.eq('first_read') & d.pi_uid.notna()]
    assert len(mapping) == 329 and mapping.uid.nunique() == 300
    assert mapping.pid.nunique() == 33 and mapping.primary.sum() == 300
    assert mapping.ms_id.nunique() == 47 and mapping.uid2.is_unique
    assert set(mapping.loc[mapping.primary, 'phase2_uid2']) == set(primary.index)
    for r in mapping.itertuples():
        row = d.loc[r.phase2_uid2]
        assert row.uid == r.uid and row.pid == r.pid and row.ms_id == r.phase2_ms_id
        assert int(row.seq2) == r.seq2
    for _, g in mapping.groupby('ms_id'):
        assert len(g) == 7 and g.phase2_ms_id.nunique() == 1
        assert sorted(g.seq2) == list(range(1,8))
    image_map = {r.uid2: remap_image_path(d.loc[r.phase2_uid2, 'image_path'])
                 for r in mapping.itertuples()}
    missing = [str(p) for p in image_map.values() if not p.is_file()]
    assert not missing, missing
    dest = OUT / 'npz_sequences'
    dest.mkdir(parents=True, exist_ok=True)
    required = {'patient_id','user_id','timestamp','gallery','original_images',
                'inference','inference_edit','inference_posthoc','original_reading'}
    for ms_id, group in mapping.groupby('ms_id', sort=True):
        rows = group.sort_values('seq2')
        labels = rows.uid2.tolist()
        images = np.stack([load_image(image_map[u]) for u in labels])
        assert images.shape == (7,1024,1024) and images.dtype == np.uint8
        blank = np.zeros((7,4), dtype=object)
        original = d.loc[rows.phase2_uid2.tolist(), ['old_' + roi for roi in ROI_ORDER]].to_numpy()
        assert np.isfinite(original).all() and np.equal(original, np.round(original)).all()
        assert ((original >= 0) & (original <= 4)).all()
        original = original.astype(np.int64)
        path = dest / f'{ms_id}.npz'
        np.savez(path, patient_id=ms_id, user_id='Phase3',
                 timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                 gallery=np.array(labels), original_images=images,
                 inference=blank, inference_edit=blank.copy(),
                 inference_posthoc=np.array(None, dtype=object),
                 original_reading=original)
        with np.load(path, allow_pickle=True) as z:
            assert set(z.files) == required
            assert z['gallery'].tolist() == labels
            assert z['original_images'].shape == (7,1024,1024)
            assert z['original_images'].dtype == np.uint8
            assert np.array_equal(z['original_images'], images)
            for field in ('inference','inference_edit'):
                assert z[field].shape == (7,4) and np.all(z[field] == 0)
            assert z['inference_posthoc'].item() is None
            assert np.array_equal(z['original_reading'], original)
    assert len(list(dest.glob('*.npz'))) == 47
    summary = dict(seed=SEED, sequences=47, presentations=329, unique_images=300,
                   patients=33, additional_presentations=29, source=str(LOCAL_CXR_ROOT),
                   image_shape=[7,1024,1024], dtype='uint8', blank_score=0,
                   pixel_equality_verified=True, input='RAW_IMAGE', mapping_preserved=True,
                   field_count=9, roi_order=list(ROI_ORDER),
                   original_reading_source='c1_read_results old_RT,old_LT,old_RB,old_LB')
    print(json.dumps(summary))


if __name__ == '__main__':
    main()
