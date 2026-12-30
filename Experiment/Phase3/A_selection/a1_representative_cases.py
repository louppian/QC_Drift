"""Phase 3 A: 60 ROI candidates, original/ROI images and one review workbook."""
from pathlib import Path
import hashlib
import json
import subprocess
import tempfile
import sys
import numpy as np
import pandas as pd
from PIL import Image
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'Result/Phase3/A_selection'
SOURCE = Path('D:/InhaUH_CXR/2024 CXR/image_original')
RUNTIME = Path.home() / '.cache/codex-runtimes/codex-primary-runtime/dependencies'
ROI = ['RT', 'LT', 'RB', 'LB']
sys.path.insert(0, str(ROOT))
from Model.LabelOnlyPreprocess import normalize_images
from Experiment.Phase3.B_export.b1_make_npz import load_image

WORKBOOK = r'''
import fs from 'node:fs/promises';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';
let input=''; for await (const chunk of process.stdin) input+=chunk;
const d=JSON.parse(input), w=Workbook.create();
const s=w.worksheets.add('대표영상 선정'), p=w.worksheets.add('판독 기준');
function base(sheet, range) {
  sheet.showGridLines=false;
  sheet.getRange(range).format.font.name='Malgun Gothic';
  sheet.getRange(range).format.font.size=11;
  sheet.getRange(range).format.rowHeight=30;
  sheet.getRange(range).format.verticalAlignment='center';
  sheet.freezePanes.freezeRows(6);
}
function header(sheet, range) {
  sheet.getRange(range).format.fill='#214F62';
  sheet.getRange(range).format.font.color='#FFFFFF';
  sheet.getRange(range).format.font.bold=true;
  sheet.getRange(range).format.wrapText=true;
  sheet.getRange(range).format.rowHeight=40;
}
base(s,'A1:U66'); base(p,'A1:F31');
s.getRange('A1:I1').merge(); s.getRange('A1').values=[['Phase 3 A | 대표영상 후보 60개']];
s.getRange('A1').format.font.size=16;
s.getRange('A2:E2').merge(); s.getRange('A2').values=[['선정 합계 / 전체 조합에서 2개씩 선정 시 40개']];
s.getRange('F2').formulas=[['=SUM(F7:F66)']];
s.getRange('A3:I3').merge(); s.getRange('A3').values=[['선정 여부: 1=선정, 0=제외, 빈칸=검토 대기. 조합별 적절한 사례를 최대 2개 선정합니다.']];
s.getRange('A4:I4').merge(); s.getRange('A4').values=[['적절한 사례가 없으면 해당 조합의 비고에 없음 / 김정수 교수님 추가 사례 요청을 기록합니다.']];
s.getRange('A5:I5').merge(); s.getRange('A5').values=[['후보 ID별 GUNet·STN 정규화 512×512 이미지. ROI·등급은 D·E열, 원본 이미지 경로는 L열입니다. 노란 칸은 전문의 입력입니다.']];
s.getRange('A6:U6').values=[d.headers]; header(s,'A6:U6');
s.getRange('A7:U66').values=d.rows;
for(const [range,width] of [['A:A',21],['B:C',14],['D:E',10],['F:F',13],['G:I',32],['J:K',20],['L:L',50],['M:P',11],['Q:R',64],['S:S',38],['T:T',22],['U:U',52]]) s.getRange(range).format.columnWidth=width;
s.getRange('F7:I66').format.fill='#FFF2CC'; s.getRange('G7:I66').format.wrapText=true;
s.getRange('C:C').format.columnWidth=28; 
s.getRange('F7:F66').dataValidation={rule:{type:'list',values:['0','1']}};
s.getRange('H7:H66').dataValidation={rule:{type:'list',values:['0','1','2','3','4']}};
s.getRange('F7:F66').setNumberFormat('0');
p.getRange('A1:F1').merge(); p.getRange('A1').values=[['Phase 3 A | 판독 기준']]; p.getRange('A1').format.font.size=16;
p.getRange('A3:F3').merge(); p.getRange('A3').values=[['공통 5개 등급 기준과 RT·LT·RB·LB별 차이를 작성합니다.']];
p.getRange('A4:F4').merge(); p.getRange('A4').values=[['ROI별 행에는 공통 기준에 추가되는 소견과 구분 기준을 기록합니다.']];
p.getRange('A6:F6').values=[['구분','등급','등급 정의','주요 소견','아래 등급과 구분','위 등급과 구분']]; header(p,'A6:F6');
p.getRange('A7:F31').values=['공통','RT','LT','RB','LB'].flatMap(r=>[0,1,2,3,4].map(g=>[r,g,null,null,null,null]));
p.getRange('C7:F31').values=d.criteria;
p.getRange('A:B').format.columnWidth=12; p.getRange('C:F').format.columnWidth=35;
p.getRange('C7:F31').format.fill='#FFF2CC'; p.getRange('C7:F31').format.wrapText=true; p.getRange('A7:F31').format.rowHeight=54;
await w.recalculate();
// Exercise the count, then restore the empty specialist-input cells.
for(let i=0;i<60;i++) s.getCell(i+6,5).values=[[i%3<2 ? 1 : 0]];
await w.recalculate(); if(Number(s.getRange('F2').values[0][0])!==40) throw Error('Selected count != 40');
s.getRange('F7').values=[[0]]; await w.recalculate(); if(Number(s.getRange('F2').values[0][0])!==39) throw Error('Count update failed');
s.getRange('F7:F66').values=d.rows.map(r=>[r[5]]); await w.recalculate();
const errors=await w.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#SPILL!',options:{useRegex:true,maxResults:10},summary:'formula scan'});
console.log(errors.ndjson);
await (await SpreadsheetFile.exportXlsx(w)).save(d.output);
await fs.rm(d.output+'.inspect.ndjson',{force:true});
for(const [sheet,range,name] of [['대표영상 선정','A1:I12','selection'],['판독 기준','A1:F12','criteria']]) {
  const preview=await w.render({sheetName:sheet,range,scale:1,format:'png'});
  await fs.writeFile(`${d.preview}/${name}.png`,new Uint8Array(await preview.arrayBuffer()));
}
console.log('Workbook exported; count verified at 40, 39; review entries preserved.');
'''


