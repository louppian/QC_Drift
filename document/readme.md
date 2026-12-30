# 연구 통합 문서

연구 흐름: Phase 1의 의심 위치 탐지 → Phase 2의 blind test 재판독 → 진단 결과의 확인·수정 → 고정된 AI 예측의 평가 변화.

초록은 결론 정리 후 작성한다. 독립 전문의 판독은 예정된 외부 검증이다.

## 단계별 계획서

- [phase1_plan.md](phase1_plan.md): DORGA 방향반전·ROI×경계 선정·대조 실험의 수식과 타당성 평가를 정리한다.
- [phase2_plan.md](phase2_plan.md): 기존 mini-sequence 설계·가설 1a·1b와 2a·2b·고정 AI 평가를 정리한다.
- [phase3_plan.md](phase3_plan.md): 독립 전문의의 동일 7장 판독으로 변경된 등급의 외부 지지와 기존 판독·재판독·AI의 일치 정도를 평가한다.

## 1. Introduction


### 1.1 동일 판독자 라벨의 기준 일관성 문제

> 동일 판독자가 같은 판독 기준으로 부여한 라벨도 판독 세션과 조건에 따라 등급 경계의 적용이 달라질 수 있으며, 이는 AI 평가에 영향을 줄 수 있다.

### 1.2 기준 차이가 의심되는 위치를 먼저 찾아야 하는 이유

> 코호트의 등급 차이에는 환자 구성과 영상 조건이 함께 반영되므로, 평균 등급이나 DORGA 성능 비교만으로 판독 기준 차이와 재판독 위치를 특정하기 어렵다.

### 1.3 연구 목적

> 본 연구는 두 코호트에서 판독 기준 차이가 의심되는 ROI와 경계를 탐지하고, 표적 blind test 재판독으로 변화 방향을 확인한 뒤, 이러한 라벨 차이가 동일 AI의 평가에 미치는 영향을 분석한다.

## 2. Methods

### 연구 설계와 분석 대상


- 1차 코호트 718장·68명, 2차 코호트 587장·46명.
- 동일 판독자와 판독 기준, 코호트별 기존 판독의 AI 사용 조건.
- Phase 2 주 분석: 사전 선정한 최초 제시 800장.
- 고유 영상 831장, 전체 제시 1,155회, 재판독의 반복 제시 분석의 구분.
- DORGA와 당시 실제 제시된 AI 예측의 구분.

- 1차 코호트 판독 기간: 2021년 4월 7일–2023년 12월 13일.
- 2차 코호트 판독 기간: 2026년 4월 16일–2026년 5월 28일.
- 재판독 기간: 2026년 8월 18일–2026년 10월 12일.

기존 산출물의 2024·2026 표기는 각각 1차·2차 코호트에 대응한다. 문서에서는 1·2를 코호트 식별자로, re를 재판독으로 사용한다. 기존 delta_year는 Δ_condition에 대응하며 계산 정의는 같다.

> Phase 1은 상대적 기준 차이와 재판독 위치를 탐지하고, Phase 2는 선정 영상을 공통 조건에서 재평가하도록 구성하였다.

| 구분 | 영상 수 | 환자 수 | 판독 기간 | AI 사용 조건 |
|---|---:|---:|---|---|
| 1차 코호트 | 718장 | 68명 | 2021년 4월 7일–2023년 12월 13일 | AI 비보조 |
| 2차 코호트 | 587장 | 46명 | 2026년 4월 16일–2026년 5월 28일 | AI 보조 |
| 재판독 주 분석: 1차 코호트 | 500장 | 61명 | 2026년 8월 18일–10월 12일 | AI 예측 비노출 |
| 재판독 주 분석: 2차 코호트 | 300장 | 33명 | 2026년 8월 18일–10월 12일 | AI 예측 비노출 |

### 2.1 분석 흐름과 표기

> Phase 1에서 판독 기준 차이가 의심되는 위치를 탐지하고, Phase 2에서 blind test 재판독의 변화 방향을 평가한 뒤, 당시 AI와의 관계 및 고정 AI 예측의 평가 변화를 연결한다.

- $Y_1,Y_2$: 각각 1차·2차 코호트의 기존 판독 등급. 일반식에서는 $Y_y$, $y\in\{1,2\}$로 표시한다.
- $Y_{\mathrm{re}}$: blind test 재판독 등급.
- $\mathrm{AI}$: 원판독 당시 저장된 AI 예측 등급.
- $y\in\{1,2\}$: 코호트 식별자.
- $r$: ROI.
- $k(k+1)$: 인접 등급 $k$와 $k+1$의 경계.
- $\Delta_{y,r,k(k+1)}$: 해당 코호트·ROI·경계의 방향성 이동.
- $T,U,\Delta_{\mathrm{condition}},\Delta_{\mathrm{cutpoint}}$: Phase 2의 기존 모수 표기를 유지한다.
- $B,C$: AI 직접 비교에서 정의한 두 변화 경로의 비율이다. 이 문서에서는 B·C를 다른 경계 통과율의 약자로 재사용하지 않는다.

주 분석은 사전에 선정한 영상의 최초 제시를 사용한다. 판독된 mini-sequence 안의 각 영상은 해당 ROI의 기존 등급에 따라 조건부 분모에 포함된다. 주 분석의 경계 추정에는 영상 포함확률의 역수를 적용하며, 반복 제시는 현재 판독의 반복 일관성을 평가하는 별도 분석으로 구분한다.

#### 판독 기간

- 1차 코호트 판독 기간: 2021년 4월 7일–2023년 12월 13일.
- 2차 코호트 판독 기간: 2026년 4월 16일–2026년 5월 28일.
- 재판독 기간: 2026년 8월 18일–2026년 10월 12일.

기존 산출물의 2024·2026 표기는 각각 1차·2차 코호트에 대응한다. 문서에서는 1·2를 코호트 식별자로, re를 재판독으로 사용한다. 기존 delta_year는 Δ_condition에 대응하며 계산 정의는 같다.

### 2.2 Phase 1: 의심 위치 탐지

#### 2.2.1 방향반전 모수

- 정방향 fwd: 1차 코호트 학습·2차 코호트 평가의 평균 예측 편향.
- 역방향 rev: 2차 코호트 학습·1차 코호트 평가의 평균 예측 편향.
- 편향은 예측 등급−해당 코호트 라벨로 정의한다.

$$
\mathrm{fwd}
=E_{2}[\widehat Y_{1}-Y_{2}],
\qquad
\mathrm{rev}
=E_{1}[\widehat Y_{2}-Y_{1}].
$$

$$
\delta_{\mathrm{obs}}
=\frac{\mathrm{rev}-\mathrm{fwd}}{2},
\qquad
\gamma
=\frac{\mathrm{rev}+\mathrm{fwd}}{2}.
$$

$$
\Delta\gamma=\gamma_{1}-\gamma_{2},
\qquad
\delta_{\mathrm{corr}}
=\delta_{\mathrm{obs}}+\frac{\Delta\gamma}{2}.
$$

$\gamma_{1},\gamma_{2}$는 각 코호트의 in-domain 평균 편향이다. $\Delta\gamma$를 이용한 보정은 방향 비대칭의 민감도를 평가한다.

- $\delta_{\mathrm{corr}}>0$: 2차 코호트 라벨이 상대적으로 높게 부여되는 방향의 신호.
- $\delta_{\mathrm{corr}}<0$: 반대 방향의 신호.
- 신뢰구간이 0을 포함: 해당 구간으로 방향을 구분하기 어려움.

이 해석은 DORGA가 각 코호트의 판독 기준을 충분히 학습하고, 방향별 일반화 오차와 코호트 구성의 영향을 고려한다는 조건에 따른다. Phase 1의 상대적 방향은 어느 코호트의 라벨이 재판독에서 바뀔지를 단독으로 결정하지 않는다.

#### 2.2.2 ROI×경계 선정

각 특징의 방향무관 분리도와 코호트 간 차이는 다음과 같다.

$$
\mathrm{AUC}^{*}=\max(\mathrm{AUC},1-\mathrm{AUC}),
$$

$$
\Delta\mathrm{AUC}
=\max_{\text{특징}}\mathrm{AUC}^{*}_{2}
-\max_{\text{특징}}\mathrm{AUC}^{*}_{1}.
$$

