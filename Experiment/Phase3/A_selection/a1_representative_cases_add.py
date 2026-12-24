"""RT_G1/RT_G2 추가 후보 각 2개; 기존 3A 자료와 NPZ는 보존."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import tempfile
import numpy as np
import pandas as pd
from PIL import Image
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from Experiment.Phase3.B_export.b1_make_npz import load_image, normalize_images

OUT = ROOT / 'Result/Phase3/A_selection'
SOURCE = Path('D:/InhaUH_CXR/2024 CXR/image_original')
RUNTIME = Path.home() / '.cache/codex-runtimes/codex-primary-runtime/dependencies'
ROI = ['RT', 'LT', 'RB', 'LB']

WORKBOOK = r'''
import fs from 'node:fs/promises';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';
const d=JSON.parse(await fs.readFile(process.argv[2],'utf8')), w=Workbook.create();
const s=w.worksheets.add('대표영상 선정');
s.showGridLines=false; s.freezePanes.freezeRows(6);
const all=s.getRange('A1:T10');
all.format.font.name='Malgun Gothic'; all.format.font.size=11;
all.format.rowHeight=32; all.format.verticalAlignment='center';
for(const [cell,text] of [['A1','Phase 3 A | RT 1·2등급 추가 후보 4개'],['A2','RT_G1 2개 · RT_G2 2개 / 기존 후보 17장 및 외부 판독 대상 환자 제외'],['A3','선정 여부: 1=선정, 0=제외, 빈칸=검토 대기. 노란 칸에 검토 내용을 입력합니다.'],['A4','후보 ID별 GUNet·STN 정규화 512×512 PNG. 원본 연결 정보는 J~T열입니다.']]){
  s.getRange(cell+':I'+cell.slice(1)).merge(); s.getRange(cell).values=[[text]];
}
s.getRange('A1').format.font.size=16;
s.getRange('A6:T6').values=[d.headers]; s.getRange('A7:T10').values=d.rows;
const h=s.getRange('A6:T6'); h.format.fill='#214F62'; h.format.font.color='#FFFFFF';
h.format.font.bold=true; h.format.wrapText=true; h.format.rowHeight=44;
h.format.horizontalAlignment='center';
for(const [range,width] of [['A:A',21],['B:B',13],['C:C',37],['D:E',10],['F:F',14],['G:I',31],['J:K',20],['L:L',64],['M:P',12],['Q:Q',26],['R:R',16],['S:T',67]])s.getRange(range).format.columnWidth=width;
s.getRange('F7:I10').format.fill='#FFF2CC'; s.getRange('G7:I10').format.wrapText=true;
s.getRange('L7:L10').format.wrapText=true; s.getRange('A7:T10').format.rowHeight=54;
s.getRange('F7:F10').dataValidation={rule:{type:'list',values:['0','1']}};
s.getRange('E7:F10').setNumberFormat('0'); s.getRange('M7:P10').setNumberFormat('0'); s.getRange('R7:R10').setNumberFormat('0');
w.recalculate();
const check=await w.inspect({kind:'table',range:s.name+'!A6:F10',include:'values',tableMaxRows:5,tableMaxCols:6});
console.log(check.ndjson);
await (await SpreadsheetFile.exportXlsx(w)).save(d.output);
await fs.rm(d.output+'.inspect.ndjson',{force:true});
await fs.writeFile(d.preview,new Uint8Array(await (await w.render({sheetName:s.name,range:'A1:I10',scale:1,format:'png'})).arrayBuffer()));
'''


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    existing = OUT / 'a1_representative_cases.xlsx'
    baseline = {p: digest(p) for p in [existing, *sorted((OUT / 'images').glob('*.png'))]}
    book = load_workbook(existing, read_only=True, data_only=True)
    old = list(book.worksheets[0].iter_rows(min_row=7, max_row=66, values_only=True))
    headers = [c.value for c in book.worksheets[0][6]][:18] + ['원본 SHA256', '표시 이미지 SHA256']
    book.close()
    assert len(old) == 60 and len({r[9] for r in old}) == 17
    source = pd.read_csv(ROOT / 'CXR/unified_labels.csv')
    excluded = set(pd.read_json(ROOT / 'Result/Phase3/B_export/internal_mapping.json').pid)
    assert len(excluded) == 33 and source.uid.is_unique
    pool = source[source.patient_id.str.startswith('24_') & ~source.patient_id.isin(excluded) & ~source.uid.isin({r[9] for r in old})].sort_values('uid')
    cases = pd.concat([pool[pool.RT.eq(g)].head(2) for g in (1, 2)])
    assert len(cases) == 4 and cases.uid.is_unique and cases.RT.value_counts().to_dict() == {1: 2, 2: 2}
    meta = pd.read_csv(SOURCE.parent / 'inhauh_meta.csv').set_index('filename', verify_integrity=True)
    paths = [SOURCE / Path(p).name for p in cases.image_path]
    raw_hashes = [digest(p) for p in paths]
    assert len(set(raw_hashes)) == 4
    assert not set(raw_hashes) & {digest(Path(r[11])) for r in old}
    for (_, r), path in zip(cases.iterrows(), paths):
        assert np.array_equal(meta.loc[path.name, ROI].to_numpy(int), r[ROI].to_numpy(int))
    print('RT_G1/RT_G2: two new images each; source labels and exclusions verified.', flush=True)
    import torch
    with torch.inference_mode():
        images = normalize_images([load_image(p) for p in paths])
    dest = OUT / 'images_add'
    dest.mkdir(parents=True, exist_ok=True)
    rows = []
    first_id = max(int(r[1][3:]) for r in old) + 1
    for i, ((index, r), path, image) in enumerate(zip(cases.iterrows(), paths, images)):
        assert image.shape == (512, 512) and np.isfinite(image).all() and image.min() >= 0 and image.max() <= 1
        cid = f'RT_G{int(r.RT)}_C{i % 2 + 4:02d}'
        png = dest / f'{cid}.png'
        display = np.clip(image * 255, 0, 255).astype(np.uint8)
        Image.fromarray(display).convert('RGB').save(png)
        with Image.open(png) as check:
            assert check.size == (512, 512) and np.array_equal(np.asarray(check.convert('L')), display)
        rows.append([cid, f'IMG{first_id+i:03d}', f'images_add/{cid}.png', 'RT', int(r.RT), None, None, None, None,
                     r.uid, r.patient_id, str(path), *r[ROI].to_numpy(int).tolist(), 'CXR/unified_labels.csv', int(index)+2, raw_hashes[i], digest(png)])
    output = OUT / 'a1_representative_cases_add.xlsx'
    if output.exists():
        book = load_workbook(output, read_only=True, data_only=True)
        edits = {r[0]: list(r[5:9]) for r in book.worksheets[0].iter_rows(min_row=7, values_only=True) if r[0]}
        book.close()
        for r in rows:
            r[5:9] = edits.get(r[0], [None] * 4)
    with tempfile.TemporaryDirectory(prefix='phase3a_add_') as temp:
        temp = Path(temp)
        payload = temp / 'input.json'
        payload.write_text(json.dumps(dict(headers=headers, rows=rows, output=str(output), preview=str(temp/'preview.png')), ensure_ascii=False), encoding='utf-8')
        builder = temp / 'workbook.mjs'
        builder.write_text(WORKBOOK, encoding='utf-8')
        # The builder resolves only the bundled runtime's spreadsheet package.
        subprocess.run(['cmd', '/c', 'mklink', '/J', str(temp/'node_modules'), str(RUNTIME/'node/node_modules')], check=True, stdout=subprocess.DEVNULL)
        subprocess.run([str(RUNTIME/'node/bin/node.exe'), str(builder), str(payload)], check=True)
        preview = Path(tempfile.gettempdir()) / 'phase3a_add_preview.png'
        preview.write_bytes((temp/'preview.png').read_bytes())
    book = load_workbook(output, read_only=True, data_only=False)
    saved = list(book.worksheets[0].iter_rows(min_row=7, max_row=10, values_only=True))
    assert [list(r) for r in saved] == rows
    book.close()
    for r in saved:
        s = source.iloc[r[17]-2]
        assert s.uid == r[9] and s.patient_id == r[10] and int(s.RT) == r[4]
        assert np.array_equal(s[ROI].to_numpy(int), r[12:16])
        assert digest(Path(r[11])) == r[18] and digest(OUT/r[2]) == r[19]
        assert r[10] not in excluded and r[9] not in {x[9] for x in old}
    assert all(digest(p) == h for p, h in baseline.items())
    print(json.dumps({'output': str(output), 'candidates': [r[0] for r in rows], 'uids': [r[9] for r in rows],
                      'verified': '4 source mappings / 512x512 / hashes / exclusions / existing files preserved'}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
