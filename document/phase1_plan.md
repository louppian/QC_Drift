# Phase 1 계획서: 판독 기준 차이의 의심 위치 탐지

## 1. 목적과 연구 흐름

두 코호트에서 판독 기준 차이가 의심되는 ROI와 등급 경계를 탐지한다. DORGA의 양방향 교차 학습으로 ROI 수준의 상대적 기준 차이를 평가하고, 영상 특징의 경계별 분리도 차이를 결합하여 Phase 2의 표적 재판독 위치를 선정한다.

연구 흐름은 Phase 1의 의심 위치 탐지 → Phase 2의 blind test 재판독 → Phase 3의 독립 전문의 판독과 고정 AI 평가로 구성한다. 본 계획서는 readme.md에 통합한 기존 설계와 결과를 기준으로 각 분석의 정의와 타당성 평가 근거를 정리한다.

## 2. 자료와 표기

| 구분 | 영상·환자 | 기존 판독 기간 | 기존 판독 조건 |
|---|---|---|---|
| 1차 코호트 | 718장·68명 | 2021-04-07–2023-12-13 | AI 비보조 |
| 2차 코호트 | 587장·46명 | 2026-04-16–2026-05-28 | AI 보조 |

- ROI는 RT·LT·RB·LB로 정의하고 등급은 0–4로 정의한다.
- 코호트 식별자는 $y\in\{1,2\}$, 기존 판독 등급은 $Y_y$, 재판독 등급은 $Y_{\mathrm{re}}$로 표기한다.
- $\widehat Y_y$는 코호트 $y$로 학습한 DORGA의 예측으로 정의한다.
- 저장 자료의 2024·2026은 각각 1차·2차 코호트 식별자에 대응시킨다.
- 2차 코호트는 독립 시퀀스 45명·576장과 완전동일 분류 시퀀스 1명·11장으로 구성한다. 부분겹침·재측정·미라벨 자료는 별도 자료로 구분하고, 기존 재측정 자료는 판독 재현성 평가에 사용한다.

## 3. 구조·분포 확인

파일–라벨 연결, 영상 식별자, 환자 식별자, ROI 순서와 환자 단위 학습·검증 분할을 확인한다. 코호트별 환자 수·영상 수·환자당 영상 수·ROI별 등급 분포를 제시하여 상대적 기준 차이를 해석할 자료 구성을 명시한다.

| 평가 내용 | 확인 자료 | 타당성에 대한 역할 |
|---|---|---|
| 파일과 라벨 연결 | 식별자·영상 해시·ROI 순서 | 같은 영상을 기준으로 예측과 판독을 연결한다 |
| 환자 단위 분할 | 학습·검증 환자 목록 | 같은 환자 영상의 군집 구조를 보존한다 |
| 코호트 구성 | 등급 분포·영상 수·시퀀스 길이 | 자료 구성 차이와 판독 기준 차이를 구분해 해석한다 |

## 4. DORGA와 양방향 교차 학습

- 영상과 폐 마스크에 같은 affine 변환을 적용하여 512×512로 정렬한다. 평균 0.56·표준편차 0.17로 정규화한다.
- 폐 마스크를 상하로 나누어 네 ROI를 구성하고, 폐 성분이 두 개 미만이면 고정 사분면을 사용한다.
- DORGA는 ViT-Base/16, ROI 마스크 풀링, 순서형 각도 분류, 영역 간 그래프 어텐션으로 구성한다. MRM 사전학습 가중치를 사용하고 앞 여섯 블록을 동결한다.
- AdamW의 백본·헤드 학습률은 각각 $10^{-5}$, $10^{-4}$, weight decay는 각각 $5\times10^{-5}$, $5\times10^{-4}$로 설정한다. 배치 크기는 32, 최대 학습은 50에폭으로 설정한다. 코사인 스케줄을 적용하고 검증 MAE의 최저값 갱신 간격이 10에폭에 도달하면 종료한다.
- 학습 코호트 안에서 환자 단위 8:2 학습·검증 분할로 DORGA를 선택하고 반대 코호트 전체를 평가한다. 방향별 다섯 split의 결과를 집계한다.
- In-domain 분석은 등급분포를 정합한 각 코호트 46명에서 환자 단위 5-fold와 세 초기화 seed를 사용한다.
- 최종 test는 검증 MAE가 가장 낮았던 체크포인트를 다시 불러와 수행한다.

## 5. 방향반전 모수와 해석 조건

편향을 예측 등급−해당 코호트 라벨의 평균으로 정의한다. ROI 아래첨자는 간결성을 위해 생략한다.