선정 조건은 다음 두 항목을 함께 만족하는 것이다.

- ROI의 $\delta_{\mathrm{corr}}$ 양측 95% 신뢰구간이 0을 제외한다.
- 해당 ROI·경계의 $\Delta\mathrm{AUC}$ 양측 95% 신뢰구간이 0을 제외한다.

개별 구간은 후속 재판독 후보를 좁히기 위한 기준으로 사용한다. 이 단계의 해석은 기준 차이가 의심되는 위치의 선정이며, 실제 변화 방향은 가설 1a·1b에서 평가한다.

### 2.3 Phase 2: 경계별 방향성 이동

#### 2.3.1 경계 통과율과 분모

$$
\Delta_{y,r,k(k+1)}
=
P(Y_{\mathrm{re}}\ge k+1\mid Y_y=k,y,r)
-
P(Y_{\mathrm{re}}\le k\mid Y_y=k+1,y,r).
$$

- 첫 항: 기존 낮은 인접 등급 중 높은 쪽으로 바뀐 비율.
- 둘째 항: 기존 높은 인접 등급 중 낮은 쪽으로 바뀐 비율.
- 두 항은 서로 다른 기존 등급을 조건부 분모로 사용한다.
- $\Delta>0$: 높은 쪽 변경률이 더 큼.
- $\Delta<0$: 낮은 쪽 변경률이 더 큼.
- $\Delta=0$: 두 조건부 변경률이 같음. 개별 영상의 등급 유지 여부는 별도로 확인한다.

영상 $i$의 포함확률을 $\pi_i$, 가중치를 $w_i=1/\pi_i$로 두면, 코호트·ROI 안의 추정량은 다음과 같다.

$$
\widehat{\Delta}_{y,r,k(k+1)}
=
\frac{\sum_i w_i\mathbb{1}(Y_{y,i}=k)
                    \mathbb{1}(Y_{\mathrm{re},i}\ge k+1)}
     {\sum_i w_i\mathbb{1}(Y_{y,i}=k)}
-
\frac{\sum_i w_i\mathbb{1}(Y_{y,i}=k+1)
                    \mathbb{1}(Y_{\mathrm{re},i}\le k)}
     {\sum_i w_i\mathbb{1}(Y_{y,i}=k+1)}.
$$

각 합은 해당 코호트·ROI의 주 분석 영상에 대해 계산한다. 실제 분자·분모와 가중 추정값을 함께 보고한다.

#### 2.3.2 Δ의 구체적 정의: 1차 코호트에서 재판독으로

$$
\Delta_{1,RB,34}
=P(Y_{\mathrm{re},RB}\ge4\mid Y_{1,RB}=3)
-P(Y_{\mathrm{re},RB}\le3\mid Y_{1,RB}=4).
$$

- 첫 항의 분모: 1차 코호트에서 RB가 3등급인 영상. 사건은 같은 영상의 재판독 RB가 4등급인 경우이다.
- 둘째 항의 분모: 1차 코호트에서 RB가 4등급인 영상. 사건은 같은 영상의 재판독 RB가 3등급 이하인 경우이다.
- 아래첨자 1은 기존 판독의 코호트, RB는 ROI, 34는 3·4 경계이다. 도착 판독은 모든 Δ에서 re로 고정한다.
- 따라서 이 값은 1차 코호트의 기존 판독과 재판독 사이의 조건부 변경률 차이이다. 전체 영상의 평균 등급 차이와는 구분한다.

$$
\Delta_{2,RB,34}
=P(Y_{\mathrm{re},RB}\ge4\mid Y_{2,RB}=3)
-P(Y_{\mathrm{re},RB}\le3\mid Y_{2,RB}=4).
$$

위 두 식은 각각 1차·2차 코호트의 동일 영상에 연결된 재판독을 사용한다. re는 공통 재판독 조건을 뜻하며, 두 코호트가 같은 영상이라는 뜻은 아니다. 일반식에서는 ROI 아래첨자를 생략하고 r로 조건화한다.

#### 2.3.3 T·U와 선택성

$$
T=\Delta_{1,RB,34},
\qquad
U=\Delta_{2,RB,34}.
$$

$$
\Delta_{\mathrm{condition}}=T-U.
$$

$$
\Delta_{\mathrm{cutpoint},1}
=T-\Delta_{1,RB,23},
$$

$$
\Delta_{\mathrm{cutpoint},2}
=U-\Delta_{2,RB,23}.
$$

- 기존 계획의 $\Delta_{\mathrm{cutpoint}}$는 $\Delta_{\mathrm{cutpoint},1}$에 해당한다. 두 코호트를 함께 기술할 때 코호트 아래첨자로 구분한다.
- $\Delta_{\mathrm{condition}}$: 두 코호트에서 공통 재판독까지의 방향성 이동 차이.
- $\Delta_{\mathrm{cutpoint},y}$: 같은 코호트에서 3·4 경계와 2·3 경계의 방향성 이동 차이.
- 코호트 아래첨자는 1차 코호트와 2차 코호트를 구분한다.

### 2.4 가설 1: 상대적 기준 차이의 blind test 재판독 확인

> Phase 1에서 탐지한 상대적 기준 차이가 어느 코호트의 재판독 변화로 나타나는지를 가설 1a·1b로 구분한다.

#### 2.4.1 가설 1a: 1차 코호트 기존 고등급의 높은 쪽 변화

$$
H_{1a}:
\quad T>0,\qquad
\Delta_{\mathrm{condition}}>0,\qquad
\Delta_{\mathrm{cutpoint},1}>0.
$$

- $T>0$: 1차 코호트 RB 3·4 경계에서 높은 쪽 변경률이 더 크다.
- $\Delta_{\mathrm{condition}}>0$: 그 방향성 이동이 2차 코호트보다 크다.
- $\Delta_{\mathrm{cutpoint},1}>0$: 같은 1차 코호트의 2·3 경계보다 높은 쪽 방향성 이동이 크다.

세 조건을 모두 충족하면, 1차 코호트 기존 라벨이 공통 재판독에서 높은 쪽으로 바뀌는 양상이 코호트와 경계 비교에서도 구별된다고 해석한다.

#### 2.4.2 가설 1b: 2차 코호트 기존 고등급의 낮은 쪽 변화

$$
H_{1b}:
\quad U<0,\qquad
\Delta_{\mathrm{condition}}>0,\qquad
\Delta_{\mathrm{cutpoint},2}<0.
$$

- $U<0$: 2차 코호트 RB 3·4 경계에서 낮은 쪽 변경률이 더 크다.
- $\Delta_{\mathrm{condition}}>0$: 2차 코호트 방향성 이동이 1차 코호트보다 낮은 쪽에 있다.
- $\Delta_{\mathrm{cutpoint},2}<0$: 같은 2차 코호트의 2·3 경계보다 낮은 쪽 방향성 이동이 크다.

세 조건을 모두 충족하면, 2차 코호트 기존 고등급이 공통 재판독에서 낮은 쪽으로 바뀌는 양상이 코호트와 경계 비교에서도 구별된다고 해석한다. 해석의 초점은 원판독과 blind test 재판독 사이의 세션·조건별 기준 불안정성에 둔다.

#### 2.4.3 결과 조합에 따른 해석

- 1a만 충족: 1차 코호트의 높은 쪽 변화가 상대적 차이를 구체화한다.
- 1b만 충족: 2차 코호트의 낮은 쪽 변화가 상대적 차이를 구체화한다.
- 1a와 1b 모두 충족: 두 코호트가 각각 높은 쪽과 낮은 쪽으로 바뀌는 변화가 함께 관찰된다.
- 둘 다 미충족: 정의한 코호트·경계 선택성을 포함하는 공동 조건의 지지는 확보되지 않는다. 개별 통과율과 구간을 통해 어느 조건이 충족되지 않았는지 기술한다.
- $\Delta_{\mathrm{condition}}>0$만으로는 1a와 1b를 구분할 수 없으므로 T·U와 두 경계 선택성을 함께 제시한다.
- 공동 조건 미충족과 반대 방향의 근거는 구분한다. 점추정값의 부호와 구간을 각각 보고한다.

가설 1은 두 하위 방향의 공동 조건을 각각 평가하며, 별도의 상위 가설 통계량을 추가하지 않는다.

