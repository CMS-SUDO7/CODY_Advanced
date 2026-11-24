# A1-1 쇼핑몰 단골 찾기: H&M 구매 데이터 EDA와 RFM 고객 세분화

H&M의 3개월 치 구매 기록 14만 7,801건을 정리하고, 상품 사진 3,000장을 숫자 피처로 바꾼 뒤, 고객 3만 명을 RFM(최근성·빈도·금액) 점수로 6개 그룹으로 나눈 분석 프로젝트입니다. 분석 로직은 `DataAnalyzer` 클래스(`src/pipeline.py`)에 있고, 노트북은 결과·시각화·해석을 담습니다.

## 데이터 설명

Kaggle 「[H&M Personalized Fashion Recommendations](https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations)」 대회 데이터(H&M Group 제공, 2018-09 ~ 2020-09, 구매 3,179만 건)에서 아래 기준으로 잘라 낸 샘플을 씁니다. 대회 규칙상 **비상업·교육 목적으로만 쓸 수 있고 재배포가 금지**되어 데이터는 저장소에 넣지 않았습니다(`.gitignore`의 `data/`). 같은 이유로 노트북과 그림에는 상품 사진을 싣지 않고 사진에서 계산한 숫자만 보여 줍니다.

| 샘플 기준 | 값 |
| --- | --- |
| 기간 | 2020-06-23 ~ 2020-09-22 (원본 마지막 약 3개월) |
| 상품 | 기간 내 판매량 상위 중 사진이 있는 3,000개 |
| 고객 | 위 상품을 산 고객 중 무작위 30,000명 (시드 42) |
| 결과 | 구매 147,801행, 상품 3,000개, 고객 30,000명, 사진 3,000장 |

| 파일 | 주요 컬럼 | 의미 |
| --- | --- | --- |
| `transactions_sample.csv` | `t_dat`, `customer_id`, `article_id`, `price`, `sales_channel_id` | 한 행 = 고객이 상품 1개를 산 기록. 채널 1=매장, 2=온라인 |
| `articles_sample.csv` | `prod_name`, `product_group_name`, `colour_group_name`, `perceived_colour_value_name`, `detail_desc` 등 25개 | 상품명·상품군·색상·상세 설명 |
| `customers_sample.csv` | `age`, `club_member_status`, `FN`, `Active`, `fashion_news_frequency` 등 7개 | 고객 나이·회원 상태·뉴스 구독 |
| `images/{article_id}.jpg` | 1166×1750 컬러 사진 | 상품 사진 |

세 표를 합친 분석 표는 147,801행 × 35컬럼이고, 수치(`price`, `age`)·범주(상품군, 색상, 채널)·날짜(`t_dat`)·텍스트(상품명, 설명)·이미지(배열) 다섯 유형이 모두 들어 있습니다. **`price`는 원본이 실제 금액을 변환해 둔 값**(중앙값 0.0237)이라 통화 단위가 아닌 상대 크기로만 해석합니다.

분석 중에 `name_word_count`(상품명 단어 수), `desc_length`(설명 글자 수), `image_mean`·`image_std`(사진 밝기·명암 대비), 보너스로 `image_edge`(윤곽 세기)와 `image_hist_1~4`(밝기 4구간 비율)를 추가합니다.

## 빠른 시작

Windows PowerShell 기준이며 명령은 `A1-1` 폴더에서 실행합니다. Python 3.8 이상이 필요합니다(3.15.2에서 확인).

1. 가상환경을 만들고 라이브러리를 설치합니다.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

2. 데이터를 준비합니다. Kaggle에서 대회 규칙에 동의한 뒤, 대회 Code 탭에서 비공개 노트북을 만들고 [scripts/make_hm_sample.py](scripts/make_hm_sample.py)의 내용을 붙여 넣어 실행합니다(약 6분). 만들어진 `/kaggle/working/hm_sample.zip`(약 720MB)을 내려받아 `data/raw/`에 압축을 풉니다.

```powershell
Expand-Archive $HOME\Downloads\hm_sample.zip -DestinationPath data\raw
```

3. 노트북을 위에서부터 끝까지 실행하고 실행 기록을 남깁니다. `--fresh`는 이미지 캐시를 지우고 사진을 새로 읽습니다.