$$
\mathrm{fwd}=E_2[\widehat Y_1-Y_2],\qquad
\mathrm{rev}=E_1[\widehat Y_2-Y_1].
$$

$$
\delta_{\mathrm{obs}}=\frac{\mathrm{rev}-\mathrm{fwd}}{2},\qquad
\gamma=\frac{\mathrm{rev}+\mathrm{fwd}}{2}.
$$

반차는 방향에 따라 반전되는 성분으로, 반합은 두 방향에 공통된 평균 편향으로 해석한다. 양의 반차는 2차 코호트 라벨이 상대적으로 높은 방향의 신호로 해석한다.

잠재 중증도 $Z$, 코호트별 판독 기준 오프셋 $b_y$, 잡음 $\eta_y$, 경계 $\tau_k$로 다음 관계를 표현한다.

$$
Y_y=\sum_{k=1}^{4}\mathbb{1}[Z+b_y+\eta_y>\tau_k].
$$

잠재 척도에서 방향별 DORGA 오차를 $\gamma_f,\gamma_r$로 허용하면 다음 반차를 얻는다.

$$
\delta_{\mathrm{latent}}=(b_2-b_1)+\frac{\gamma_r-\gamma_f}{2}.
$$

관측 등급에서 보고하는 $\delta_{\mathrm{obs}}$는 등급 단위로 해석한다. 잠재 척도 오프셋과 관측 등급 변화 사이의 관계에는 경계 주변 영상 구성이 반영된다. DORGA의 판독 기준 학습, 방향별 일반화 오차, 코호트 구성에 관한 조건을 함께 제시한다.

### 5.1 방향 비대칭 보정

각 코호트의 in-domain 평균 편향을 $\gamma_1,\gamma_2$로 두고 다음과 같이 정의한다.

$$
\Delta\gamma=\gamma_1-\gamma_2,\qquad
\delta_{\mathrm{corr}}=\delta_{\mathrm{obs}}+\frac{\Delta\gamma}{2}.
$$

In-domain 편향 차이는 교차 방향 오차 차이에 대한 대리 지표로 사용한다. 정합 전·후 보정값을 비교하여 방향 비대칭에 대한 민감도를 평가한다. 보정 후 값과 신뢰구간으로 ROI 수준의 의심 위치를 평가한다.

## 6. 영상 특징의 경계별 분리도와 표적 선정

평균·중앙값·엔트로피·균일도·GLRLM SRE·GLSZM SAE의 여섯 특징을 사용한다. 각 ROI $r$, 인접 경계 $k(k+1)$, 특징 $j$에 대해 다음과 같이 정의한다.

$$
\mathrm{AUC}^{*}_{y,r,k,j}
=\max(\mathrm{AUC}_{y,r,k,j},1-\mathrm{AUC}_{y,r,k,j}),
$$

$$
\Delta\mathrm{AUC}_{r,k}
=\max_j\mathrm{AUC}^{*}_{2,r,k,j}
-\max_j\mathrm{AUC}^{*}_{1,r,k,j}.
$$

경계는 0·1, 1·2, 2·3, 3·4를 모두 평가한다. 코호트별 환자 군집 bootstrap 20,000회에서 최대 특징을 다시 선택하고, 같은 코호트의 ROI와 경계에는 같은 환자 추출을 사용한다.

다음 두 조건을 함께 만족하는 ROI×경계를 표적 재판독 위치로 선정한다.

$$
0\notin CI_{95\%}(\delta_{\mathrm{corr},r}),\qquad
0\notin CI_{95\%}(\Delta\mathrm{AUC}_{r,k}).
$$

여러 ROI×경계에서 후보를 좁히고 후속 재판독으로 확인하는 목적에 맞춰 개별 신뢰구간을 선정 기준으로 사용한다. 선정의 타당성은 Phase 2에서 같은 위치의 실제 판독 변화와 연결하여 평가한다.

## 7. 대조 실험과 재현성

### 7.1 양성대조

1차 코호트를 등급분포가 정합된 두 부분으로 나누고 한쪽 라벨에 $\beta\in\{0,0.25,0.5,1.0\}$을 주입한다. 분수 오프셋은 확률적 반올림으로 구현하고 등급 범위를 0–4로 제한한다. 양방향 재학습과 세 초기화 seed 평균으로 다음 복원곡선을 평가한다.

$$
\widehat\delta(\beta)=a+s\beta.
$$

기울기 $s$가 1에 가까운 정도와 절편 $a$가 0에 가까운 정도를 통해 주입한 라벨 차이에 대한 진단값의 반응을 평가한다.

### 7.2 음성대조