### 2.5 가설 2: 재판독 변화의 구성과 당시 AI의 관계

> 기존 고등급의 재판독 변화가 AI와 함께 높았던 판단과 AI보다 높았던 판단 중 어느 쪽에서 더 큰 비중을 차지하는지 평가한다.

#### 2.5.1 B·C와 공통 분모

아래 확률은 2차 코호트 RB를 대상으로 정의한다.

$$
B=P(\mathrm{AI}=4,\;Y_{\mathrm{re}}\le3
     \mid Y_2=4),
$$

$$
C=P(\mathrm{AI}\le3,\;Y_{\mathrm{re}}\le3
     \mid Y_2=4).
$$

$$
B+C=P(Y_{\mathrm{re}}\le3\mid Y_2=4).
$$

- B·C의 공통 분모는 기존 4등급 전체이다.
- B: AI와 원판독이 함께 4였고, 재판독에서 3 이하로 바뀐 경우.
- C: AI는 3 이하였으나 원판독이 4였고, 재판독에서 3 이하로 바뀐 경우.
- B·C는 두 변화 경로가 기존 4등급 전체에서 차지하는 구성 비중이다.

$$
\widehat B=
\frac{\sum_i w_i\mathbb{1}(Y_{2,i}=4)
\mathbb{1}(\mathrm{AI}_i=4)\mathbb{1}(Y_{\mathrm{re},i}\le3)}
{\sum_i w_i\mathbb{1}(Y_{2,i}=4)},
$$

$$
\widehat C=
\frac{\sum_i w_i\mathbb{1}(Y_{2,i}=4)
\mathbb{1}(\mathrm{AI}_i\le3)\mathbb{1}(Y_{\mathrm{re},i}\le3)}
{\sum_i w_i\mathbb{1}(Y_{2,i}=4)}.
$$

공통 분모의 B·C와 다음 조건부 변경률을 구분한다.

$$
P(Y_{\mathrm{re}}\le3\mid Y_2=4,\mathrm{AI}=4),
\qquad
P(Y_{\mathrm{re}}\le3\mid Y_2=4,\mathrm{AI}\le3).
$$

조건부 변경률은 각 AI 집단 안에서 얼마나 변경되는지를 나타내며, B·C의 크기에는 각 집단이 차지하는 비중도 반영된다.

#### 2.5.2 가설 2a·2b: 단일 대비의 경쟁적 방향

$$
H_{2a}:B>C
\quad\Longleftrightarrow\quad C-B<0,
$$

$$
H_{2b}:C>B
\quad\Longleftrightarrow\quad C-B>0.
$$

- 가설 2a: AI와 함께 높았던 판단의 재판독 변화가 우세하다.
- 가설 2b: AI보다 높게 부여했던 판단의 재판독 변화가 우세하다.
- 추정값과 신뢰구간은 $C-B$ 한 번으로 제시한다.

#### 2.5.3 방향에 따른 해석

- $C-B<0$ 방향이 지지되면: AI와 함께 높았던 판단의 변경이 더 큰 비중을 차지한다.
- $C-B>0$ 방향이 지지되면: AI보다 높게 부여했던 판단이 재판독에서 유지되지 않은 경우가 더 큰 비중을 차지한다.
- 어느 방향도 지지되지 않으면: 구간의 정밀도 안에서 우세 방향을 구분하기 어렵다.
- B·C의 비교는 당시 AI와 원판독·재판독의 등급 관계에 관한 관찰이다. 판독자가 특정 등급을 부여한 이유와 변경된 등급의 정확성은 별도의 질문이다.

### 2.6 경계별 분석으로 가설 2 구체화

각 경계에서 원판독이 AI보다 높은 쪽에 있던 영상의 AI 쪽 변경률은 다음과 같다.

$$
P(Y_{\mathrm{re}}\le k
\mid \mathrm{AI}\le k,\;Y_2\ge k+1).
$$

그 조건에서 기존 높은 쪽 유지율은 다음과 같다.

$$
P(Y_{\mathrm{re}}\ge k+1
\mid \mathrm{AI}\le k,\;Y_2\ge k+1).
$$

반대 방향의 AI 쪽 변경률은 다음과 같다.

$$
P(Y_{\mathrm{re}}\ge k+1
\mid \mathrm{AI}\ge k+1,\;Y_2\le k).
$$

- 변경률과 유지율은 같은 조건부 분모 안에서 계산한다.
- 같은 영상이 여러 경계에 포함될 수 있다.
- 경계 간 차이는 3·4 경계 변경률−비교 경계 변경률로 계산한다.
- 차이가 양수이면 3·4에서 AI 쪽 변경률이 더 크고, 음수이면 비교 경계에서 더 크다.
- 이 분석은 어떤 경계에서 기존 판단이 유지되는지를 설명한다. 경계의 같은 쪽 판단과 정확한 등급 일치는 구분한다.

### 2.7 고정 AI 예측의 평가 변화

> 동일 영상과 저장된 AI 출력을 유지하고 참조 라벨만 원판독에서 재판독으로 바꾸어 평가한다.

동일한 분석 영상 수를 $n$으로 두고, 아래 식의 $Y$에 $Y_2$와 $Y_{\mathrm{re}}$를 각각 대입한다.

$$
\mathrm{ACC}(Y)=\frac{1}{n}
\sum_{i=1}^{n}\mathbb{1}(\mathrm{AI}_i=Y_i),
\qquad
\mathrm{MAE}(Y)=\frac{1}{n}
\sum_{i=1}^{n}|\mathrm{AI}_i-Y_i|.
$$

$$
\text{일치율 변화}
=\mathrm{ACC}(Y_{\mathrm{re}})-\mathrm{ACC}(Y_2),
$$

$$
\text{MAE 변화}
=\mathrm{MAE}(Y_{\mathrm{re}})-\mathrm{MAE}(Y_2).
$$

$$
\text{낮게 예측한 비율}(Y)
=\frac{1}{n}\sum_i\mathbb{1}(\mathrm{AI}_i<Y_i),
\qquad
\text{높게 예측한 비율}(Y)
=\frac{1}{n}\sum_i\mathbb{1}(\mathrm{AI}_i>Y_i).
$$

- 일치율 변화가 양수이고 MAE 변화가 음수이면: 재판독 기준에서 같은 AI 출력이 더 가까운 예측으로 평가된다.
- 반대이면: 재판독 기준에서 같은 AI 출력이 더 먼 예측으로 평가된다.
- 구간이 0을 포함하면: 변화 방향의 불확실성을 함께 보고한다.
- 평가값 변화는 참조 라벨에 따른 변화로 해석한다. 재판독은 공통 비교 기준이며, 등급의 외부 타당성은 예정된 독립 전문의 판독의 평가 대상이다.

### 2.8 신뢰구간과 가설 판정

- Phase 2는 코호트별 환자 군집 bootstrap을 사용한다.
- 같은 환자 추출에서 T·U·코호트 및 경계 대비를 함께 계산한다.
- B와 C는 같은 환자 추출을 공유한다. 경계별 AI 비교도 해당 분석 내부에서 같은 환자 추출을 공유한다. 두 분석의 추출 배열은 별도로 생성한다.
- 조건부 분모가 존재하는 반복에서 추정하고 유효 반복 수를 기록한다.
- 양측 95% 신뢰구간과 단측 95% 한계를 구분하여 보고한다.

양의 방향 조건은 단측 95% 하한이 0보다 클 때, 음의 방향 조건은 단측 95% 상한이 0보다 작을 때 충족으로 판정한다.

- 가설 1a: T, $\Delta_{\mathrm{condition}}$, $\Delta_{\mathrm{cutpoint},1}$의 하한이 모두 0보다 클 때 충족.
- 가설 1b: U와 $\Delta_{\mathrm{cutpoint},2}$의 상한이 모두 0보다 작고, $\Delta_{\mathrm{condition}}$의 하한이 0보다 클 때 충족.
- 가설 2a: C−B의 상한이 0보다 작을 때 해당 방향 지지.
- 가설 2b: C−B의 하한이 0보다 클 때 해당 방향 지지.

단측 방향 판정과 양측 구간은 서로 다른 기준이므로 함께 명시한다. 가설 2a·2b는 같은 비교의 경쟁적 방향으로 보고한다.