```powershell
.venv\Scripts\python scripts\run_notebook.py --fresh
```

이 스크립트는 nbconvert로 노트북을 새 커널에서 실행해 결과를 노트북에 저장하고, 실행 시각·소요 시간·라이브러리 버전·셀별 오류 수·저장된 그림·핵심 결과 수치를 [outputs/run_log.txt](outputs/run_log.txt)에 기록합니다. 셀에 오류가 있으면 종료 코드 1로 끝납니다. 성공하면 `outputs/figures/`에 PNG 9개가 생기고, 로그에 `F 점수별 고객 수: {1: 16452, 2: 6837, 3: 3215, 4: 2385, 5: 1111}`가 찍힙니다. 캐시를 지운 첫 실행은 약 30초 걸리고, 줄인 이미지 배열을 `data/processed/`에 저장해 두므로 다음 실행부터는 사진 읽기를 건너뜁니다. `.venv\Scripts\jupyter notebook`으로 열어 `Run All`을 해도 됩니다.

## 사용법

노트북 없이 Python에서 파이프라인만 쓸 수도 있습니다. `A1-1` 폴더에서 실행합니다.

```python
import sys
sys.path.insert(0, "src")
from pipeline import DataAnalyzer, load_product_images

analyzer = DataAnalyzer("data/raw")
analyzer.load_data()
analyzer.handle_missing_values("group_median", "club_member_status", ["age"])
analyzer.add_text_features()
article_ids = sorted(analyzer.df["article_id"].unique())
images = load_product_images("data/raw/images", article_ids,
                             cache_path="data/processed/images_96x64.npz")
analyzer.add_image_features(images, article_ids)
analyzer.calculate_rfm()
analyzer.segment_customers()
print(analyzer.summarize_segments())
```

| 주요 인자 | 메서드 | 기본값 | 바꾸면 |
| --- | --- | --- | --- |
| `threshold` | `detect_outliers()`, `clip_outliers()` | 1.5 | 3.0으로 올리면 극단값만 이상치로 잡음 |
| `strategy`, `group_col` | `handle_missing_values()` | `group_median` | `group_mean`, `group_mode`, `constant`, `drop` 선택 |
| `reference_date` | `calculate_rfm()` | 최종 구매일 | 다른 분석 기준일로 Recency 계산 |
| `frequency_edges` | `calculate_rfm()` | `[0, 1, 2, 3, 5, inf]` | `None`이면 F도 R·M처럼 순위 5등분 |
| `max_workers` | `load_product_images()` | 8 | 사진을 동시에 읽을 스레드 수. 1이면 한 장씩 |
| `IMAGE_HEIGHT`, `IMAGE_WIDTH` | `src/pipeline.py` 상수 | 96, 64 | 줄일 이미지 크기. 바꾸면 캐시 파일 이름도 바꿔야 함 |

## 파일 구성

| 경로 | 역할 |
| --- | --- |
| `src/pipeline.py` | `DataAnalyzer` 클래스와 IQR 경계 계산·이미지 읽기·이미지 피처 함수 |
| `notebooks/analysis_report.ipynb` | 단계별 분석·시각화·해석 리포트 (실행 결과 포함) |
| `scripts/make_hm_sample.py` | Kaggle 노트북에서 대회 데이터를 잘라 샘플 zip을 만드는 스크립트 |
| `scripts/run_notebook.py` | 노트북 전체 실행과 실행 기록 저장 |
| `outputs/figures/` | 노트북이 저장한 차트 PNG 9개 |
| `outputs/run_log.txt` | 마지막 노트북 실행 기록 (시각·소요 시간·오류 수·그림·핵심 수치) |
| `requirements.txt` | 필요한 라이브러리와 확인한 버전 |
| `data/` | 샘플 데이터와 이미지 캐시 (저장소에 올리지 않음) |

## 결과 요약

모든 수치는 노트북 실행 결과입니다. 기준일은 최종 구매일 2020-09-22이고, Frequency는 **서로 다른 구매일 수**입니다(주문번호가 없어 같은 날 산 여러 상품을 1회로 셈). Monetary는 변환된 가격의 합계입니다.

