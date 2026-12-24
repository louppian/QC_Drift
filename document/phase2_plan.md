# Phase 2 계획서: blind test 표적 재판독과 고정 AI 평가

## 1. 목적

Phase 1에서 선정한 RB 3·4 경계를 동일 판독자의 blind test 재판독으로 평가한다. 상대적 기준 차이가 어느 코호트의 실제 변화로 나타나는지 가설 1a·1b로 평가하고, 변화의 구성을 당시 AI와의 관계에 따라 가설 2a·2b로 평가한다. 같은 영상과 고정된 AI 예측의 평가 변화를 연결한다.

## 2. 분석 대상과 판독 조건

| 분석 대상 | 구성 | 역할 |
|---|---|---|
| 주 분석 | 최초 제시 800장: 1차 코호트 500장·61명, 2차 코호트 300장·33명 | 사전 선정한 영상의 재판독 변화를 평가한다 |
| 고유 영상 분석 | 추가 31장을 포함한 831장 | 보조 결과를 평가한다 |
| 전체 제시 분석 | 1,155회 | 반복 제시를 포함한 보조 결과를 평가한다 |
| AI 직접 비교 | 2차 코호트 주 분석 300장·33명 | 동일 AI의 평가 변화를 확인한다 |
| Hidden duplicate 분석 | 287개 영상·324쌍 | 재판독 내 판단 일관성을 평가한다 |

1차 코호트 판독 기간은 2021-04-07–2023-12-13, 2차 코호트 판독 기간은 2026-04-16–2026-05-28, 재판독 기간은 2026-08-18–2026-10-12로 기록한다. 기존 판독은 각각 AI 비보조·AI 보조로 구분하고, 재판독은 AI 예측을 가린 공통 조건으로 수행한다.

## 3. Mini-sequence 표본 설계

- 두 코호트의 기존 RB 3·4등급 영상을 전수 포함하도록 최소 개수의 연속 7장 구간을 구성한다. 포함 대상은 1차 코호트 203장, 2차 코호트 177장으로 정한다.
- 1차 코호트 대조군은 길이 7 후보 310개에서 41개를 균형 표집한 기존 선정 결과를 사용한다. 1,000회 추출 중 선정 영상의 ROI×기존 등급 분포와 모집단 분포 사이 L1 편차가 가장 작은 표본을 채택한다.
- 선택한 구간 안의 모든 영상과 네 ROI를 판독한다. 구간 내부 원자료 순서를 유지하고 구간 사이 순서를 무작위화한다.
- 기존 라벨·AI 예측·촬영 연도·환자 식별자·선정 경로·표적 ROI·반복 여부를 가린 blind test로 구성한다.
- 원본 선정 구간 144개와 추가 구간 21개를 합쳐 165개 구간을 제시한다. 같은 환자나 영상을 공유하는 구간의 최소 제시 순위 간격은 5로 설정한다.
- Hidden duplicate는 구간 겹침에서 발생하는 반복 제시와 ROI×기존 등급 구성의 부족분을 보완하는 추가 구간으로 구성한다. 현재 duplicate 대상 수를 $n$, 후보 구간이 추가하는 대상 수를 $a$로 정의하고, L1 편차 개선량이 $1/(n+a)$ 이상인 구간을 채택한다. 개선량이 기준보다 작으면 선택을 종료한다.
- 주 분석에는 선정 노트북의 원래 선정 영상 800장의 최초 제시를 연결한다. 분모 자격은 각 ROI의 기존 등급으로 결정한다.

### 3.1 포함확률과 가중치

후보 구간 수 $N$, 선택 구간 수 $m$, 영상 $i$를 포함하는 후보 수 $k_i$에 대해 다음 표집 포함확률을 사용한다.

$$
\pi_i=1-\frac{\binom{N-k_i}{m}}{\binom{N}{m}},\qquad w_i=1/\pi_i.
$$