### 2.9 해석 범위와 예정된 외부 검증

- Phase 1: 상대적 기준 차이의 방향과 재판독 후보 위치를 제시한다.
- 가설 1a·1b: 그 차이가 어느 코호트의 blind test 재판독 변화로 나타나는지 평가한다.
- 가설 2a·2b: 고등급 변화의 구성을 당시 AI와의 관계로 설명한다.
- 고정 AI 평가: 참조 라벨 차이가 평가값에 미치는 영향을 확인한다.
- 2차 코호트의 변화는 원판독과 재판독의 세션·조건별 기준 불안정성으로 해석한다.
- 동일한 정보 비노출·7장 제시 조건을 적용하되, 전체 시퀀스와 7장 구간의 맥락 차이는 구분한다.
- 독립 전문의 판독은 변경된 판단의 외부 지지를 평가하기 위한 예정된 검증이다. 세부 설계는 확정 후 기입한다.


### 2.10 코드·산출물 표기 대응

- Y_1·Y_2: year=2024·2026의 old_ROI. Y_re: new_ROI.
- Δ_condition: delta_year. Δ_cutpoint,1·2: delta_cutpoint_2024·2026.
- 가설 1a·1b: c3의 H1a·H1b. 각 세 조건을 모두 평가한다.
- 가설 2a·2b: c6의 H2a·H2b. C_minus_B의 음·양 방향이다.
- c6의 T는 가설 1a의 한 성분이며, 공동 판정은 c3의 세 조건을 기준으로 한다.

### 2.11 DORGA 구성과 학습

- 영상과 폐 마스크에 동일한 affine 변환을 적용해 512×512로 정렬하고, 평균 0.56·표준편차 0.17로 정규화하였다. 폐를 상하로 나누어 RT·LT·RB·LB를 정의하며, 폐 성분이 두 개 미만이면 고정 사분면을 사용하였다.
- DORGA는 ViT-Base/16, ROI 마스크 풀링, 순서형 각도 분류, 영역 간 그래프 어텐션으로 구성하였다. MRM 사전학습 가중치를 사용하고 앞 여섯 블록을 동결하였다.
- AdamW의 백본·헤드 학습률은 각각 $10^{-5}$, $10^{-4}$, 배치 크기는 32, 최대 학습은 50에폭이었다. 코사인 스케줄을 적용하고 검증 MAE가 10에폭 동안 개선되지 않으면 종료하였다.
- 교차 학습은 학습 코호트 안의 환자 단위 8:2 학습·검증 분할을 사용하고, 반대 코호트 전체를 평가하여 방향별 다섯 split의 결과를 집계한다. In-domain 분석은 등급분포를 정합한 각 코호트 46명에서 환자 단위 5-fold와 세 초기화 seed를 사용하였다.
- Phase 1의 DORGA 예측과 2차 코호트 기존 판독 당시 실제 제시한 AI 예측은 사용 목적과 예측 출처를 구분한다. AI 직접 비교에는 당시 저장된 예측을 사용한다.

### 2.12 Phase 1의 해석 조건과 대조 실험

- 방향반전 해석의 조건은 DORGA가 각 코호트의 판독 기준을 충분히 학습하고, 방향별 일반화 오차와 코호트 구성의 영향을 고려하는 것이다.
- 잠재 중증도 $Z$, 코호트별 판독 기준 오프셋 $b_y$, 판독 잡음 $\eta_y$, 등급 경계 $\tau_k$의 관계는 다음과 같이 표현할 수 있다.

$$
Y_y=\sum_{k=1}^{4}\mathbb{1}[Z+b_y+\eta_y>\tau_k].
$$

- 잠재 척도에서 방향별 DORGA 오차를 $\gamma_f,\gamma_r$로 허용하면 반차에는 $(b_2-b_1)+(\gamma_r-\gamma_f)/2$가 반영된다. 관측 등급의 반차는 등급 경계를 넘는 영상 구성에도 영향을 받으므로, 잠재 척도의 오프셋과 관측 등급 단위를 구분한다.
- In-domain 편향 차이는 교차 방향 오차 차이에 대한 대리 지표로 적용한 민감도 평가이다.
- 양성대조: 1차 코호트를 등급분포가 정합된 두 부분으로 나누고 한쪽에 $\beta\in\{0,0.25,0.5,1.0\}$을 주입하였다. 분수 오프셋은 확률적 반올림과 0–4 범위 제한으로 구현하고, 양방향 재학습과 세 초기화 seed 평균으로 복원곡선을 평가하였다.
- 음성대조: 라벨 오프셋을 0으로 유지하고 한쪽 학습량만 1.0·0.5·0.25로 변경하였다.
- 영상 분리도는 평균·중앙값·엔트로피·균일도·GLRLM SRE·GLSZM SAE의 여섯 특징으로 평가하였다. 경계별 ΔAUC의 환자 bootstrap에서는 매 반복 최대 특징을 다시 선택하였다.
- Phase 1 보정값의 신뢰구간은 저장 예측을 사용한 환자 bootstrap 5,000회에서 방향반전과 in-domain 차이의 분포를 결합한 결과이다. 경계 ΔAUC와 Phase 2는 20,000회를 사용하였다. 이 구간은 저장 예측에 조건부이며 전체 재학습 변동과 구분한다.

### 2.13 표본 선정과 hidden duplicate

- 표집 단위는 연속 7장의 mini-sequence이며, 선정된 구간 안의 모든 영상과 네 ROI를 판독하였다. 환자 내부 원자료 순서는 유지하고 구간 사이 제시 순서를 무작위화하였다.
- 두 코호트의 기존 RB 3·4등급 영상을 모두 포함하도록 필요한 최소 개수의 구간을 구성하였다. 한 환자의 대상 영상을 한 구간으로 포함하기 어려우면 겹침을 허용한 복수 구간으로 구성하였다.
- 1차 코호트의 낮은 등급 비교 자료는 길이 7의 후보 구간에서 균형 표집하였다. 선정 세트의 ROI×기존 등급 분포와 1차 코호트 모집단의 분포 사이 L1 편차를 기준으로 1,000회 표집 중 표본을 채택하였다.
- 영상의 분모 자격은 선정 경로가 아니라 해당 ROI의 기존 등급으로 결정하였다. 기존 3등급은 3·4 경계의 높은 쪽 변경률과 2·3 경계의 낮은 쪽 변경률에 모두 기여한다.
- 후보 구간 수를 $N$, 선택 구간 수를 $m$, 영상 $i$를 포함하는 후보 수를 $k_i$라 하면, 표집 포함확률은 다음 SRS 식을 사용하며 균형 표본 채택에 따른 근사로 기록하였다. 전수 포함된 영상의 포함확률은 1이다.

$$
\pi_i=1-\frac{\binom{N-k_i}{m}}{\binom{N}{m}}.
$$

- Hidden duplicate는 구간 겹침에서 발생한 반복 제시와 ROI×기존 등급의 부족한 구성을 보완하는 추가 구간 선택으로 구성하였다. 보완 구간은 L1 편차를 가장 줄이는 구간부터 선택한다. 현재 duplicate 대상 수를 $n$, 후보 구간이 추가하는 대상 수를 $a$로 두고, 개선량이 $1/(n+a)$ 이상일 때 해당 구간을 채택한다. 개선량이 기준보다 작으면 선택을 종료한다.
- 기존 라벨·AI 예측·촬영 연도·환자 식별자·선정 경로·반복 여부를 가렸다. 같은 환자나 영상을 공유하는 구간의 제시 순위 간격은 최소 5로 설정하였다.
- 주 분석은 선정 노트북의 원래 선정 영상 800장의 최초 제시이다. 전체 고유 영상의 앞 800개와 구분한다. 추가 31장을 포함한 831장과 전체 1,155회는 보조 분석이다.

| 표본 설계 항목 | 기록된 값 |
|---|---:|
| 1차 코호트 RB 3·4 전수 포함 | 135장·68장 |
| 2차 코호트 RB 3·4 전수 포함 | 122장·55장 |
| 대조군 후보 mini-sequence | 310개 |
| 선택한 대조군 mini-sequence | 41개 |
| 균형 표집 반복 | 1,000회 |
| ROI×기존 등급 L1 편차: 전수 포함만 → 채택 표본 | 1.257 → 0.478 |
| 원본 선정 mini-sequence | 144개 |
| 추가 mini-sequence | 21개 |
| 최종 mini-sequence | 165개 |
| 최종 고유 영상 | 831장 |
| 최종 제시 | 1,155회 |
| 재판독 내 최초·반복 제시 비교 | 287개 영상·324쌍 |

