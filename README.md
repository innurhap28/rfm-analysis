# A1-1. RFM 기반 이커머스 고객 세분화

## 1. 프로젝트 개요

이커머스 데이터(수치, 텍스트, 범주, 날짜, 이미지 배열)를 통합 전처리하는 OOP 파이프라인을 구축하고, EDA 및 RFM 고객 세분화를 수행하여 데이터 기반 비즈니스 전략을 도출한다.

### 핵심 구현 목표
- **멀티모달 벡터 연산**: NumPy 배열 연산으로 이미지 픽셀 평균·표준편차를 계산하고, Pandas 문자열 연산으로 상품명 단어 수를 추출
- **파이프라인 모듈화**: `DataAnalyzer` 클래스 설계 (`load_data`, `handle_missing_values`, `detect_outliers`, `calculate_rfm`)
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
| In 3 | 첫 그림에 연령 히스토그램과 가격 필터 전후 박스플롯, 둘째 그림에 상관 히트맵과 연령·가격 산점도 |
| In 4–5 | 이미지 피처 연결률, 원본 전체 RFM 요약, 세그먼트별 고객 수 막대그래프 |
| In 6 | 원본·표본의 월별 거래 비중 라인차트, 전체 거래 행 수와 RFM Frequency 합의 일치 검증 |

동일한 원본과 표본을 준비한 후 가상환경에서 아래 명령을 실행하면 새 커널이 첫 셀부터 순서대로 실행하고 결과를 노트북에 저장한다. 셀에서 예외가 발생하면 명령이 실패한다.

```bash
python -m pip install ipykernel nbconvert
python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=1200 --ExecutePreprocessor.allow_errors=False notebooks/analysis_report.ipynb
```

## 4. 비즈니스 인사이트

전체 거래 31,788,324행에서 구매 고객 1,362,281명을 분석했다. Recency 기준일은 2020-09-22이고 Monetary 비중은 원본 `price`의 소수 정밀도를 보존한 합계를 기준으로 한다.

원본 데이터에는 주문 ID와 수량 컬럼이 없으므로 Frequency는 거래 기록 행 수, Monetary는 제공된 `price`의 합계를 대리지표로 사용한다. 실제 주문 횟수와 총 결제액을 의미하지 않으며, 세그먼트와 비즈니스 인사이트는 해당 관측 기간과 지표 정의를 기준으로 해석한다.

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