전수 포함 영상은 $\pi_i=1$로 설정한다. 위 SRS 포함확률은 균형 표본 채택에 따른 근사로 기술한다. 같은 영상의 네 ROI에는 같은 영상 가중치를 적용한다. 주 분석의 경계 추정은 역확률 가중 비율, 교차표와 평균 변화는 동일 가중 기술통계로 제시한다. 고유 영상·전체 제시 보조 분석은 동일 가중치를 사용한다.

## 4. 경계별 방향성 이동

기존 등급은 $Y_y$, 재판독 등급은 $Y_{\mathrm{re}}$, 코호트는 $y\in\{1,2\}$, ROI는 $r$로 표기한다.

$$
\Delta_{y,r,k(k+1)}
=P(Y_{\mathrm{re}}\ge k+1\mid Y_y=k,y,r)
-P(Y_{\mathrm{re}}\le k\mid Y_y=k+1,y,r).
$$

첫 항은 기존 낮은 인접 등급의 높은 쪽 변경률, 둘째 항은 기존 높은 인접 등급의 낮은 쪽 변경률로 정의한다. 양수는 높은 쪽 변경률 우세, 음수는 낮은 쪽 변경률 우세로 해석한다.

$$
\widehat\Delta_{y,r,k(k+1)}
=\frac{\sum_iw_i\mathbb{1}(Y_{y,i}=k)\mathbb{1}(Y_{\mathrm{re},i}\ge k+1)}{\sum_iw_i\mathbb{1}(Y_{y,i}=k)}
-\frac{\sum_iw_i\mathbb{1}(Y_{y,i}=k+1)\mathbb{1}(Y_{\mathrm{re},i}\le k)}{\sum_iw_i\mathbb{1}(Y_{y,i}=k+1)}.
$$

각 합은 해당 코호트·ROI의 분석 영상에 대해 계산한다. 특히 1차 코호트 RB 3·4는 다음과 같이 정의한다.

$$
\Delta_{1,RB,34}
=P(Y_{\mathrm{re},RB}=4\mid Y_{1,RB}=3)
-P(Y_{\mathrm{re},RB}\le3\mid Y_{1,RB}=4).
$$

아래첨자 1은 1차 코호트, RB는 ROI, 34는 경계로 정의하고, 도착 판독은 re로 고정한다. 2차 코호트는 아래첨자를 2로 바꾸어 같은 방식으로 정의한다.

## 5. 가설 1a·1b: 재판독 변화 방향

$$
T=\Delta_{1,RB,34},\quad U=\Delta_{2,RB,34},\quad
\Delta_{\mathrm{condition}}=T-U,
$$

$$
\Delta_{\mathrm{cutpoint},1}=T-\Delta_{1,RB,23},\qquad
\Delta_{\mathrm{cutpoint},2}=U-\Delta_{2,RB,23}.
$$

$$
H_{1a}:T>0,\quad\Delta_{\mathrm{condition}}>0,\quad\Delta_{\mathrm{cutpoint},1}>0.
$$

$$
H_{1b}:U<0,\quad\Delta_{\mathrm{condition}}>0,\quad\Delta_{\mathrm{cutpoint},2}<0.
$$

- 가설 1a는 1차 코호트 기존 고등급의 높은 쪽 변화를 평가한다.
- 가설 1b는 2차 코호트 기존 고등급의 낮은 쪽 변화를 평가한다.
- 각 가설은 세 방향 조건의 공동 충족으로 평가한다. 양의 조건은 단측 95% 하한>0, 음의 조건은 단측 95% 상한<0으로 판정한다.
- 가설별 공동 조건은 모든 구성 조건을 요구하는 intersection–union 구조로 정리한다. 각 구성 조건의 수준 0.05를 적용하고, 가설별 공동 판정과 개별 성분 결과를 함께 제시한다.
- 두 가설을 모두 지지하면 두 코호트의 변화가 함께 기여하는 것으로 해석한다. 한 가설을 지지하면 해당 코호트의 변화로 상대적 차이를 구체화한다. 구간이 0을 포함하는 성분은 해당 방향의 정밀도와 불확실성을 함께 보고한다.