확정 보고서의 설계 단계 duplicate 대상 집계는 315건이며, 최종 제시 순서에 따른 반복 제시는 324회이다. 설계 단계 대상 집계와 실제 최초·반복 제시 비교는 서로 다른 집계로 보존한다.

### 2.14 자료 구성과 AI 연결

- 2차 코호트 분석셋은 독립 시퀀스 45명·576장과 원자료 점검에서 완전동일로 분류한 시퀀스 1명·11장으로 구성되었다.
- 부분겹침 9명·96장, 재측정 8명·95장, 미라벨 10명·126장은 주 분석에서 제외하였다. 재측정 자료는 Phase 1의 기존 판독 재현성 분석에 사용하였다.
- AI 직접 비교는 PNG 해시, 과거 NPZ와 원판독 기록으로 영상을 연결하였다. 저장 AI의 ROI 순서 [RT, RB, LT, LB]를 분석 순서 [RT, LT, RB, LB]로 변환하였다.
- 재판독 반환값은 제시 식별자로 연결하고, 복수 저장본은 최신 유효 저장본을 사용하였다.
- 재판독 내 세 번 이상 제시된 영상은 각 반복 제시를 최초 제시와 연결하였다. 1차 코호트 249쌍과 2차 코호트 75쌍을 합친 324쌍을 현재 판단의 공통 비교 기준으로 사용하였다.

[윤리심의 승인 또는 면제, 승인번호, 동의 취득 또는 면제 정보 기입 예정]

## 3. Results


### 3.1 Phase 1의 신호와 표적 선정

#### ROI별 방향반전 신호

| ROI | fwd | rev | γ | δ_obs | Δγ | δ_corr〔95% CI〕 |
|---|---:|---:|---:|---:|---:|---|
| RT | −0.149 | +0.098 | −0.025 | +0.124 | −0.022 | +0.113〔−0.020, 0.239〕 |
| LT | −0.237 | +0.195 | −0.021 | +0.216 | −0.044 | +0.194〔0.069, 0.316〕 |
| RB | −0.308 | +0.173 | −0.067 | +0.240 | −0.084 | +0.198〔0.066, 0.324〕 |
| LB | −0.201 | +0.016 | −0.092 | +0.108 | +0.001 | +0.109〔−0.022, 0.235〕 |

- 값은 등급 단위이다. fwd는 1차 코호트 학습·2차 코호트 평가, rev는 반대 방향이다.
- δ_obs=(rev−fwd)/2, γ=(rev+fwd)/2, δ_corr=δ_obs+Δγ/2이다.
- 보정 후 RB와 LT에서 양의 신호가 남았다. RB−LT 직접 차이는 +0.004등급〔95% CI −0.145, 0.151〕이었다.

> ROI 수준에서는 RB와 LT가 상대적 기준 차이의 후보였다. RB를 특정 경계의 재판독 대상으로 선정한 근거는 다음의 경계별 영상 분리도 차이와 결합하여 확인한다.

#### ROI×경계의 코호트 간 영상 분리도 차이

| ROI | δ_corr〔95% CI〕 | 0·1 ΔAUC〔95% CI〕 | 1·2 ΔAUC〔95% CI〕 | 2·3 ΔAUC〔95% CI〕 | 3·4 ΔAUC〔95% CI〕 |
|---|---|---|---|---|---|
| RT | +0.113〔−0.020, 0.239〕 | +0.057〔−0.063, 0.148〕 | −0.086〔−0.166, 0.046〕 | +0.066〔−0.056, 0.168〕 | +0.241〔0.014, 0.379〕 |
| LT | +0.194〔0.069, 0.316〕 | −0.047〔−0.170, 0.073〕 | +0.033〔−0.088, 0.145〕 | −0.118〔−0.224, 0.057〕 | +0.064〔−0.163, 0.206〕 |
| RB | +0.198〔0.066, 0.324〕 | +0.027〔−0.134, 0.112〕 | +0.084〔−0.015, 0.181〕 | −0.014〔−0.135, 0.123〕 | +0.215〔0.056, 0.292〕 |
| LB | +0.109〔−0.022, 0.235〕 | −0.005〔−0.194, 0.066〕 | +0.046〔−0.059, 0.141〕 | +0.079〔−0.059, 0.181〕 | +0.036〔−0.117, 0.171〕 |

- ΔAUC는 2차 코호트−1차 코호트 최대 방향무관 AUC이다.
- RB 3·4의 코호트별 AUC는 1차 코호트 0.604, 2차 코호트 0.818이었다.
- RB 3·4는 ROI 보정값과 해당 경계의 ΔAUC 신뢰구간이 모두 0을 제외하였다.
- LT는 경계별 ΔAUC 구간이 모두 0을 포함했다. RT 3·4는 ΔAUC 구간이 0을 제외했지만 ROI 보정값의 구간이 0을 포함했다.

> 두 선정 조건을 함께 적용했을 때 RB 3·4가 표적 재판독 위치로 선정되었다.

#### 양성·음성대조

| 대조 | 조건 | 방향반전 추정값 |
|---|---|---:|
| 양성대조 | 주입량 β=0 | +0.009 |
| 양성대조 | 주입량 β=0.25 | +0.261 |
| 양성대조 | 주입량 β=0.5 | +0.461 |
| 양성대조 | 주입량 β=1.0 | +0.957 |
| 음성대조 | 학습 비율 1.0 | +0.015 |
| 음성대조 | 학습 비율 0.5 | +0.035 |
| 음성대조 | 학습 비율 0.25 | −0.009 |

- 양성대조 복원곡선의 기울기는 0.941, 절편은 0.011이었다.
- 음성대조는 라벨 오프셋을 0으로 유지한 조건이다.

> 진단값은 주입한 라벨 차이에 거의 비례하여 증가했다. 시험한 학습량 차이 조건에서 잔여 신호는 −0.009–+0.035등급이었다.

#### 기존 판독 재현성

| ROI | 일치율 (%) | 가중 κ |
|---|---:|---:|
| RT | 79.8 | 0.887 |
| LT | 88.2 | 0.848 |
| RB | 68.9 | 0.899 |
| LB | 82.4 | 0.903 |

> RB의 낮은 일치율과 높은 가중 κ는 인접 등급 변동을 함께 살펴볼 근거이며, ROI·경계의 두 조건으로 선정한 표적에 대한 보조 정보이다.

### 3.2 가설 1의 결과: 1a와 1b

#### 주 분석의 평균 등급 변화

| ROI | 1차 코호트 재판독−원판독 | 2차 코호트 재판독−원판독 |
|---|---:|---:|
| RT | +0.282 | +0.197 |
| LT | +0.280 | −0.013 |
| RB | +0.262 | −0.060 |
| LB | +0.172 | −0.043 |

- 각 코호트에서 선정된 영상에 동일 가중치를 적용한 기술통계이며 단위는 등급이다.
- RB 평균 변화의 코호트 간 차이는 +0.322등급이었다.

#### RB 3·4 경계의 실제 변경

| 코호트 | 원판독→재판독 | 실제 변경/분모 | 변경률 (%) | 95% CI (%) |
|---|---|---:|---:|---|
| 1차 코호트 | 3→4 | 21/135 | 15.6 | 6.0–27.6 |
| 1차 코호트 | 4→3 이하 | 26/68 | 38.2 | 20.7–58.0 |
| 2차 코호트 | 3→4 | 1/122 | 0.8 | 0.0–2.7 |
| 2차 코호트 | 4→3 이하 | 28/55 | 50.9 | 32.4–69.6 |

- 주 분석은 최초 제시 800장이다.
- 경계 추정에는 포함확률 역수 가중치를 적용했다.
- 이 표의 기존 4등급에서 3 이하로 변경된 영상은 모두 3등급으로 바뀌었다.

#### 가설 1a·1b의 공동 방향 조건

