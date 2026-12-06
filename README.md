# A1-1. RFM 기반 이커머스 고객 세분화

## 1. 프로젝트 개요

이커머스 데이터(수치, 텍스트, 범주, 날짜, 이미지 배열)를 통합 전처리하는 OOP 파이프라인을 구축하고, EDA 및 RFM 고객 세분화를 수행하여 데이터 기반 비즈니스 전략을 도출한다.

### 핵심 구현 목표
- **멀티모달 벡터 연산**: NumPy 배열 연산으로 이미지 픽셀 평균·표준편차를 계산하고, Pandas 문자열 연산으로 상품명 단어 수를 추출
- **파이프라인 모듈화**: `DataAnalyzer` 클래스 설계 (`load_data`, `handle_missing`, `detect_outliers`, `calculate_rfm`)
- **EDA 및 시각화**: 그룹별 결측치 대치, IQR 이상치 탐지 전후 비교, 필수 6종 차트(히스토그램, 박스플롯, 막대그래프, 히트맵, 산점도, 라인차트) 구현
- **RFM 세분화**: 고객을 4개 이상 세그먼트로 분류하고 비즈니스 인사이트 3가지 이상 도출

---

## 2. 데이터셋

H&M Group이 제공한 H&M Personalized Fashion Recommendations 데이터셋을 사용한다. 구매 기록에 고객·상품 정보와 상품 이미지를 연결해 분석한다. 전체 거래 기간에서 무작위로 뽑아 고객·상품 정보를 결합한 EDA 표본은 10,000행, 9열이다. [Kaggle 데이터 출처](https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations/data)

- `transactions_train.csv` — 고객별 상품 구매 기록
- `customers.csv` — 고객 연령과 멤버십 정보
- `articles.csv` — 상품명과 상품군 정보
- `images/` — 상품 이미지

데이터 이용 조건은 Kaggle 대회 규정을 따른다. [대회 규정](https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations/rules)

컬럼별 설명, 파일 연결 방식, RFM 계산 기준은 [데이터셋 상세 명세](docs/dataset.md)에서 확인할 수 있다.

---

## 3. 디렉토리 구조 및 실행 방법

### 디렉토리 구조

```text
rfm-analysis/
├── .venv/                      # Python 가상환경 (Git 제외)
├── data/
│   ├── raw/                    # 원본 데이터 (Git 제외)
│   └── processed/              # EDA 표본·이미지 캐시 (Git 제외)
├── docs/
│   └── dataset.md              # 데이터셋 상세 명세
├── scripts/
│   └── sample_data.py          # 전체 거래에서 EDA 표본 추출
├── src/
│   └── pipeline.py             # DataAnalyzer 클래스 모듈
├── notebooks/
│   └── analysis_report.ipynb   # EDA, 통계 분석, RFM 분석 리포트
├── README.md
├── requirements.txt            # 프로젝트 의존성
└── .gitignore
```

### 개발 환경 및 제약 사항
- **Python**: 3.15.2
- **가상환경**: Python `venv`
- **허용 라이브러리**: `NumPy`, `Pandas`, `Matplotlib`, `Seaborn`
- **금지 라이브러리**: OpenCV, Pillow, Scikit-learn, NLTK, 자동 EDA 라이브러리(pandas-profiling, sweetviz 등)

### 가상환경 설치 및 설정

프로젝트별 패키지 의존성을 분리하기 위해 Python 가상환경을 사용한다.

**1. 가상환경 생성**

프로젝트 루트 디렉토리에서 실행한다.

macOS / Linux:

```bash
python3 -m venv .venv
```

Windows PowerShell:

```powershell
python -m venv .venv
```

**2. 가상환경 활성화**

macOS / Linux:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

활성화되면 터미널 프롬프트에 `(.venv)`가 표시된다.

**3. pip 업데이트 및 라이브러리 설치**

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**4. VS Code 인터프리터 설정**

1. VS Code에서 프로젝트 폴더를 연다.
2. macOS에서는 `Cmd + Shift + P`, Windows / Linux에서는 `Ctrl + Shift + P`를 눌러 명령 팔레트를 연다.
3. `Python: Select Interpreter`를 검색한다.
4. 프로젝트 내부의 `.venv` 가상환경을 선택한다.

**5. 가상환경 비활성화**

```bash
deactivate
```

### requirements.txt

프로젝트에서 사용하는 라이브러리를 `requirements.txt`에 기록한다.

```text
numpy
pandas
matplotlib
seaborn
```

### 실행 방법

저장소 복제:

```bash
git clone https://github.com/innurhap28/rfm-analysis.git
cd rfm-analysis
```