## 6. 가설 2a·2b: 당시 AI와 변화의 구성

2차 코호트의 기존 RB 4등급 전체를 공통 분모로 정의한다.

$$
B=P(\mathrm{AI}=4,Y_{\mathrm{re}}\le3\mid Y_2=4),
$$

$$
C=P(\mathrm{AI}\le3,Y_{\mathrm{re}}\le3\mid Y_2=4),\qquad
B+C=P(Y_{\mathrm{re}}\le3\mid Y_2=4).
$$

$$
H_{2a}:C-B<0,\qquad H_{2b}:C-B>0.
$$

가설 2a는 AI와 함께 높았던 판단의 변경 비중 우세, 가설 2b는 AI보다 높게 부여했던 판단의 변경 비중 우세로 정의한다. C−B 한 개의 추정값과 신뢰구간으로 경쟁적 방향을 평가한다. B·C의 비교는 관찰된 등급 관계와 변화의 구성으로 해석한다.

가설 2a는 C−B의 단측 95% 상한<0, 가설 2b는 단측 95% 하한>0으로 판정한다. 각 AI 집단 안의 변경률도 함께 제시한다.

$$
P(Y_{\mathrm{re}}\le3\mid Y_2=4,\mathrm{AI}=4),\quad
P(Y_{\mathrm{re}}\le3\mid Y_2=4,\mathrm{AI}\le3).
$$

## 7. 모든 경계의 판단 유지와 변경

각 $k=0,1,2,3$에 대해 AI보다 높은 쪽의 기존 판단이 AI 쪽으로 바뀐 비율과 반대 방향의 비율을 정의한다.

$$
q_k=P(Y_{\mathrm{re}}\le k\mid\mathrm{AI}\le k,Y_2\ge k+1),
$$

$$
\widetilde q_k=P(Y_{\mathrm{re}}\ge k+1\mid\mathrm{AI}\ge k+1,Y_2\le k).
$$

기존 높은 쪽 유지율은 $1-q_k$로 계산한다. 3·4 경계와 다른 경계의 차이는 $q_3-q_k$로 제시한다. 같은 영상이 여러 경계에 포함되는 구조를 환자 단위 공동 추출로 보존한다. 경계의 같은 쪽 판단과 등급 일치를 구분하여 해석한다.

## 8. Hidden duplicate와 맥락 평가

재판독 최초 제시 등급을 $Y_{\mathrm{re},i,0}$, 추가 제시 등급을 $Y_{\mathrm{re},i,t}$로 정의한다. 각 추가 제시를 최초 제시와 연결한 쌍 집합을 $\mathcal P$로 정의한다.

$$
\mathrm{ACC}_{\mathrm{dup}}=\frac1{|\mathcal P|}\sum_{(i,t)\in\mathcal P}\mathbb{1}(Y_{\mathrm{re},i,0}=Y_{\mathrm{re},i,t}),
$$

$$
\mathrm{MAE}_{\mathrm{dup}}=\frac1{|\mathcal P|}\sum_{(i,t)\in\mathcal P}|Y_{\mathrm{re},i,0}-Y_{\mathrm{re},i,t}|.
$$

4등급 여부의 불일치율은 두 제시의 $\mathbb{1}(Y=4)$가 다른 비율로 계산한다. 기존 판독–재판독 차이와 재판독 내 최초·반복 제시 차이를 같은 쌍 구성으로 비교한다. 공통 내부 기준은 전체 324쌍, 코호트별 비교는 249쌍·75쌍으로 명시한다.