| 모수 | 추정값 (%p) | 양측 95% CI | 단측 95% 한계 | 해당 방향 조건 |
|---|---:|---|---|---|
| T | −22.7 | −45.3–−1.3 | 하한 −41.5 | 1a의 T>0: 미충족, 추정 방향 반대 |
| U | −50.1 | −69.4–−30.8 | 상한 −34.0 | 1b의 U<0: 충족 |
| Δ_condition=T−U | +27.4 | −2.0–56.6 | 하한 +2.4 | 1a·1b의 Δ_condition>0: 충족 |
| Δ_cutpoint,1 | −54.7 | −80.4–−30.1 | 하한 −76.6 | 1a의 양의 조건: 미충족, 추정 방향 반대 |
| Δ_cutpoint,2 | −49.7 | −78.8–−19.5 | 상한 −24.2 | 1b의 음의 조건: 충족 |

- T·U는 각 코호트 RB 3·4의 높은 쪽 변경률−낮은 쪽 변경률이다.
- Δ_cutpoint는 같은 코호트의 3·4 방향성 이동−2·3 방향성 이동이다.
- Δ_condition의 양측 구간은 0을 포함하지만, 단측 하한에 따른 방향 조건은 충족했다.

> 가설 1a의 공동 조건은 충족되지 않았고, 가설 1b의 공동 방향 조건은 충족되었다. Phase 1이 지목한 위치에서 실제 변화가 확인됐으며, 1차 코호트 고등급 상승이라는 예상은 2차 코호트 기존 고등급이 현재 판단에서 유지되지 않는 양상으로 수정되었다.

> 1차 코호트 전체 RB 평균은 상승했지만 3·4 경계에서는 낮은 쪽 변경률이 더 컸다. 전체 평균과 경계별 변화는 구분해서 해석한다. 2차 코호트 변화는 원판독과 blind test 재판독의 세션·조건 사이에서 확인된 기준 불안정성으로 정리한다.

### 3.3 가설 2의 결과: 2a와 2b의 경쟁적 방향

#### 기존 4등급의 변화와 당시 AI

| 당시 AI→원판독→재판독 | 영상 수 | 변경된 28장 내 비율 (%) |
|---|---:|---:|
| 4→4→3 | 5 | 17.9 |
| 3→4→3 | 19 | 67.9 |
| 2→4→3 | 4 | 14.3 |

- 변경된 28장 중 82.1%에서 당시 AI는 이미 3 이하를 제시했다.
- 행별 비율의 합은 반올림으로 100%와 차이가 날 수 있다.

#### 공통 분모에서 B·C 비교

| 항목 | 실제 분자/분모 | 추정값 | 양측 95% CI |
|---|---:|---:|---|
| B: AI도 4였고 재판독에서 3 이하로 변경 | 5/55 | 9.1% | 0.0–27.0% |
| C: AI는 3 이하였고 재판독에서 3 이하로 변경 | 23/55 | 41.8% | 24.5–59.0% |
| C−B | 공통 분모 55장 | +32.7%p | 3.7–55.8%p |

- C−B의 단측 95% 하한은 +9.1%p였다.
- 가설 2a는 B>C, 가설 2b는 C>B이며 같은 대비의 경쟁적 방향이다.

> C−B가 양수인 방향이 지지되어 가설 2b에 해당하는 양상이 관찰되었다. AI보다 높게 부여했던 판단이 재판독에서 유지되지 않은 경우가 더 큰 비중을 차지했다는 결과이다.

#### AI 집단별 조건부 변경률

| 원판독 4등급의 당시 AI 조건 | 대상 영상 수 | 재판독 3등급 비율 (%) | 95% CI (%) |
|---|---:|---:|---|
| AI=4 | 22 | 22.7 | 0.0–61.5 |
| AI≤3 | 33 | 69.7 | 50.0–87.5 |
| AI=3 | 26 | 73.1 | 52.9–94.4 |

- AI=3 행은 AI≤3 집단의 일부이다.
- 조건부 변경률은 각 AI 집단이 분모이고, B·C는 기존 4등급 전체가 공통 분모이다.

> 구성 비중과 집단별 변경률을 함께 보면, 변화가 어떤 판단에서 발생했는지 구체화할 수 있다. 이 결과의 해석은 원판독·AI·재판독 사이의 관찰된 등급 관계에 둔다.

#### AI보다 높은 쪽의 판단이 경계별로 유지된 정도

| 경계 | 당시 AI·기존 판독 조건 | 대상 영상 수 | 기존 높은 쪽 유지 (%) | AI와 같은 낮은 쪽으로 변경 (%) | 변경률 95% CI (%) |
|---|---|---:|---:|---:|---|
| 0·1 | AI=0·원판독≥1 | 3 | 100.0 | 0.0 | 0.0–0.0 |
| 1·2 | AI≤1·원판독≥2 | 60 | 88.3 | 11.7 | 0.0–26.9 |
| 2·3 | AI≤2·원판독≥3 | 99 | 68.7 | 31.3 | 14.3–51.0 |
| 3·4 | AI≤3·원판독=4 | 33 | 30.3 | 69.7 | 50.0–87.5 |

| 변경률 비교 | 차이 (%p) | 양측 95% CI |
|---|---:|---|
| 3·4−0·1 | +69.7 | 51.3–87.5 |
| 3·4−1·2 | +58.0 | 36.1–78.5 |
| 3·4−2·3 | +38.4 | 13.6–61.1 |

- 같은 영상이 여러 경계에 포함될 수 있다.
- 0·1의 소표본에서 변경 사건이 없어 percentile bootstrap 구간이 0에 고정되었다.

> 낮은 경계에서는 원판독의 높은 쪽 판단이 더 많이 유지되었고, 3·4에서는 AI와 같은 낮은 쪽으로 바뀌는 비율이 더 컸다. 이는 경계별 판단 유지의 차이이다.

#### AI보다 낮은 쪽의 판단이 경계별로 변경된 정도

| 경계 | 당시 AI·기존 판독 | 대상 영상 수 | AI와 같은 높은 쪽으로 변경 (%) | 양측 95% CI (%) |
|---|---|---:|---:|---|
| 0·1 | AI≥1·기존 판독=0 | 6 | 100.0 | 100.0–100.0 |
| 1·2 | AI≥2·기존 판독≤1 | 9 | 88.9 | 75.0–100.0 |
| 2·3 | AI≥3·기존 판독≤2 | 3 | 100.0 | 100.0–100.0 |
| 3·4 | AI=4·기존 판독≤3 | 3 | 33.3 | 0.0–100.0 |

같은 영상이 여러 경계에 포함될 수 있다. 이 표는 AI보다 높은 쪽의 기존 판단과 반대 방향의 비교이다. 경계의 같은 쪽으로 바뀌는 것과 AI 등급에 정확히 일치하는 것은 구분한다.

### 3.4 재판독의 반복 제시와 보조 분석

#### 기존 판독–재판독 비교와 재판독 내 최초·반복 제시 비교

| 지표 | 코호트 | 기존 판독–재판독 최초 제시 | 재판독 최초·반복 제시 비교 기준 | 차이〔95% CI〕 |
|---|---|---:|---:|---|
| 일치율 | 1차 코호트 | 66.3% | 77.8% | −11.5%p〔−20.6, −3.1〕 |
| 일치율 | 2차 코호트 | 69.3% | 77.8% | −8.4%p〔−21.7, 5.6〕 |
| MAE | 1차 코호트 | 0.361 | 0.225 | +0.136〔0.045, 0.237〕 |
| MAE | 2차 코호트 | 0.307 | 0.225 | +0.081〔−0.060, 0.215〕 |
| 4 대 ≤3 경계 불일치율 | 1차 코호트 | 8.8% | 4.3% | +4.5%p〔0.2, 9.5〕 |
| 4 대 ≤3 경계 불일치율 | 2차 코호트 | 10.7% | 4.3% | +6.3%p〔−4.5, 20.5〕 |

- 기존 판독–재판독 최초 제시는 1차 코호트 249쌍, 2차 코호트 75쌍이다.
- 재판독 최초·반복 제시 비교 기준은 287개 영상의 324쌍이다.
- MAE와 그 차이는 등급 단위이다.

> 1차 코호트의 기존 판독–재판독 비교는 재판독 최초·반복 제시 비교보다 일치율이 낮고 MAE가 컸다. 2차 코호트의 해당 차이는 구간이 0을 포함했다. 코호트별 기존 판독–재판독 비교와 전체 재판독 최초·반복 제시 비교 기준은 분모가 다르므로 그 구분을 유지한다.