| 세그먼트 | 규칙 | 고객 수(비율) | 평균 Recency | 평균 Frequency | 평균 Monetary | 매출 비중 |
| --- | --- | --- | --- | --- | --- | --- |
| VIP | R≥4, F≥4, M≥4 | 2,641 (8.80%) | 10.78일 | 5.72회 | 0.380 | 26.89% |
| Churned | R≤2, F≤2 | 11,204 (37.35%) | 69.50일 | 1.20회 | 0.071 | 21.25% |
| New | R≥4, F≤2 | 7,416 (24.72%) | 13.68일 | 1.40회 | 0.099 | 19.62% |
| Loyal | R≥3, F≥3 | 3,274 (10.91%) | 21.97일 | 3.37회 | 0.202 | 17.73% |
| Regular | 나머지 | 4,669 (15.56%) | 36.76일 | 1.35회 | 0.083 | 10.45% |
| At Risk | R≤2, F≥3 | 796 (2.65%) | 58.62일 | 3.41회 | 0.190 | 4.06% |

규칙은 VIP → Loyal → New → At Risk → Churned → Regular 순서로 먼저 맞는 것을 적용합니다. R·M 점수는 고객 순위를 5개 구간으로 나눈 1~5점입니다. F는 고객의 54.8%가 1회 구매라서 순위로 나누면 같은 1회 고객이 다른 점수를 받으므로 방문 횟수로 구간을 정했습니다(1회 1점, 2회 2점, 3회 3점, 4~5회 4점, 6회 이상 5점).

![세그먼트별 고객 수](outputs/figures/07_bar_segment_customers.png)

**상품 사진 피처**: 원본 색 라벨이 Dark인 상품 1,295개의 사진 평균 밝기는 174.0, Light인 559개는 224.8입니다. 사진에서 계산한 숫자가 사람이 붙인 색 라벨과 일치합니다. 어두운 사진의 상품이 조금 더 비싸지만(Spearman -0.20, 밝기 하위 25% 평균 가격 0.0282 vs 상위 25% 0.0217), 판매 수량과는 관계가 거의 없습니다(-0.02).

## 비즈니스 인사이트

아래 '기대 효과'는 실행한 뒤 확인할 목표이며, 이 데이터로 효과를 측정한 결과가 아닙니다.

### 인사이트 1. 고객 8.8%가 매출의 27%를 만드는 VIP는 온라인에서 지켜야 한다

- **근거**: VIP 2,641명(8.80%)이 구매 금액의 26.89%를 차지하고, 한 명이 평균 5.72일 방문했습니다. 고객 전체로도 상위 10%가 37.9%를 냅니다. VIP의 온라인 구매 비율은 63.9%로 다른 그룹(54.7~58.6%)보다 높습니다. R×F 히트맵에서 F 5점 칸의 평균 금액은 0.373~0.533으로 F 1점 칸(0.058~0.073)의 5배가 넘습니다(`08_heatmap_rf_monetary.png`).
- **실행**: 대상은 VIP 2,641명입니다. 온라인몰·앱에서 신상품 선공개와 무료 배송 등급을 주고, 마지막 구매 후 21일(VIP 평균 Recency 10.8일의 약 2배)이 지나면 최근 구매 상품군 기반 개인화 추천을 보냅니다. 기대 효과는 VIP의 다음 분기 재방문율 유지이며, 30일 안 재방문 비율로 측정합니다.
- **검증**: 3개월 샘플이라 VIP가 1년 내내 VIP인지, 이탈하면 매출이 얼마나 줄어드는지(LTV)는 알 수 없습니다. 원본 대회 데이터의 2018~2020년 전체 이력으로 같은 고객을 추적해야 합니다.

### 인사이트 2. 최근 첫 구매 고객(New)을 두 번째 방문으로 이끌어야 한다

- **근거**: New 7,416명(24.72%)은 최근(Recency 중앙값 14일) 1~2회 산 고객이고, 이 중 39.5%만 2회째입니다. 방문 횟수가 1회에서 2회로 늘면 평균 금액이 0.063에서 0.127로 두 배가 되고, 고객 단위 Frequency와 Monetary의 Spearman 상관은 0.656입니다(`09_scatter_rfm_segments.png`).
- **실행**: 대상은 New 7,416명입니다. 첫 구매 후 7일 안에 같은 상품군의 다른 색상·코디 상품을 추천하고 2번째 주문에 쓸 기한 있는 쿠폰을 보냅니다. 기대 효과는 New → Loyal 전환이며, 첫 구매 후 30일 안 2회째 방문 비율로 측정합니다.
- **검증**: 상관은 인과가 아니므로 방문을 늘리면 금액이 늘어난다는 보장은 없습니다. 원래 많이 사는 고객이 자주 오는 것일 수 있습니다. 쿠폰 효과는 New 고객을 무작위로 나눈 A/B 테스트로 확인해야 합니다.