AI≤3·기존 판독 4·재판독 3인 영상의 다른 7장 구성에서 등급 유지 여부를 별도로 제시한다. 이 결과는 7장 구성 사이의 판단 일관성으로 해석하고, 원판독 전체 시퀀스와 7장 구간의 제공 범위는 별도 조건으로 기술한다.

## 9. 고정 AI 평가

2차 코호트 300장의 저장된 AI 예측 $A_i$를 고정하고, 참조 $Y$에 $Y_2$와 $Y_{\mathrm{re}}$를 각각 대입한다.

$$
\mathrm{ACC}(Y)=\frac1n\sum_i\mathbb{1}(A_i=Y_i),\qquad
\mathrm{MAE}(Y)=\frac1n\sum_i|A_i-Y_i|,
$$

$$
p_{\mathrm{low}}(Y)=\frac1n\sum_i\mathbb{1}(A_i<Y_i),\quad
p_{\mathrm{high}}(Y)=\frac1n\sum_i\mathbb{1}(A_i>Y_i).
$$

일치율·MAE 차이는 재판독 기준 값−기존 판독 기준 값으로 정의한다. 일치율 차이 양수와 MAE 차이 음수는 재판독 기준에서 같은 AI 예측이 더 가까운 것으로 평가됨을 뜻한다.

## 10. 통계와 타당성 평가

코호트별 환자 군집 bootstrap 20,000회로 양측 95% 구간과 판정용 단측 95% 한계를 계산한다. 선택된 환자의 모든 영상과 필요한 반복쌍을 함께 추출한다. T·U와 경계 대비는 같은 추출을 사용하고, B·C는 같은 추출에서 함께 계산한다. 경계별 AI 비교도 해당 분석 안에서 같은 추출을 공유한다. 조건부 분모가 양수인 반복으로 구간을 계산하고 유효 반복 수를 기록한다.

| 평가 대상 | 설계·분석 근거 | 해석 범위 |
|---|---|---|
| 표적 위치 | Phase 1 ROI×경계의 두 조건 | 의심 위치에서 실제 변화가 나타나는지 평가한다 |
| 코호트 비교 | 같은 7장·blind test·동일 판독 기준 | 공통 조건의 재판독 변화를 비교한다 |
| 표집 | 포함확률과 기존 등급별 분모 | 선정 영상의 경계별 변화를 추정한다 |
| 방향 | T·U·코호트 대비·경계 선택성 | 상대적 차이가 어느 코호트에서 나타나는지 평가한다 |
| AI와의 관계 | 같은 영상의 AI·기존 판독·재판독 연결 | 변화의 구성을 평가한다 |
| 현재 판단 일관성 | Hidden duplicate와 환자 군집 분석 | 재판독 내 판단 변동을 평가한다 |
| AI 평가 영향 | 같은 300장·같은 AI 예측 | 참조 라벨에 따른 평가 변화를 확인한다 |

현재 결과는 가설 1b·2b 방향과 연결되며, 재판독은 공통 비교 기준으로 사용한다. 2차 코호트의 결과는 판독 세션·조건 사이의 기준 불안정성으로 해석한다. AI 사용 경험과 시점 사이 기준 변화는 결합된 조건으로 기술하고, 전체 시퀀스와 7장 맥락 차이는 별도로 제시한다. 변경된 등급의 외부 지지는 Phase 3에서 평가한다.

관련 문서는 [readme.md](readme.md), [phase1_plan.md](phase1_plan.md), [phase3_plan.md](phase3_plan.md)로 연결한다.

## 11. 코드 기준 재현 절차

### 11.1 입력·식별자·난수