라벨 오프셋을 0으로 고정하고 한쪽 학습량을 1.0·0.5·0.25로 변경한다. 각 조건의 잔여 방향반전 값으로 시험한 학습량 비대칭의 영향을 평가한다.

### 7.3 기존 판독 재현성

기존 재측정 자료의 일치율·MAE·가중 κ를 함께 제시한다. 이 자료는 판독 변동의 보조 근거로 사용하고, Phase 2의 hidden duplicate 분석과 자료 출처를 구분한다.

## 8. 불확실성과 평가 범위

Phase 1 보정 신뢰구간은 현재 산출 코드의 저장 예측과 환자 bootstrap 5,000회를 기준으로 기술한다. 현재 구현은 방향반전 분포와 in-domain 차이 분포를 별도 추출한 뒤 결합하고 보고 점추정치에 중심을 맞춘다. ROI 벡터는 각 추출 안에서 함께 재표집한다. 이 방식의 결합 구간과 공유 환자의 공동 재표집에 따른 구간을 구분하여 해석한다.

$$
\operatorname{Var}(\delta_{\mathrm{corr}})
=\operatorname{Var}(\delta_{\mathrm{obs}})
+\frac14\operatorname{Var}(\Delta\gamma)
+\operatorname{Cov}(\delta_{\mathrm{obs}},\Delta\gamma).
$$

위 식으로 보정값의 불확실성에 기여하는 항을 명시한다. 현재 구간의 해석 범위는 저장 예측과 현행 결합 절차에 둔다. 영상 특징의 기존 순열 p값과 환자 bootstrap ΔAUC 구간은 분석 단위와 목적을 구분하고, 표적 선정은 위 두 신뢰구간 조건에 따른다.

## 9. 현재 근거와 다음 단계

| 평가 내용 | 현재 확인한 근거 | 다음 단계와의 연결 |
|---|---|---|
| 상대적 기준 차이 | RB 보정값 +0.198〔0.066, 0.324〕, LT +0.194〔0.069, 0.316〕 | ROI 후보를 정한다 |
| 경계별 표적 선정 | RB 3·4 ΔAUC +0.215〔0.056, 0.292〕 | 두 조건을 함께 만족하는 RB 3·4를 선정한다 |
| 주입량 반응 | 양성대조 기울기 0.941 | 진단값의 라벨 차이 반응을 평가한다 |
| 학습량 영향 | 음성대조 잔여 값 −0.009–+0.035 | 시험한 비대칭 범위에서 진단값의 변화를 평가한다 |
| 실제 판단 변화 | Phase 2의 T·U와 경계 선택성 | 상대적 차이가 어느 코호트의 변화로 나타나는지 확인한다 |

Phase 1의 주장은 상대적 기준 차이의 진단과 의심 위치 선정에 둔다. 실제 판단 변화의 방향은 Phase 2, 변경된 등급의 외부 지지는 Phase 3에서 평가한다.

관련 문서는 [readme.md](readme.md), [phase2_plan.md](phase2_plan.md), [phase3_plan.md](phase3_plan.md)로 연결한다.

## 10. 코드 기준 재현 절차

### 10.1 실행 기준과 입력

작업 디렉터리는 `D:\QC_Drift`로 설정한다. 현재 a4–a8 실행 경로는 저장된 예측을 읽어 집계하는 경로로 사용한다. 학습 설계와 저장 예측의 집계 재현을 구분한다. 파일명·입력 경로·ROI 순서를 다음과 같이 고정한다.

| 입력 | 경로·형식 | 사용하는 코드 |
|---|---|---|
| 분석 라벨 | `CXR/Merged/labels.csv`; uid, patient_id, RT, LT, RB, LB | a1_structure·a2_label_image·core |
| 정렬 영상·마스크 | `CXR/Merged/images_normalize`, `CXR/Merged/masks` | core·a2_label_image |
| 기존 재측정·판독 기록 | `CXR/2026 CXR` 아래 `4_재측정`, `1_독립`, `2_완전동일`의 result*.txt | a3_reproducibility |
| 교차 예측 | `checkpoint/E1/dorga/{24to26,26to24}_split{k}/test_preds.npz`; k=1,…,5 | a4_cross·b1_summary |
| 정합 in-domain 예측 | `checkpoint/E2/dorga/matched_{year}_fold{k}_s{seed}/test_preds.npz` | a5_indomain_matched |
| 양성대조 예측 | `checkpoint/E3/E3_2024_beta{beta}_{fwd,rev}_s{seed}/test_preds.npz` | a6_positive_control |
| 음성대조 예측 | `checkpoint/E4/E4_2024_frac{frac}_{fwd,rev}_s{seed}/test_preds.npz` | a7_negative_control |
| 정합 전 in-domain 예측 | `checkpoint/AppendixB/dorga/raw_{year}_fold{k}_s{seed}/test_preds.npz` | a8_indomain_raw |