### 인사이트 3. 8월 중순부터 비싼 상품으로 시즌이 바뀌므로 가을 상품을 8월 초에 준비한다

- **근거**: 상품 1개당 평균 가격은 7월~8월 초 0.022~0.023이다가 8/17 주부터 오르기 시작해 9/14 주에 0.0321로 약 1.5배가 됐습니다. 같은 기간 주별 판매 수량은 12,686개(6/29 주)에서 8,000개(9/14 주)로 줄었지만, 주별 매출 합계는 8/24 주부터 다시 늘었습니다(`06_line_weekly_sales.png`). 판매 수량의 60.3%는 상의·하의입니다(`05_bar_product_group.png`).
- **실행**: 대상은 VIP·Loyal 5,915명(매출의 44.62%)입니다. 8월 첫째 주에 가을 신상품(상의·하의 중심)을 먼저 공개하고 사전 예약 혜택을 줍니다. 기대 효과는 시즌 전환기 매출 확보와 인기 가을 상품의 품절 감소입니다.
- **검증**: 3개월 데이터라 시즌 변화를 한 번만 봤고, 가격 상승이 가을 상품 때문인지는 상품 출시일 데이터로 확인해야 합니다. 원본의 2019년 같은 기간(6~9월) 구매 기록을 비교하면 매년 반복되는 패턴인지 알 수 있습니다.

## 분석 과정 요약

| 단계 | 처리 | 결과 |
| --- | --- | --- |
| 결측치 | FN·Active 빈칸 → 0, 회원 상태·뉴스 빈도는 그룹 최빈값, 나이는 회원 상태별 중앙값, 설명은 같은 상품코드 최빈값. 나이의 그룹 키인 회원 상태를 먼저 채움 | 나이 528행·설명 43행 등 대치, 남은 결측 0 |
| 이미지 | JPG를 `(96, 64, 3)`으로 줄여 `(3000, 96, 64, 3)`로 쌓고, 흑백 변환 후 `axis=(1, 2)`로 평균·표준편차 | 반복문 계산과의 최대 차이 0.0 |
| 이상치 | IQR 1.5배 경계로 자르기(clipping), 분포·상관 분석에만 사용 | price 3,476행(2.35%), 상품 판매량 205개(6.83%) |
| 상관 | 상품 단위 Pearson(원본)과 Spearman(처리 후) 비교 | 설명 길이-가격 0.49, 사진 밝기-가격 -0.20, 사진 밝기-판매량 -0.02 |

## 한계와 개선 방향

- 기간 3개월, 판매량 상위 3,000개 상품, 고객 3만 명만 잘라 낸 샘플입니다. 잘 팔린 상품끼리만 비교해 판매량과 다른 변수의 상관이 약하게 나올 수 있습니다(선택 편향).
- 가격이 변환된 값이라 실제 매출 규모는 알 수 없습니다.
- 주문번호가 없어 Frequency를 구매일 수로 셌습니다. 같은 날 매장과 온라인에서 따로 산 경우도 1회입니다.
- 세그먼트 규칙의 점수 경계는 분석자가 정한 기준입니다. 경계를 바꾸면 그룹 크기가 달라집니다.
- 이미지 피처는 밝기·대비·윤곽만 담고 옷의 종류나 모양은 모릅니다.
- **그룹별 대치는 분산을 줄이고 그룹 차이를 과장할 수 있습니다.** 채운 나이 528행은 모두 그룹 중앙값(30세 423행, 35세 105행) 하나로 들어가, PRE-CREATE 그룹의 나이 표준편차가 13.13에서 12.77로 약 2.7% 줄었습니다. 관측값 기준 ACTIVE와 PRE-CREATE의 평균 나이 차이는 3.5세인데, 채운 행끼리는 중앙값 차이인 5세로 고정됩니다. 이번에는 대치 비율이 0.36%라 영향이 작지만, 비율이 높은 데이터라면 대치 전 관측값으로 분포·그룹 비교를 따로 확인하고 '대치 여부' 표시 컬럼을 함께 남겨야 합니다(노트북 2절).