#### 다른 7장 구성에서의 판단 유지

| 대상 | 항목 | 분자/분모 | 비율 (%) |
|---|---|---:|---:|
| 전체 반복 제시 | 다른 7장 구성 | 324/324쌍 | 100.0 |
| 전체 반복 제시 | 동일 RB 등급 유지 | 252/324쌍 | 77.8 |
| 전체 반복 제시 | 4등급 여부 변경 | 14/324쌍 | 4.3 |
| 2차 코호트 반복 제시 | 동일 RB 등급 유지 | 60/75쌍 | 80.0 |
| 2차 코호트 반복 제시 | 4등급 여부 변경 | 4/75쌍 | 5.3 |
| AI≤3·원판독 4·재판독 최초 제시 3 | 반복 제시된 영상 | 6/23장 | 26.1 |
| 같은 대상 | 한 번만 제시된 영상 | 17/23장 | 73.9 |
| 반복된 대상 영상 | 모든 반복에서 3 유지 | 6/6장 | 100.0 |
| 반복된 대상 영상 | 최초·반복 제시 비교에서 3 유지 | 8/8쌍 | 100.0 |

> 반복된 6장은 다른 7장 구성에서도 3등급을 유지했다. 나머지 17장은 단회 제시였다. 원판독 전체 시퀀스는 9–20장이므로, 이 결과는 다른 7장 구성에서의 현재 판단 일관성을 뒷받침하며 전체 시퀀스와 7장 제시의 맥락 차이는 별도로 남는다.

#### 주 분석과 보조 분석

| 분석 대상 | 1차 코호트 3→4 / 4→≤3 | T (%p)〔95% CI〕 | 2차 코호트 3→4 / 4→≤3 | U (%p)〔95% CI〕 |
|---|---|---|---|---|
| 최초 제시 800장 | 21/135 · 26/68 | −22.7〔−45.3, −1.3〕 | 1/122 · 28/55 | −50.1〔−69.4, −30.8〕 |
| 고유 영상 831장 | 21/135 · 26/68 | −22.7〔−45.3, −1.3〕 | 1/122 · 28/55 | −50.1〔−69.4, −30.8〕 |
| 전체 제시 1,155회 | 24/214 · 37/101 | −25.4〔−44.7, −5.6〕 | 2/146 · 39/73 | −52.1〔−71.8, −28.7〕 |

- 최초 제시 주 분석은 포함확률 역수 가중치, 보조 분석은 동일 가중치를 사용했다.
- 추가 31장은 기존 RB 0–2등급으로, 고유 영상 분석의 3·4 분모는 주 분석과 같았다.

> 보조 분석에서도 두 코호트의 T·U는 주 분석과 같은 방향이었다.

### 3.5 고정 AI 평가 변화

| 지표 | 원판독 기준 | 재판독 기준 | 변화 | 변화의 양측 95% CI |
|---|---:|---:|---:|---|
| 일치율 | 300장 중 37.3% | 300장 중 46.7% | +9.3%p | 0.7–18.9%p |
| 참조보다 낮게 예측한 비율 | 300장 중 55.7% | 300장 중 49.3% | −6.3%p | — |
| 참조보다 높게 예측한 비율 | 300장 중 7.0% | 300장 중 4.0% | −3.0%p | — |
| MAE | 0.720등급 | 0.600등급 | −0.120등급 | −0.240–−0.007등급 |

- 같은 2차 코호트 300장·33명과 당시 저장된 AI 예측을 사용했다.
- 낮게·높게 예측한 비율의 변화는 점추정값이다.

| 라벨이 바뀐 영상의 AI와의 거리 변화 | 대상 영상 수 | 비율 (%) |
|---|---:|---:|
| AI에 가까워짐 | 113 | 61.9 |
| AI에서 멀어짐 | 113 | 33.6 |
| 거리 동일 | 113 | 4.4 |

> 영상과 AI 출력을 고정하고 참조 라벨만 바꾸었을 때 일치율이 증가하고 MAE가 감소했다. 이는 판독 기준 차이에 따라 동일 AI의 오류 집계와 평가값이 달라진다는 결과이다. 재판독은 공통 비교 기준이며, 변경된 등급의 외부 지지는 예정된 독립 전문의 판독에서 평가한다.

### 3.6 독립 전문의 외부 검증

[판독 예정. 완료 후 결과 작성]

## 4. Discussion


### 4.1 핵심 기여: 탐지와 표적 재판독의 연결

> 두 코호트의 기준 차이가 의심되는 위치를 먼저 좁히고, blind test 재판독으로 실제 판단 변화와 연결하는 절차를 제시하였다.

### 4.2 Phase 1을 재판독이 어디까지 지지하고 수정했는가

> Phase 1의 위치 선정은 재판독 변화와 연결됐으며, 가설 1a·1b의 비교는 상대적 차이가 주로 어느 코호트의 판단 변화로 나타나는지 구체화하였다.

### 4.3 2차 코호트 결과의 의미

> 2차 코호트 결과는 AI 보조 원판독과 blind test 재판독 사이의 세션·조건별 기준 불안정성으로 해석한다.

가설 2a·2b의 B·C 비교는 이 변화의 구성을 설명하는 결과로 연결한다.

### 4.4 AI 평가에 대한 의미

> 참조 라벨의 기준 차이는 동일 AI의 오류 집계에 영향을 주므로, 코호트 간 DORGA 평가에는 라벨 기준의 점검이 함께 필요하다.

### 4.5 해석 범위와 외부 검증의 역할

- 맞춘 제시·정보 조건.
- 분리하기 어려운 AI 사용 경험·시점 사이의 기준 변화.
- 전체 시퀀스와 7장의 맥락 차이.
- 재판독의 공통 비교 기준 역할.
- 예정된 독립 전문의 판독의 역할.

> 현재 결과는 공통 조건에서의 판단 변화와 AI 평가 변화까지를 뒷받침하며, 변경된 판단에 대한 외부 지지는 독립 전문의 판독에서 평가할 예정이다.

## 5. 변수 사전

### 설계 변수

다음 표는 표본 설계의 변수명이다. 현재 분석 코드와의 표기 대응은 Methods의 코드·산출물 표기 대응 절에 제시하였다.


| 개념 | 변수명 | 값 또는 형식 |
|---|---|---|
| 원본 영상 식별자 | `uid` | 원자료 영상 단위의 고유 식별자 |
| 원본 환자 식별자 | `pid` | 원자료 환자 단위의 고유 식별자 |
| 원본 시퀀스 내 위치 | `seq` | 환자 내부 원자료 순서 |
| ROI별 기존 등급 | `orig_RT`, `orig_LT`, `orig_RB`, `orig_LB` | 0, 1, 2, 3, 4 |
| 재판독용 영상 식별자 | `uid2` | blind test 제시용 영상 식별자 |
| 재판독용 mini-sequence 식별자 | `ms_id` | blind test 제시용 mini-sequence 식별자 |
| mini-sequence 내 제시 순서 | `seq2` | mini-sequence 내부 순서 |
| 전체 재판독 제시 순번 | `read_order` | 최종 재판독 제시 목록의 순번 |
| ROI별 분모 자격 | `denom_role_RT`, `denom_role_LT`, `denom_role_RB`, `denom_role_LB` | 다중값 또는 분모별 불리언 구조 |
| 선정 경로 | `entry_path` | 복수 경로 허용 |
| 가중 층 | `weight_stratum` | 결합 포함확률 값으로 정의한 층 |
| 제시 유형 | `presentation_type` | `original`, `hidden_duplicate_target` |
| hidden duplicate 경로 | `dup_source` | `overlap`, `stratified` |
| hidden duplicate 층화 기준 | `dup_stratum` | ROI×기존 등급 교차층. `dup_source=stratified`에서 기록 |
| mini-sequence 선택확률 | `pi_ms` | 0부터 1 사이의 확률 |
| 최종 영상 포함확률 | `pi_uid` | 0부터 1 사이의 결합 포함확률 |
| ROI별 재판독 등급 | `new_RT`, `new_LT`, `new_RB`, `new_LB` | 0, 1, 2, 3, 4 |

