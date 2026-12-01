# 데이터셋 상세 명세

## 데이터셋 정보
H&M Group이 Kaggle에서 제공한 H&M Personalized Fashion Recommendations 데이터셋을 사용한다. 이용 조건은 Kaggle 대회 규정을 따른다. [대회 페이지](https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations) · [공식 데이터 설명](https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations/data)

## 데이터셋 선정 이유
H&M의 실제 이커머스 구매 기록과 고객·상품 메타데이터를 함께 제공하는 데이터셋이다. 고객의 구매 이력뿐 아니라 연령, 멤버십 상태, 상품 종류, 색상, 상품 설명 및 이미지 정보를 포함하고 있어 멀티모달 데이터 분석과 RFM 고객 세분화를 함께 수행하기에 적합하다.

## 데이터 구성

| 파일 | 설명 | 주요 식별자 |
|---|---|---|
| `transactions_train.csv` | 고객별 상품 구매 기록 | `customer_id`, `article_id` |
| `customers.csv` | 고객 속성 및 회원 정보 | `customer_id` |
| `articles.csv` | 상품 정보 및 분류·설명 | `article_id` |
| `images/` | 상품 이미지 파일 | `article_id` |

`sample_submission.csv`는 대회 예측 결과 제출용 파일이므로 이번 분석에서는 사용하지 않는다.

## 주요 컬럼

**transactions_train.csv**

| 컬럼 | 설명 |
|---|---|
| `t_dat` | 구매 날짜 |
| `customer_id` | 고객 고유 ID |
| `article_id` | 상품 고유 ID |
| `price` | 구매 상품 가격 값 |
| `sales_channel_id` | 판매 채널 구분 |

**customers.csv**

| 컬럼 | 설명 |
|---|---|
| `customer_id` | 고객 고유 ID |
| `FN` | 패션 뉴스 관련 정보 |
| `Active` | 고객 활성 상태 관련 정보 |
| `club_member_status` | 멤버십 상태 |
| `fashion_news_frequency` | 패션 뉴스 수신 빈도 |
| `age` | 고객 나이 |
| `postal_code` | 우편번호 정보 |

**articles.csv**

| 컬럼 | 설명 |
|---|---|
| `article_id` | 상품 고유 ID |
| `product_code` | 상품 코드 |
| `prod_name` | 상품명 |
| `product_type_name` | 상품 종류 |
| `product_group_name` | 상품 그룹 |
| `graphical_appearance_name` | 상품 패턴 및 외형 |
| `colour_group_name` | 상품 색상 |
| `department_name` | 상품 부서 |
| `index_name` | 상품 분류 |
| `section_name` | 상품 세부 섹션 |
| `garment_group_name` | 의류 그룹 |
| `detail_desc` | 상품 상세 설명 |

## 데이터 연결 구조
- `transactions_train.csv`와 `customers.csv`는 `customer_id`를 기준으로 연결한다.
- `transactions_train.csv`와 `articles.csv`는 `article_id`를 기준으로 연결한다.
- 상품 이미지도 `article_id`를 기준으로 연결한다.
- 이미지 경로는 `data/raw/images/<article_id 앞 세 자리>/<article_id>.jpg`다. 이미지가 없는 상품의 거래 행은 `image_mean`과 `image_std`가 결측으로 남는다.

## RFM 분석 기준

| 지표 | 원본 → RFM 입력 | 계산 방식 |
|---|---|---|
| Recency | `t_dat` → `order_date` | 분석 기준일과 고객별 마지막 구매일의 차이 |
| Frequency | `customer_id` | 고객별 상품 구매 행 개수 |
| Monetary | `price` → `amount` | 고객별 상품 구매 행 가격 합계 |

원본에는 주문 ID와 수량 컬럼이 없다. Kaggle 설명에 따르면 동일한 거래 행이 반복되는 경우 같은 상품을 여러 번 구매한 것이다. 각 행의 `price`를 그 상품 구매 행의 `amount`로 사용하며, 원본 가격의 통화와 단위는 별도로 가정하지 않는다. Recency의 기준일은 전체 데이터의 최종 거래일이다. [Kaggle 공식 거래 데이터 설명](https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations/data?select=transactions_train.csv)

원본 31,788,324행의 가격 문자열은 소수점 이하 최대 21자리다. 전체 금액을 같은 배율로 합산하면 64비트 정수 범위를 넘을 수 있어, 원본 문자열을 공통 배율의 Python 정수로 바꿔 합산한다. Monetary 점수는 정수 합계로 정하고, 리포트에 표시할 때 원본 가격 단위의 실수로 변환한다.

## 라이선스 및 데이터 이용 조건

본 프로젝트는 Kaggle의 H&M Personalized Fashion Recommendations 대회 데이터를 교육 및 학술 연구 목적으로 활용한다.

Kaggle Competition Rules에 명시된 데이터 이용 조건은 비상업적 목적 및 학술 연구이며, Competition Data를 규칙에 동의하지 않은 제3자에게 전송·복제·공개·재배포하거나 접근 가능하게 제공해서는 안 된다.

이에 따라 다음 사항을 준수한다.
- 원본 CSV 및 이미지 데이터는 Git 저장소에 업로드하지 않는다.
- 원본 CSV와 이미지를 보관하는 `data/raw/`는 `.gitignore`로 관리한다.
- 데이터 이용 및 공유는 Kaggle 공식 Competition Rules를 따른다.
- 데이터의 상업적 이용이나 재배포를 허용하는 것으로 해석하지 않는다.

[Kaggle 공식 대회 규정](https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations/rules)