## 대용량 이미지 처리 설계

사진 읽기는 이 파이프라인에서 가장 오래 걸리는 단계입니다(3,000장을 한 장씩 읽으면 38.1초). 상품이 수만 장으로 늘어날 때를 대비한 방법과 적용 여부를 정리했습니다. 측정값은 12코어 Windows PC에서 같은 3,000장으로 잰 것입니다.

| 방법 | 내용 | 적용 여부·근거 |
| --- | --- | --- |
| 스레드 병렬 읽기 | `ThreadPoolExecutor`로 파일 읽기·JPG 해독을 동시에 진행. 해독은 GIL을 풀고 C 코드로 돌아 스레드로도 빨라진다 | 적용(`max_workers=8`): 38.1초 → 16.2초, 결과 배열은 한 장씩 읽은 것과 완전히 같음 |
| 캐시 | 줄인 배열 `(3000, 96, 64, 3)`, 약 55MB를 `.npz`로 저장 | 적용: 두 번째 실행부터 사진 읽기 생략 |
| 프로세스 병렬 | `ProcessPoolExecutor`로 CPU 코어마다 별도 프로세스 | 미적용: 해독이 이미 GIL 밖에서 돌아 스레드로 충분하고, 프로세스는 결과 배열을 주고받는 비용이 더 든다. 해독 외 파이썬 계산이 커지면 검토 |
| 배치(청크) 처리 | 1,000장씩 읽어 피처만 계산하고 배열은 버림. 피처는 사진당 숫자 7개라 상품 수가 늘어도 메모리가 거의 늘지 않는다 | 미적용: 3,000장은 55MB라 한 번에 올려도 된다. 원본 크기 그대로 쌓으면 1장 약 6MB, 10만 장 약 600GB라 수만 장 이상에서는 필요 |
| 샘플링 | 판매량 구간별로 일정 수만 뽑아 피처 분포를 먼저 확인 | 탐색 단계에서 유효. 단, 상품별 피처를 구매 행에 붙이려면 결국 전 상품을 계산해야 한다 |

## 머신러닝 확장 설계

이 미션은 예측 모델을 요구하지 않지만, 이후 머신러닝 미션에서 이 데이터를 쓸 때의 설계를 정리했습니다. 수치는 현재 샘플로 확인한 값입니다.

- **목표(타깃)**: 고객이 다음 30일 안에 다시 사는가(재구매 여부, 0/1). 2020-08-23까지 구매한 고객 24,186명 중 29.4%가 2020-08-24 ~ 09-22에 다시 샀습니다.
- **분할**: 시간 기준. 피처는 기준일 이전(06-23 ~ 08-23) 기록으로만 만들고, 타깃은 기준일 이후 기록으로만 정합니다. 기준일 이후 정보가 피처에 섞이면 미래를 보고 맞히는 누수가 됩니다. 고객을 무작위로 나누는 대신 기준일을 한 주씩 옮기며 여러 번 검증합니다.

| 피처 | 만드는 방법 | 전처리 |
| --- | --- | --- |
| Recency, Frequency, Monetary | 기준일까지의 기록으로 `calculate_rfm(reference_date=기준일)` | 수치. Monetary는 로그 변환 후 표준화 |
| 온라인 구매 비율 | 고객별 `sales_channel_id == 2` 비율 | 수치(0~1) 그대로 |
| 나이 | `age` (회원 상태별 중앙값 대치) | 수치 + '나이 대치 여부' 0/1 컬럼 추가 |
| 회원 상태, 뉴스 수신 빈도 | `club_member_status`, `fashion_news_frequency` | 범주 → 원-핫 인코딩 |
| 상품군 구성 | 고객이 산 상품 중 상의·하의·수영복 등 비율 | 수치(0~1) |
| 산 상품의 사진·설명 피처 평균 | 고객이 산 상품의 `image_mean`, `image_std`, `desc_length` 평균 | 수치 → 표준화. 상관이 −0.96인 `image_mean`·`image_std`는 하나만 사용 |