| 항목 | 코드 기준 |
|---|---|
| 원본 자료 | `CXR/unified_labels.csv` |
| 선정 코드 | `Experiment/Phase2/A_selection/a1_reread_selection.ipynb` |
| 선정 난수 | 전수 구간 구성 42, 균형 표집 43, hidden duplicate 44, 제시 순서 45 |
| 선정 설정 | 길이 7, 원본 제시 예산 1,050회, 균형 추출 1,000회, 최소 제시 간격 5 |
| 내부 연결표 | `Result/Phase2/A_selection/a1_reread_master.csv` |
| 원본 식별자 | uid=영상, pid=환자 |
| 제시 식별자 | uid2=각 제시, ms_id=구간, seq2=구간 내 위치, read_order=전체 순서 |
| 반환 입력 | `--returns`에 지정한 폴더의 `P2A_M*.npz` |
| 과거 AI 입력 | `--historical-root` 아래 `Dataset`과 `results/Jung Soo Kim` |
| c3·c5·c6 | bootstrap 20,000회, seed 20261012 |
| c4 | bootstrap 20,000회, seed 20261014 |
| c7 | 실제 제시·원본 시퀀스의 기술 집계 |

과거 AI 원본 경로는 현재 c5 관측 행의 `source_npz`에 기록한다. 현재 저장된 예는 `D:\InhaUH_CXR\2026.05 CXRs\results\Jung Soo Kim\...` 형식이다. 반환 폴더는 실제 반환 NPZ를 보관한 폴더를 지정한다.

### 11.2 선정과 제시 파일 생성

1. 저장소 루트에서 선정 노트북의 코드 셀을 위에서 아래로 실행한다.
2. `Result/Phase2/A_selection/`의 `a1_cohort_summary.csv`, `a1_patient_image_counts.csv`, `a1_patient_image_count_summary.csv`, `a1_roi_grade_distribution.csv`, `a1_rb_grade_distribution.csv`, `a1_eligibility_summary.csv`, `a1_eligibility_overlap.csv`, `a1_reread_master.csv`, `a1_lock_summary.csv`를 확인한다.
3. 다음 명령으로 판독용 NPZ를 생성한다.

```powershell
python Experiment/Phase2/B_export/b1_make_npz.py
```

출력은 `Result/Phase2/B_export/npz_sequences/P2A_M001.npz`부터 `P2A_M165.npz`까지로 구성한다. 각 파일은 길이 7, 영상 배열 `(7,1024,1024)`, uint8 단일 채널로 생성한다. 2차 코호트는 원본 RAW_IMAGE, 1차 코호트는 image_original을 사용한다. DORGA 입력의 512×512와 판독 제시용 1024×1024를 구분한다.

판독용 NPZ는 `patient_id`, `user_id`, `timestamp`, `gallery`, `original_images`, `inference`, `inference_edit`, `inference_posthoc` 필드를 사용한다. 등급 입력 프레임의 초기값은 0으로 설정한다. 내부 연결표에는 기존 등급과 원본 식별자를 보존하고, 판독용 자료는 제시 식별자와 영상·입력 프레임으로 구성한다.

### 11.3 반환 판독 연결

`c1_read_results.py`는 `common.selection()`으로 선정 노트북을 메모리에서 실행하여 master와 포함확률을 복원한다. 반환값은 다음 순서로 연결한다.

1. 파일명에서 `P2A_M숫자`를 추출하여 ms_id로 연결한다.
2. 영상 식별자는 `image_ids` 또는 `gallery`, 등급은 `labels` 또는 `inference_edit`, 저장 시각은 `timestamp`에서 읽는다.
3. 7개 고유 제시 식별자, 예상 구간의 식별자 집합, 등급 배열 `(7,4)`, 유한한 정수 0–4를 확인한다.
4. 같은 구간의 유효 저장본 중 `(timestamp, 파일명)` 순서가 가장 큰 저장본을 선택한다.
5. 각 반환 행을 uid2로 master에 일대일 연결하고 uid로 포함확률을 연결한다.
6. `record_type=presentation`과 `record_type=file_audit`를 한 CSV에 저장한다. 모든 등급이 0인 유효 파일도 `all_zero`로 기록하여 처리 이력을 남긴다.

### 11.4 실행 순서