가상환경 생성 및 활성화:

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

라이브러리 설치:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

1. Kaggle에서 받은 `transactions_train.csv`, `customers.csv`, `articles.csv`를 `data/raw/`에 둔다. 상품 JPG는 `data/raw/images/` 아래에 원본 하위 폴더 구조를 유지해 둔다. [공식 Kaggle 데이터](https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations/data) · [이미지 폴더 구조](docs/dataset.md#데이터-연결-구조)

2. 저장소 루트에서 아래 명령을 실행한다. 전체 거래 CSV를 청크로 읽고 seed=42로 뽑은 10,000행을 `data/processed/transactions_sample.csv`에 저장한다.

   ```bash
   python scripts/sample_data.py
   ```

3. VS Code의 Jupyter 확장이나 Jupyter 호환 환경에서 [분석 노트북](notebooks/analysis_report.ipynb)을 연다. 프로젝트의 `.venv`를 커널로 선택하고 `Run All`을 실행한다. 커널 설치가 필요하면 `.venv`에서 `python -m pip install ipykernel`을 실행한다.

노트북은 표본에 등장하는 상품의 JPG 통계를 계산하고 `data/processed/image_statistics_v1.json`에 저장한다. 같은 JPG의 통계는 다음 실행에서 재사용한다. seed=42 표본에서는 고유 상품 7,751개 중 7,727개(99.69%), 거래 10,000행 중 9,960행(99.60%)에 이미지 피처가 연결됐다. RFM과 월별 비교 통계에는 전체 원본 거래를 사용한다. [데이터 탐색 요약](docs/data_exploration.md)

---

### 평가 근거와 실행 결과

원본 명세와 FAIL 사유 9건의 판정은 [평가 대조표](docs/evaluation_review.md)에 정리했다. 실행된 그림과 표는 [결과 중심 HTML](reports/RFM_Report.html), 계산 코드까지 포함한 결과는 [전체 HTML](reports/RFM_Report_Full.html)에서 확인할 수 있다. GitHub에서 HTML 소스가 표시되면 파일을 내려받아 브라우저로 연다.

| 노트북 실행 번호 | 확인할 출력 |
|---|---|
| In 1–2 | 표본 크기, 대치 전후 그룹 통계, IQR·Z-score 탐지 건수, 기술통계, Pearson 상관행렬 |
| In 3 | 첫 그림에 연령 히스토그램과 가격 필터 전후 박스플롯, 둘째 그림에 연령·가격 산점도 |
| In 4–6 | 이미지 피처 연결률, JPG 순차·병렬 처리 시간, 원본 전체 RFM 요약, 세그먼트별 고객 수 막대그래프 |
| In 7 | 원본·표본의 월별 거래 비중 라인차트, 전체 거래 행 수와 RFM Frequency 합의 일치 검증 |
| In 8 | 전체 구매 고객의 RFM·평균 구매 가격·채널 2 구매 비중 간 스피어만 상관 히트맵 |

동일한 원본과 표본을 준비한 후 가상환경에서 아래 명령을 실행하면 새 커널이 첫 셀부터 순서대로 실행하고 결과를 노트북에 저장한다. 셀에서 예외가 발생하면 명령이 실패한다.

```bash
python -m pip install ipykernel nbconvert
python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=1200 --ExecutePreprocessor.allow_errors=False notebooks/analysis_report.ipynb
```

### DataAnalyzer 메서드별 책임과 설계 이유

| 메서드 | 책임 | 설계 이유 |
|---|---|---|
| `__init__` | 원본 경로와 거래표 상태(`self.df`)를 초기화한다. | 파일을 읽는 시점을 호출자가 정할 수 있다. |
| `load_data` | 거래에 고객·상품 속성을 왼쪽 조인하고 다대일 관계를 검증한다. | 거래 행을 보존하고 참조 키 중복으로 행 수가 늘어나는 오류를 발견한다. 거래 경로를 바꿔 표본에도 같은 조인을 적용한다. |
| `handle_missing` | 지정 열의 결측을 그룹별 평균 또는 중앙값으로 채우고, 그룹 통계가 없으면 전체 통계를 쓴다. | 같은 결측 처리 절차에서 열과 전략을 바꿔 비교할 수 있다. 노트북은 연령에 그룹 중앙값을 명시한다. |
| `detect_outliers` | 지정 열에서 IQR 경계 밖의 행을 반환한다. | 탐지 후 원본과 경계 안의 분포를 비교하고 RFM에는 전체 거래를 쓸 수 있다. |
| `add_text_features` | 상품명을 공백으로 나눠 거래표에 단어 수 `word_count`를 추가한다. | 문자열 연산을 한 곳에 두고 결측 상품명은 결측으로 유지한다. |
| `image_statistics` | 픽셀 배열 전체의 평균과 모집단 표준편차를 계산한다. | 파일 읽기와 독립된 정적 메서드여서 임의 배열로 계산을 검증할 수 있다. |
| `add_image_features` | 고유 상품별 JPG 통계를 계산하거나 캐시에서 읽어 거래 행에 연결한다. | 같은 상품의 반복 디코딩을 줄이고 이미지가 없는 거래도 보존한다. |
| `_aggregate_rfm` | 배치별 고객의 최종 거래일·행 수·가격 합계를 병합한다. | 배치 경계를 넘는 고객을 한 번으로 집계하고 공통 배율의 정수로 금액을 더해 소수 정밀도를 보존한다. |
| `calculate_rfm` | 현재 거래표 또는 원본 CSV 청크에서 고객별 RFM, 점수와 세그먼트를 산출한다. | 같은 점수 규칙을 표본과 전체에 적용하고 전체 거래를 한꺼번에 메모리에 올리는 비용을 피할 수 있다. |

### IQR과 Z-score로 본 거래 가격

**가격 경계의 계산 예시.** $IQR=Q_3-Q_1$이고 탐지 경계는 $[Q_1-1.5IQR,\ Q_3+1.5IQR]$이다. 거래 10,000행의 `price`에서 $Q_1=0.015898$, $Q_3=0.033881$, $IQR=0.017983$이므로 경계는 약 $[-0.011076,\ 0.060856]$이다. 사분위수는 순위로 정해지므로 최댓값 하나가 더 커져도 경계는 그대로다. 분포의 정규성이나 꼬리 확률을 추정할 필요가 없다.

Z-score는 $z=(x-\mu)/\sigma$로 계산한다. 표본 전체를 기준으로 평균 $\mu=0.027635$, 모집단 표준편차 $\sigma=0.018588$을 쓰면 $|z|>3$의 경계는 약 $[-0.028130,\ 0.083400]$이다. 표준화 자체는 어떤 분포에도 적용할 수 있지만, ±3 표준편차 밖을 약 0.27%의 드문 사건으로 해석하는 근거는 정규분포에서 나온다. 오른쪽 꼬리가 길면 고가 거래가 평균과 표준편차를 끌어올려 상한도 높아진다.

실제 표본에서 가격 약 0.067780은 187행에 등장한다. IQR 상한 0.060856을 넘지만 $z\approx2.16$이어서 Z-score 기준 안에 든다. 가격 왜도가 2.977인 이 표본에서 IQR은 총 447행(4.47%), Z-score는 166행(1.66%)을 표시했다. 비대칭 분포에서는 정상적으로 판매되는 고가 상품도 오른쪽 꼬리에 놓여 IQR 경계를 넘을 수 있다. 반복 관측만으로 가격의 정확성을 확정할 수 없으므로 상품군 내 가격과 원거래를 확인하고, RFM 집계에는 원래 가격을 유지한다.

### 이미지 통계에서 NumPy를 쓰는 이유

`image_statistics`는 채널을 포함한 픽셀 배열에 `np.mean`과 `np.std`를 적용하고 `float64`로 집계한다. 이렇게 벡터화하면 픽셀마다 Python 반복문을 실행하는 비용이 줄어든다. 같은 자료형의 픽셀이 메모리에 연속 배치된 배열에서는 순차적으로 읽을 때 캐시 라인의 인접 값도 활용할 수 있다. CPU와 NumPy 빌드가 지원하는 연산에서는 SIMD 명령으로 여러 값을 동시에 처리할 수 있다. 실제 처리 속도는 배열의 자료형과 메모리 배치에 따라 달라지며 JPG 읽기와 디코딩에는 별도의 시간이 든다.

## 4. 비즈니스 인사이트

전체 거래 31,788,324행에서 구매 고객 1,362,281명을 분석했다. Recency 기준일은 2020-09-22이고 Monetary 비중은 원본 `price`의 소수 정밀도를 보존한 합계를 기준으로 한다.

원본 데이터에는 주문 ID와 수량 컬럼이 없으므로 Frequency는 거래 기록 행 수, Monetary는 제공된 `price`의 합계를 대리지표로 사용한다. 실제 주문 횟수와 총 결제액을 의미하지 않으며, 세그먼트와 비즈니스 인사이트는 해당 관측 기간과 지표 정의를 기준으로 해석한다.

### 고객별 구매 행동의 상관관계

전체 구매 고객 1,362,281명을 한 명당 한 행으로 집계했다. 2020-09-22 기준 마지막 구매 후 경과일(R), 구매 행 수(F), 가격 합계(M)에 거래 행당 평균 가격(M/F)과 채널 2 구매 비중을 더했다. 히트맵은 다섯 지표의 스피어만 순위 상관계수(ρ)를 보여준다.

![전체 구매 고객의 RFM, 평균 상품 가격, 채널 2 구매 비중 간 스피어만 상관계수](docs/charts/Heatmap.png)

| 고객 단위 관측 결과 | 비즈니스 시사점 |
|---|---|
| F와 M은 ρ = 0.959, F와 평균 상품 가격은 −0.053이었다. M에는 구매 행 수가 산술적으로 반영된다. | 누적 구매 금액이 큰 고객도 선호 가격대가 다를 수 있다. VIP에게 기존 구매 가격대에 맞춘 상품을 추천하고 대조군 대비 재구매율과 마진을 비교한다. |
| R과 F는 ρ = −0.551이었다. 구매 행이 많은 고객일수록 최근에 구매한 경향이 있었다. | 같은 빈도 구간에서 마지막 구매 후 경과일이 긴 고객을 찾아 재방문 안내의 추가 효과를 검증한다. |
| 채널 2 구매 비중과 F는 ρ = −0.173이었다. | 채널 비중만으로 구매 빈도를 판단하기 어렵다. 특히 구매 행이 한 건이면 채널 비중은 0 또는 1이므로 채널별 캠페인을 비교할 때 구매 빈도도 함께 본다. |

[기존 히트맵의 한계와 고객 단위 집계 방법](docs/heatmap_troubleshooting.md)

### 인사이트 1. VIP 유지

- **(근거)** VIP는 340,548명으로 전체의 25.00%이며, 전체 Monetary의 66.82%를 차지한다. 구매 행 수 중앙값은 43건이다.
- **(실행)** VIP에게 관심 상품군의 신상품 우선 안내를 제공해 향후 재구매율을 높인다.
- **(검증)** 무작위 대조군과 60일 재구매율을 비교하고, 반품과 혜택 비용을 반영한 마진도 확인한다.

### 인사이트 2. 휴면 위험 고객 재활성화

- **(근거)** At Risk는 467,587명으로 전체의 34.32%이며, 마지막 구매 이후 경과일 중앙값은 483일이다.
- **(실행)** 수신에 동의한 At Risk 고객에게 이전 구매 상품군의 신상품을 안내해 재방문과 재구매를 유도한다.
- **(검증)** 미발송 대조군과 30일 재구매율을 비교하고, 연락 가능 여부와 수신 거부 건수를 함께 확인한다.

### 인사이트 3. 단일 구매 고객의 두 번째 구매 유도

- **(근거)** New는 16,404명이며, 관측 기간 내 구매 행이 1건이고 마지막 구매 이후 경과일 중앙값은 41일이다.
- **(실행)** New 고객에게 구매 상품과 함께 쓰기 좋은 상품을 안내해 두 번째 구매로 이어지는 비율을 높인다.
- **(검증)** 장기 구매 이력이 있으면 기존 고객의 재유입 여부를 구분하고, 무작위 대조군과 30일 내 추가 구매율을 비교한다.

## 5. 후속 머신러닝 과제 · 30일 내 재구매 예측

기준일 T까지 구매한 고객을 한 행으로 두고, T 다음 날부터 30일 동안 거래가 한 건이라도 있으면 타깃을 1, 없으면 0으로 둔다. 마지막 거래일이 2020-09-22이므로 결과를 30일간 관측할 수 있는 마지막 기준일은 2020-08-23이다.

| 후보 피처 | T까지의 거래로 계산하는 방법 |
|---|---|
| `recency`, `frequency`, `monetary` | 마지막 구매 후 경과일, 누적 구매 행 수, 원본 가격 합계 |
| 최근 구매 빈도 | 직전 30일(T 포함)의 구매 행 수 |
| 상품군 다양성 | 직전 90일(T 포함)에 구매한 고유 `product_group_name` 수 |
| 채널 이용 비중 | 직전 90일(T 포함) 구매 행 중 `sales_channel_id == 2`의 비율. 거래가 없으면 결측으로 표시 |

과거 기준일마다 피처를 다시 계산하고 학습 타깃의 30일 관측 기간이 끝난 뒤의 기준일에서 검증한다. 이렇게 하면 미래 구매가 피처에 섞이는 것을 막을 수 있다.
