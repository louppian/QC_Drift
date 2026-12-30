"""Preprocess all migrated Phase2 NPZ sequences using LabelOnly operations."""
from pathlib import Path
import sys
import json
import numpy as np
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from Model.LabelOnlyPreprocess import normalize_images
SOURCE = ROOT / 'Result/Phase2/B_export/npz_sequences_labelonly'
OUTPUT = ROOT / 'Result/Phase2/B_export/npz_sequences_preprocessed'

def main():
    paths = sorted(SOURCE.glob('*.npz'))
    assert len(paths) == 165, f'Expected 165 sequences, got {len(paths)}'
    assert not OUTPUT.exists(), 'Output exists; preserve existing results'
    OUTPUT.mkdir()
    for index, path in enumerate(paths, 1):
        with np.load(path, allow_pickle=True) as z:
            data = {key: z[key] for key in z.files}
        assert len(data['original_images']) == 7, path.name
        data['original_images'] = np.stack(normalize_images(data['original_images']))
        assert data['original_images'].shape == (7, 512, 512)
        np.savez(OUTPUT / path.name, **data)
        if index % 10 == 0 or index == len(paths):
            print(f'Preprocessed {index}/{len(paths)}', flush=True)
    print('Complete: 165 sequences, 1155 presentations', flush=True)

if __name__ == '__main__':
    main()