### 주요 코드값

| 변수명 | 코드값 | 의미 |
|---|---|---|
| `entry_path` | `target_census` | 표적군 전수 포함 |
| `entry_path` | `target_ms_interior` | 표적 mini-sequence 내부 포함 |
| `entry_path` | `lower_cutpoint_sampled` | 하위 경계 대조군 표집 포함 |
| `entry_path` | `far_control_sampled` | 원거리 음성 대조군 표집 포함 |
| `entry_path` | `year_control_census` | 2차 코호트 대조군 전수 포함 |
| `entry_path` | `year_control_sampled` | 2차 코호트 대조군 표집 포함 |
| `presentation_type` | `original` | 최초 제시 원본 영상 |
| `presentation_type` | `hidden_duplicate_target` | hidden duplicate 분석 대상 영상 |
| `dup_source` | `overlap` | 전수 포함 구성의 겹침 유래 2회차 제시분 |
| `dup_source` | `stratified` | ROI×기존 등급 층화표집 반복 제시분 |


## 6. 참고문헌

1. Castro DC, Walker I, Glocker B. Causality matters in medical imaging. Nature Communications. 2020;11:3673. https://doi.org/10.1038/s41467-020-17478-w
2. Zech JR, Badgeley MA, Liu M, Costa AB, Titano JJ, Oermann EK. Variable generalization performance of a deep learning model to detect pneumonia in chest radiographs: a cross-sectional study. PLOS Medicine. 2018;15:e1002683. https://doi.org/10.1371/journal.pmed.1002683
3. Holland PW, Wainer H, editors. Differential Item Functioning. Hillsdale, NJ: Lawrence Erlbaum Associates; 1993.
4. Millsap RE, Everson HT. Methodology review: statistical approaches for assessing measurement bias. Applied Psychological Measurement. 1993;17:297–334. https://doi.org/10.1177/014662169301700401
5. Kottner J, Audigé L, Brorson S, et al. Guidelines for Reporting Reliability and Agreement Studies (GRRAS) were proposed. Journal of Clinical Epidemiology. 2011;64:96–106.
6. Field CA, Welsh AH. Bootstrapping clustered data. Journal of the Royal Statistical Society: Series B. 2007;69:369–390. https://doi.org/10.1111/j.1467-9868.2007.00593.x
7. Torralba A, Efros AA. Unbiased look at dataset bias. Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition. 2011:1521–1528.

### 관련 연구

- Bernhardt, M., Jones, C., & Glocker, B. (2022). Potential sources of dataset bias complicate investigation of underdiagnosis by machine learning algorithms. *Nature Medicine*, 28, 1157–1158.
- Castro, D. C., Walker, I., & Glocker, B. (2020). Causality matters in medical imaging. *Nature Communications*, 11, 3673.
- Crane, P. K., Gibbons, L. E., et al. (2017). Differential item functioning magnitude and impact measures from item response theory models. *Quality of Life Research*. (PMC5505278)
- Fox, M. P., MacLehose, R. F., & Lash, T. L. (2023). SAS and R code for probabilistic quantitative bias analysis for misclassified binary variables and binary unmeasured confounders. *International Journal of Epidemiology*, 52(5), 1624–1633.
- Groh, D. (2026). On the Unreliability of Test–Retest Reliability. *Applied Psychological Measurement*. (doi:10.1177/01466216251401213)
- Holland, P. W., & Wainer, H. (Eds.). (1993). *Differential Item Functioning*. Lawrence Erlbaum.
- Jones, R. N. (2019). Differential item functioning and its relevance to epidemiology. *Current Epidemiology Reports*. (PMC6910650)
- Jones, C., Castro, D. C., De Sousa Ribeiro, F., et al., & Glocker, B. (2024). A causal perspective on dataset bias in machine learning for medical imaging. *Nature Machine Intelligence*, 6, 138–146.
- Lash, T. L., Fox, M. P., & Fink, A. K. (2009). *Applying Quantitative Bias Analysis to Epidemiologic Data*. Springer.
- Majkowska, A., et al. (2020). Chest radiograph interpretation with deep learning models: assessment with radiologist-adjudicated reference standards. *Radiology*, 294, 421–431.
- Mellenbergh, G. J. (1982). Contingency table models for assessing item bias. *Journal of Educational Statistics*, 7(2), 105–118.
- Millsap, R. E., & Everson, H. T. (1993). Methodology review: statistical approaches for assessing measurement bias. *Applied Psychological Measurement*, 17(4), 297–334.
- Oakden-Rayner, L., Dunnmon, J., Carneiro, G., & Ré, C. (2020). Hidden stratification causes clinically meaningful failures in machine learning for medical imaging. *ACM CHIL*.
- Roschewitz, M., et al. (2023). Automatic correction of performance drift under acquisition shift in medical image classification. *Nature Communications*, 14, 6608.
- Thissen, D., Steinberg, L., & Wainer, H. (1993). Detection of differential item functioning using the parameters of item response models. In P. W. Holland & H. Wainer (Eds.), *Differential Item Functioning*. Lawrence Erlbaum.
- Torralba, A., & Efros, A. A. (2011). Unbiased look at dataset bias. *CVPR*.
- Zech, J. R., Badgeley, M. A., Liu, M., Costa, A. B., Titano, J. J., & Oermann, E. K. (2018). Variable generalization performance of a deep learning model to detect pneumonia in chest radiographs: a cross-sectional study. *PLOS Medicine*, 15(11), e1002683.

### 통계 분석과 판독 일관성

1. International Council for Harmonisation. ICH E9: Statistical Principles for Clinical Trials. 1998. EMA scientific guideline page: https://www.ema.europa.eu/en/ich-e9-statistical-principles-clinical-trials-scientific-guideline
2. International Council for Harmonisation. ICH E9(R1): Addendum on Estimands and Sensitivity Analysis in Clinical Trials. 2019/2020. FDA final guidance, 2021: https://www.fda.gov/regulatory-information/search-fda-guidance-documents/e9r1-statistical-principles-clinical-trials-addendum-estimands-and-sensitivity-analysis-clinical
3. U.S. Food and Drug Administration. Multiple Endpoints in Clinical Trials: Guidance for Industry. October 2022. https://www.fda.gov/regulatory-information/search-fda-guidance-documents/multiple-endpoints-clinical-trials
4. Berger RL. Multiparameter hypothesis testing and acceptance sampling. Technometrics. 1982;24(4):295–300. doi:10.1080/00401706.1982.10487790.
5. Field CA, Welsh AH. Bootstrapping clustered data. Journal of the Royal Statistical Society: Series B. 2007;69(3):369–390. doi:10.1111/j.1467-9868.2007.00593.x.
6. Hall P, Wilson SR. Two guidelines for bootstrap hypothesis testing. Biometrics. 1991;47(2):757–762. doi:10.2307/2532163.
7. Kottner J, Audigé L, Brorson S, et al. Guidelines for Reporting Reliability and Agreement Studies (GRRAS) were proposed. Journal of Clinical Epidemiology. 2011;64(1):96–106. doi:10.1016/j.jclinepi.2010.03.002.
8. Gerke O, Möller S, Debrabant B, Halekoh U; Odense Agreement Working Group. Experience applying GRRAS indicated five questions should be addressed in the planning phase from a statistical point of view. Diagnostics. 2018;8(4):69. doi:10.3390/diagnostics8040069.
9. Cohen J. Weighted kappa: Nominal scale agreement with provision for scaled disagreement or partial credit. Psychological Bulletin. 1968;70(4):213–220. doi:10.1037/h0026256.
10. McCullagh P. Regression models for ordinal data. Journal of the Royal Statistical Society: Series B. 1980;42(2):109–127. doi:10.1111/j.2517-6161.1980.tb01109.x.
11. Holm S. A simple sequentially rejective multiple test procedure. Scandinavian Journal of Statistics. 1979;6(2):65–70. JSTOR: 4615733.
12. Hoenig JM, Heisey DM. The abuse of power: The pervasive fallacy of power calculations for data analysis. The American Statistician. 2001;55(1):19–24. doi:10.1198/000313001300339897.
13. Altman DG, Bland JM. Absence of evidence is not evidence of absence. BMJ. 1995;311(7003):485. doi:10.1136/bmj.311.7003.485.