def main():
    source = pd.read_csv(ROOT / 'CXR/unified_labels.csv')
    mapping = pd.read_json(ROOT / 'Result/Phase3/B_export/internal_mapping.json')
    excluded = set(mapping.pid)
    assert len(excluded) == 33 and mapping.uid.nunique() == 300
    pool = source[source.patient_id.str.startswith('24_') & ~source.patient_id.isin(excluded)].sort_values('uid').reset_index(drop=True)
    meta = pd.read_csv(SOURCE.parent / 'inhauh_meta.csv').set_index('filename', verify_integrity=True)
    grades = pool[ROI].to_numpy(int)
    need = np.full((4, 5), 3)
    selected, cases = [], []
    # Reuse one CXR for multiple ROIs; ties follow original uid order.
    while need.sum():
        score = (need[np.arange(4), grades] > 0).sum(axis=1)
        score[selected] = -1
        i = int(score.argmax())
        assert score[i] > 0
        selected.append(i)
        for j, grade in enumerate(grades[i]):
            if need[j, grade]:
                cases.append((i, ROI[j], int(grade), int(4 - need[j, grade])))
                need[j, grade] -= 1
    assert len(cases) == 60 and not set(pool.iloc[selected].patient_id) & excluded
    (OUT / 'images').mkdir(parents=True, exist_ok=True)
    image_ids = {i: f'IMG{n:03d}' for n, i in enumerate(selected, 1)}
    hashes, display_hashes = {}, {}
    normalized = {}
    for start in range(0, len(selected), 7):
        batch = selected[start:start+7]
        normalized.update(zip(batch, normalize_images([load_image(SOURCE / Path(pool.loc[i, 'image_path']).name) for i in batch])))
    for i in selected:
        row = pool.loc[i]
        path = SOURCE / Path(row.image_path).name
        assert np.array_equal(meta.loc[path.name, ROI].to_numpy(int), grades[i])
        assert normalized[i].shape == (512,512) and np.isfinite(normalized[i]).all()
        original = Image.fromarray(np.clip(normalized[i]*255,0,255).astype(np.uint8)).convert('RGB')
        hashes[i] = hashlib.sha256(path.read_bytes()).hexdigest()
        for _, roi, grade, n in [c for c in cases if c[0] == i]:
            candidate = f'{roi}_G{grade}_C{n:02d}'
            dest = OUT / 'images' / f'{candidate}.png'
            original.save(dest)
            with Image.open(dest) as check:
                assert check.size == (512,512) and np.array_equal(np.asarray(check),np.asarray(original))
            display_hashes[candidate] = hashlib.sha256(dest.read_bytes()).hexdigest()
    rows = []
    for i, roi, grade, n in sorted(cases, key=lambda c: (ROI.index(c[1]), c[2], c[3])):
        row = pool.loc[i]
        rows.append([f'{roi}_G{grade}_C{n:02d}',image_ids[i],f'images/{roi}_G{grade}_C{n:02d}.png',roi,grade,None,None,None,None,row.uid,row.patient_id,str(SOURCE/Path(row.image_path).name),*grades[i].tolist(),hashes[i],display_hashes[f'{roi}_G{grade}_C{n:02d}'],'CXR/unified_labels.csv',int(pool.index[i]),row.image_path])
    # The source row number refers to the input CSV, rather than the filtered pool.
    index = dict(zip(source.uid, source.index + 2))
    for row in rows:
        row[19] = int(index[row[9]])
    headers = ['후보 ID','영상 ID','정규화 이미지 경로','ROI','기존 등급','선정 여부 1/0','핵심 소견','다른 등급 의견','비고 / 없음·추가 요청','원본 uid','원본 환자 ID','원본 이미지 경로','원본 RT','원본 LT','원본 RB','원본 LB','원본 SHA256','표시 이미지 SHA256','원본 라벨 파일','원본 CSV 행 번호','기존 기록 이미지 경로']
    criteria = [[None]*4 for _ in range(25)]
    existing = OUT/'a1_representative_cases.xlsx'
    if existing.exists():
        old = load_workbook(existing, read_only=True)
        edits = {r[0]: list(r[5:9]) for r in old['대표영상 선정'].iter_rows(min_row=7,max_row=66,values_only=True)}
        for r in rows:
            r[5:9] = edits.get(r[0], [None]*4)
        criteria = [list(r) for r in old['판독 기준'].iter_rows(min_row=7,max_row=31,min_col=3,max_col=6,values_only=True)]
        old.close()
    temp = Path(tempfile.mkdtemp(prefix='phase3a_', dir=Path.home()/'.codex/visualizations/2026/10/19/01a1525d-97c8-7053-9453-eb024ece8b4e'))
    payload = dict(rows=rows, criteria=criteria, headers=headers, output=str(OUT/'a1_representative_cases.xlsx'), preview=str(temp))
    subprocess.run([str(RUNTIME/'node/bin/node.exe'),'--input-type=module','-e',WORKBOOK], input=json.dumps(payload,ensure_ascii=False), encoding='utf-8', cwd=RUNTIME/'node', check=True)
    book = load_workbook(payload['output'], read_only=True, data_only=False)
    saved = list(book['대표영상 선정'].iter_rows(min_row=7, max_row=66, values_only=True))
    assert len(saved) == 60 and len({r[0] for r in saved}) == 60
    assert book['대표영상 선정']['F2'].value == '=SUM(F7:F66)'
    assert len(list(book['판독 기준'].iter_rows(min_row=7,max_row=31,values_only=True))) == 25
    for actual, expected in zip(saved, rows):
        assert list(actual) == expected
        original = source.iloc[actual[19]-2]
        assert original.uid == actual[9] and original.patient_id == actual[10]
        assert original[actual[3]] == actual[4]
        assert np.array_equal(original[ROI].to_numpy(int), actual[12:16])
        assert actual[10] not in excluded
        assert hashlib.sha256(Path(actual[11]).read_bytes()).hexdigest() == actual[16]
        assert hashlib.sha256((OUT/actual[2]).read_bytes()).hexdigest() == actual[17]
        with Image.open(OUT/actual[2]) as image:
            assert image.size == (512,512)
    for image_id in image_ids.values():
        for name in (f'{image_id}.png', f'{image_id}_roi.png'):
            old_path = (OUT/'images'/name).resolve()
            assert old_path.parent == (OUT/'images').resolve()
            old_path.unlink(missing_ok=True)
    assert len(list((OUT/'images').glob('*.png'))) == 60
    book.close()
    print(f'60 candidates / {len(selected)} CXR / {pool.iloc[selected].patient_id.nunique()} patients; GUNet+STN 512x512, source mappings, labels and patient exclusion verified; previews: {temp}')


if __name__ == '__main__':
    main()