`year`는 2024·2026, in-domain `k`는 0–4, 초기화 seed는 42·1·2, beta는 0.0·0.25·0.5·1.0, frac은 1.0·0.5·0.25로 고정한다. NPZ의 `preds`, `labels`, `patients`를 읽고 ROI 순서는 [RT, LT, RB, LB]로 맞춘다.

2026-10-21 작업 폴더 점검에서 `CXR/Merged/labels.csv`와 `checkpoint/E1/dorga` 입력 경로는 자료 확보 대상으로 확인한다. 기존 결과 CSV는 결과 확인에 사용하고, 위 입력 파일을 갖춘 환경에서 원자료부터 재집계한다.

### 10.2 실행 순서와 산출물

아래 명령은 저장소 루트에서 순서대로 실행한다. 각 단계의 산출물은 같은 이름의 CSV로 연결한다.

```powershell
Set-Location D:\QC_Drift
python Experiment/Phase1/A_analysis/a1_structure.py
python Experiment/Phase1/A_analysis/a2_label_image.py
python Experiment/Phase1/A_analysis/a3_reproducibility.py --cxr_root "D:\QC_Drift\CXR\2026 CXR"
python Experiment/Phase1/A_analysis/a4_cross.py
python Experiment/Phase1/A_analysis/a5_indomain_matched.py
python Experiment/Phase1/A_analysis/a6_positive_control.py
python Experiment/Phase1/A_analysis/a7_negative_control.py
python Experiment/Phase1/A_analysis/a8_indomain_raw.py
python Experiment/Phase1/B_summary/b1_summary.py
python Experiment/Phase1/B_summary/b3_roi_boundary_priority.py
```

- a1·a3·a4–a8은 `Result/Phase1/A_analysis/`에 해당 스크립트 이름의 CSV를 저장한다.
- a2는 `a2_label_image_features.csv`, `a2_label_image_auc.csv`를 저장한다. `REBUILD=True`, `N_PERM=1500`, `SEED=0`, `BIN_WIDTH=25.0`, `INTENSITY_SCALE=1.0`을 현재 코드값으로 사용한다.
- b1은 `Result/Phase1/B_summary/b1_summary.csv`를 생성한다.
- b3는 b1과 a2 특징 파일을 읽고 `b3_roi_boundary_priority.csv`와 같은 이름의 Markdown 표를 생성한다.
- `common.expected_arms()`에 정의된 모든 예측 파일을 준비한다. 현재 a4–a8은 `aggregate_stage()`를 통해 이 파일들을 집계한다.

### 10.3 집계·난수 설정

- 교차 점추정은 저장된 다섯 split의 결과를 집계한다. In-domain 편향은 환자별 영상 오차를 평균하고, 같은 환자의 실행별 평균을 모은 뒤 환자 평균으로 계산한다.
- b1의 방향반전 bootstrap은 역방향 seed 2, 정방향 seed 1로 각각 5,000회 추출한다. 정합 in-domain은 1차·2차 코호트에 seed 3·4, 정합 전은 seed 5·6을 사용한다.
- b1의 보고 구간은 bootstrap 분포의 2.5·97.5 백분위에서 bootstrap 평균을 빼고 보고 점추정치를 더하여 중심을 맞춘다.

$$
CI_{\mathrm{reported}}=
[\widehat\theta+Q_{0.025}(\theta^*)-\overline{\theta^*},
 \widehat\theta+Q_{0.975}(\theta^*)-\overline{\theta^*}].
$$

- b3는 seed 20261012, 20,000회, 코호트별 환자 multinomial 추출을 사용한다. ROI와 경계에 같은 환자 추출을 적용한다.
- a6·a7의 분해는 초기화 seed 42·1·2별 환자 평균 편향을 사용하고 세 seed의 추정값을 평균한다.

### 10.4 완료 확인

1. 코호트 영상·환자 수를 718장·68명과 587장·46명으로 확인한다.
2. b1의 RB 보정값과 b3의 ROI 보정값이 같음을 확인한다.
3. b3의 `selected`는 `roi_ci_excludes_zero`와 `boundary_ci_excludes_zero`의 논리곱으로 확인한다.
4. RB 3·4의 선택과 Phase 2 표적 정의를 연결한다.
5. 입력 파일과 실행 환경을 함께 보존하여 저장 예측 집계와 학습 실행의 재현 범위를 기록한다.