표준화·대치에 쓰는 평균·중앙값은 학습 구간 데이터로만 계산하고, 같은 값을 검증 구간에 그대로 적용합니다.

## 학습 자료

- [기초·핵심 지식](docs/basic_knowledge.md)
- [코드 해설](docs/code_translation.md)

## 검증

| 요구사항 (원문 4장) | 구분 | 구현 위치 | 상태·증거 |
| --- | --- | --- | --- |
| 1,000건·8컬럼 이상, 3유형 이상 | 필수 | `load_data()` | 충족: 147,801행 × 35컬럼, 5유형 |
| `info`·`describe`·`head` 해석 | 필수 | 노트북 1절 | 충족: 수치 근거·시사점 포함 |
| `DataAnalyzer`와 메서드 4개, 파라미터 인자화 | 필수 | `src/pipeline.py` | 충족: `load_data`, `handle_missing_values`, `detect_outliers`, `calculate_rfm` |
| 이미지 평균·표준편차, 반복문 없이 | 필수 | `calculate_image_features()` | 충족: `axis=(1, 2)`, 반복문 결과와 차이 0.0 |
| 텍스트 단어 수·길이 | 필수 | `add_text_features()` | 충족 |
| 그룹별 결측 대치 1가지 이상 | 필수 | `handle_missing_values()` | 충족: group_median·group_mode |
| IQR 함수 구현, 처리 전후 시각화 | 필수 | `calculate_iqr_bounds()`, 그림 01 | 충족 |
| 평균·중앙값·표준편차·사분위수, 상관 2쌍 이상 | 필수 | `summarize_numeric()`, 노트북 6절 | 충족: 6쌍 |
| 6종 차트, 제목·축 레이블 | 필수 | 그림 01~09 | 충족: 히스토그램·박스플롯·막대·히트맵·산점도·라인 |
| RFM 4그룹 이상 | 필수 | `segment_customers()` | 충족: 6그룹 |
| README 인사이트 3개(근거·실행·검증) | 필수 | 이 문서 | 충족: 3개 |
| 이미지 히스토그램·엣지 피처 | 보너스 1 | `calculate_image_features()` | 구현: `image_edge`, `image_hist_1~4` |
| 코호트 분석, Plotly | 보너스 2·3 | - | 미구현 |

- 노트북 실행 증거는 [outputs/run_log.txt](outputs/run_log.txt)입니다. 이미지 캐시를 지운 상태(`--fresh`)에서 새 커널로 실행했고, 코드 셀 28개가 모두 실행되어 오류·stderr 출력 0건, 소요 시간 29.5초, 그림 9개 저장을 기록했습니다. 로그 끝의 nbconvert 출력에 나오는 `RuntimeWarning`·`WARNING` 두 줄은 Windows에서 Jupyter 커널 통신 방식에 대해 나오는 안내이며 노트북 셀의 오류가 아닙니다.
- 6종 차트 9개 모두 제목과 x·y축 레이블이 있습니다. 박스플롯의 x축에는 처리 전후 행 수를 적었습니다.
- 사용 라이브러리는 NumPy·Pandas·Matplotlib·Seaborn과 표준 라이브러리(pathlib, shutil, concurrent.futures)뿐입니다. JPG는 미션이 허용한 `imread()`(`matplotlib.pyplot.imread`)로 읽습니다. Matplotlib이 JPG를 해독할 때 내부적으로 Pillow를 쓰지만, 코드에서 Pillow를 직접 부르지 않고 크기 조절·흑백 변환·통계는 NumPy 배열 연산으로 직접 합니다. OpenCV·scikit-learn·자동 EDA 라이브러리는 쓰지 않았습니다.
- `scripts/make_hm_sample.py`는 Kaggle 노트북에서 실제로 실행한 추출 코드를 함수 단위로 정리한 것입니다. 정리 후 버전을 Kaggle에서 다시 실행해 보지는 않았습니다.
- 차트에는 한글 제목을 썼습니다. Windows(맑은 고딕)·macOS(AppleGothic)에서는 한글 글꼴을 자동으로 고르지만, 한글 글꼴이 없는 환경에서는 글자가 네모로 보일 수 있습니다.