PowerShell에서 실제 반환 폴더를 입력하고 실행한다. 현재 원자료 위치에 따라 과거 자료 루트를 지정한다.

```powershell
Set-Location D:\QC_Drift
$phase2Returns = Read-Host 'P2A_M 반환 NPZ 폴더의 절대 경로'
$phase2Historical = Read-Host 'Dataset 및 results 폴더를 포함하는 과거 AI 자료 루트'
python Experiment/Phase2/C_analysis/c1_read_results.py --returns "$phase2Returns" --unified-labels "D:\QC_Drift\CXR\unified_labels.csv"
python Experiment/Phase2/C_analysis/c2_relative_difference.py
python Experiment/Phase2/C_analysis/c3_grade_boundary.py --roi RB
python Experiment/Phase2/C_analysis/c4_repeat_variability.py
python Experiment/Phase2/C_analysis/c5_ai_linkage.py --historical-root "$phase2Historical" --roi RB
python Experiment/Phase2/C_analysis/c6_three_hypotheses.py --roi RB
python Experiment/Phase2/C_analysis/c7_sequence_context.py --roi RB
```

c2는 Phase 1의 a4_cross·b1_summary 결과를 읽는다. c3·c4는 c1을 사용하고, c5는 c1과 과거 자료를 사용한다. c6·c7은 c5 관측 행을 추가로 사용한다. c7은 `source_npz`에 저장된 원본 파일을 열어 전체 시퀀스 길이를 확인한다.

### 11.5 산출물과 분석 대응

출력 루트는 `Result/Phase2/C_analysis`로 사용한다.

| 파일 | 분석 |
|---|---|
| c1_read_results.csv | 제시별 기존·재판독 연결과 반환 파일 검증 |
| c2_relative_difference.csv | Phase 1 상대적 기준 차이 연결 |
| c3_grade_boundary.csv | 세 분석 집합, T·U·코호트 대비·경계 대비, H1a·H1b |
| c4_repeat_variability.csv | 전체 324쌍 공통 기준과 코호트별 비교 |
| c5_ai_linkage.csv | AI 연결·평가 변화·경계별 판단 변화·원본 NPZ 출처 |
| c6_three_hypotheses.csv | B·C·C−B, H2a·H2b, 고정 AI 평가 |
| c7_sequence_context.csv | 7장 맥락과 반복 판단 유지·전체 시퀀스 길이 |

`common.populations()`의 주 분석은 `read_type=first_read`이면서 `pi_uid`가 있는 행으로 정의한다. 고유 831장은 first_read 전체, 전체 제시 1,155회는 presentation 전체로 정의한다. `record_type` 필터를 먼저 적용한다.

AI 연결은 PNG 해시 후보를 구한 뒤 `result.txt`의 기존 등급·AI 예측과 과거 NPZ를 대조한다. 과거 inference의 열을 `[0,2,1,3]`으로 재배열하여 [RT,LT,RB,LB]로 맞춘다. 한 환자 시퀀스에 대응하는 원본 NPZ를 하나로 확정하고 각 영상의 인덱스를 저장한다.

### 11.6 완료 확인

- presentation 1,155행, uid2 고유성, first_read 831장, 주 분석 800장과 코호트별 500·300장을 확인한다.
- 각 ms_id는 7행으로 확인하고 전체 구간 수는 165개로 확인한다.
- c3의 H1a·H1b는 각각 세 성분의 단측 조건과 연결한다. 표기의 Δ_condition은 코드의 delta_year, 두 경계 대비는 delta_cutpoint_2024·2026에 대응한다.
- c6의 H2a·H2b는 같은 C_minus_B의 음·양 방향으로 확인한다.
- c5는 관측 300장과 가중치 1을 확인한다. c4는 287개 영상·324쌍을 확인한다.
- c3·c5·c6의 신뢰구간은 `common.interval()`의 2.5·5·95·97.5 백분위를 사용한다. c4는 2.5·97.5 백분위를 사용한다.
