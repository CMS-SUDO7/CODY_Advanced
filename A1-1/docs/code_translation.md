# A1-1 코드 편: 코드 해설

> 쇼핑몰에서 누가 자주 오고 많이 사는지 분석해서 단골 찾기
>
> 이 문서는 **코드**를 다뤄요. "어느 줄이 무엇을 하고, 데이터가 어떻게 바뀌는가"를 따라가는 게 목표예요.
> 개념 설명은 짝꿍 문서인 [개념 편](basic_knowledge.md)에 있어요.
>
> 문서 상태: AI 사전평가 반영 (2026-11-24)

---

## 목차

| 장 | 내용 | 이 장을 읽고 나면 |
| --- | --- | --- |
| [0](#0-이-문서-사용법) | 이 문서 사용법 | 어떤 순서로 읽을지 알아요 |
| [1](#1-전체-구조) | 전체 구조 | 파일 네 개가 각각 무슨 일을 하는지 알아요 |
| [2](#2-처리-흐름-따라가기) | 처리 흐름 따라가기 | 데이터가 처음부터 끝까지 어떻게 바뀌는지 설명할 수 있어요 |
| [3](#3-주요-함수메서드의-입력과-결과) | 함수·메서드의 입력과 결과 | 어떤 메서드가 `self.df`를 바꾸는지 알아요 |
| [4](#4-작은-입력으로-따라가-보기) | 작은 입력으로 따라가 보기 | 손으로 계산해 보며 원리를 확인해요 |
| [5](#5-줄별-해설-srcpipelinepy) | 줄별 해설: `src/pipeline.py` | 핵심 코드를 한 줄씩 이해해요 |
| [6](#6-줄별-해설-scriptsmake_hm_samplepy) | 줄별 해설: `scripts/make_hm_sample.py` | 샘플 데이터를 만든 과정을 알아요 |
| [7](#7-줄별-해설-scriptsrun_notebookpy) | 줄별 해설: `scripts/run_notebook.py` | 실행 기록을 남기는 방법을 알아요 |
| [8](#8-줄별-해설-notebooksanalysis_reportipynb) | 줄별 해설: 노트북 | 노트북 셀마다 무엇을 하는지 알아요 |

---

## 0. 이 문서 사용법

### 읽는 순서

1. **1장, 2장**을 먼저 읽어요. 2장은 전체 흐름을 코드 조각과 함께 보여 주는 '지도'예요. 평가에서 "처리 과정을 코드로 설명해 보세요"라는 질문에 바로 쓸 수 있어요.
2. **4장**에서 작은 예시를 손으로 따라 계산해 봐요. 숫자가 어떻게 바뀌는지 직접 보면 오래 기억에 남아요.
3. **5장**은 핵심 파일인 `pipeline.py`의 줄별 해설이에요. 2장에서 궁금했던 줄을 찾아 읽어요.
4. **6 ~ 8장**은 필요할 때 찾아보는 참고 자료예요.

### 표시 기호

| 표시 | 뜻 |
| --- | --- |
| `> [!TIP]` 상자 | 꼭 기억해야 할 핵심 |
| `> [!WARNING]` 상자 | 실수하기 쉬운 부분 |
| **▶ 정답 보기** | 클릭하면 확인 질문의 정답이 열려요 |
| 원본 줄 | 실제 파일의 줄 번호예요. 에디터에서 그 줄로 바로 이동할 수 있어요 |

---

## 1. 전체 구조

이 프로젝트의 파일은 역할이 분명하게 나뉘어 있어요. 한마디로 **"계산은 `pipeline.py`, 보여 주기는 노트북"**이에요.

| 파일 | 역할 | 실행 방식 |
| --- | --- | --- |
| `scripts/make_hm_sample.py` | Kaggle 대회 데이터(34.56GB)에서 샘플 zip을 만들어요 | Kaggle 노트북 셀에 붙여 넣어 한 번 실행 |
| `src/pipeline.py` | `DataAnalyzer` 클래스와 이미지·IQR 도우미 함수가 있어요. 계산만 하고 그림은 그리지 않아요 | 직접 실행하지 않고 노트북이 import |
| `notebooks/analysis_report.ipynb` | 클래스를 순서대로 호출하고 표·그림·해석을 보여 줘요 | `notebooks/`에서 위에서부터 끝까지 실행 |
| `scripts/run_notebook.py` | 노트북을 nbconvert로 실행하고 실행 기록(`outputs/run_log.txt`)을 남겨요 | `A1-1`에서 `python scripts\run_notebook.py --fresh` |

```mermaid
flowchart LR
    K[Kaggle 대회 데이터] -->|make_hm_sample.py| CSV[구매·상품·고객 CSV]
    K -->|make_hm_sample.py| JPG[상품 사진 3,000장]
    CSV --> L[load_data<br/>세 표 merge]
    L --> M[handle_missing_values]
    M --> T[add_text_features]
    JPG --> I["load_product_images<br/>(3000,96,64,3)"] --> G["to_grayscale<br/>(3000,96,64)"] --> F["calculate_image_features<br/>axis=(1,2)"]
    T --> A[add_image_features<br/>상품 ID로 merge]
    F --> A
    A --> O[detect_outliers / clip_outliers<br/>summarize_numeric / summarize_articles]
    A --> R[calculate_rfm] --> S[segment_customers] --> SS[summarize_segments]
```

### 사용한 모듈/라이브러리

| 모듈 | 사용 위치 | 용도 |
| --- | --- | --- |
| `pathlib.Path` (표준) | 세 파일 모두 | 운영체제와 무관한 경로 다루기, 폴더 만들기 |
| `shutil` (표준) | `make_hm_sample.py`, `run_notebook.py` | 사진 복사, zip 만들기, 폴더 지우기 |
| `concurrent.futures` (표준) | `pipeline.py` | `ThreadPoolExecutor`로 사진 여러 장을 동시에 읽기 |
| `subprocess`, `json`, `platform`, `time`, `datetime`, `importlib.metadata` (표준) | `run_notebook.py` | nbconvert 실행, 노트북 JSON 읽기, 환경·시각·버전 기록 |
| `sys` (표준) | 노트북, `run_notebook.py` | 모듈 검색 경로에 `src` 추가, 현재 Python 경로·명령줄 인자·종료 코드 |
| `numpy` | 세 파일 모두 | 이미지 배열 쌓기·흑백 변환·axis 통계, 난수, 조건 선택 |
| `pandas` | 세 파일 모두 | CSV 로드, merge, 결측·그룹·집계·상관, 분위수 점수 |
| `matplotlib.pyplot` | `pipeline.py`, 노트북 | `imread`로 JPG 읽기, 그림 칸 만들기·저장 |
| `matplotlib.font_manager` | 노트북 | 설치된 한글 글꼴 찾기 |
| `seaborn` | 노트북 | 히스토그램·박스플롯·막대·히트맵·산점도 |

---

## 2. 처리 흐름 따라가기

이 장은 데이터가 **처음 읽힐 때부터 6개 그룹으로 나뉠 때까지** 어떻게 바뀌는지 코드와 함께 따라가요. 줄 하나하나보다 **흐름**을 잡는 게 목표예요.

### 2-0. 흐름 지도

> [!TIP]
> 전체 흐름을 한 문장으로 말하면 이래요.
> **섞인 데이터를 숫자 표로 만들고(① ~ ⑤), 분석 단위를 바꿔 가며 보고(⑥), 고객 단위로 묶어 점수를 매긴 뒤(⑦), 그룹을 나눠 전략의 근거를 만든다(⑧).**

| 단계 | 하는 일 | 주요 메서드 | 데이터 모양 | 노트북 절 |
| --- | --- | --- | --- | --- |
| ① | 표 3개를 하나로 합치기 | `load_data()` | 구매 147,801행 × 35컬럼 | 1절 |
| ② | 빈칸 채우기 | `handle_missing_values()` | 행 수 그대로, 결측 0 | 2절 |
| ③ | 글 → 숫자 | `add_text_features()` | 컬럼 +2 | 3절 |
| ④ | 사진 → 숫자 | `load_product_images()` → `add_image_features()` | `(3000, 96, 64, 3)` → 컬럼 +7 | 3절 |
| ⑤ | 이상치 찾기·자르기 | `detect_outliers()`, `clip_outliers()` | 원본 그대로, 자른 사본 따로 | 4절 |
| ⑥ | 통계·상관 (단위 바꾸기) | `summarize_numeric()`, `summarize_articles()`, `calculate_weekly_sales()` | 상품 3,000행, 주별 표 | 5 ~ 7절 |
| ⑦ | 고객 점수 매기기 | `calculate_rfm()` | **고객 30,000행** | 8절 |
| ⑧ | 그룹 나누기·요약 | `segment_customers()`, `summarize_segments()` | 6개 그룹 | 8절 |

① ~ ⑤가 **전처리**, ⑥ ~ ⑧이 **분석**이에요.

### 2-1. ① 로드: 표 3개를 하나로 합치기

**`load_data()` · 157줄**

```python
id_types = {"article_id": str, "customer_id": str}
transactions = pd.read_csv(..., dtype=id_types, parse_dates=["t_dat"])
articles = pd.read_csv(..., dtype=id_types)
customers = pd.read_csv(..., dtype=id_types)

df = transactions.merge(articles, on="article_id", how="left")
df = df.merge(customers, on="customer_id", how="left")
```

**포인트**

- `merge`는 SQL의 JOIN과 같아요. **구매 기록을 기준(`how="left"`)**으로 상품 정보와 고객 정보를 옆에 붙여요. 구매 행은 하나도 잃지 않아요.
- ID를 `str`로 읽는 이유는 `0108775015`의 **앞자리 0**이 사라지지 않게 하기 위해서예요. 숫자로 읽으면 `108775015`가 되어 상품 정보와 연결이 안 돼요.
- `parse_dates`로 구매일을 **날짜형**으로 읽어요. 그래야 나중에 날짜끼리 빼서 Recency를 계산할 수 있어요.

### 2-2. ② 결측치: 그룹별로 빈칸 채우기

**`handle_missing_values()` · 188줄, `_group_statistic()` · 227줄**

```python
# 행마다 '자기 그룹의 중앙값'을 담은 Series를 만들고
group_values = self.df.groupby(group_col)[column].transform("median")
# 빈칸만 그 값으로 채워요
self.df[column] = self.df[column].fillna(group_values)
```

노트북에서는 이렇게 불러요(셀 11).

```python
analyzer.handle_missing_values(strategy="constant", columns=["FN", "Active"], fallback_value=0)
analyzer.handle_missing_values(strategy="group_mode", group_col="Active",
                               columns=["club_member_status"], fallback_value="UNKNOWN")
analyzer.handle_missing_values(strategy="group_median", group_col="club_member_status",
                               columns=["age"])
```

**포인트**

- 핵심은 **`transform`**이에요. `agg`(또는 `.median()`)는 그룹 수만큼 행이 줄어들지만, `transform`은 **원래 행 수 그대로** "이 행이 속한 그룹의 중앙값"을 펼쳐 줘요. 그래서 `fillna`에 바로 넣을 수 있어요.

```text
club_member_status  age          transform("median")*  fillna 결과
ACTIVE              24           30                    24
ACTIVE              NaN    →     30              →     30   ← 채워짐
PRE-CREATE          NaN          35                    35   ← 채워짐
PRE-CREATE          40           35                    40
```

\* 노트북 셀 11의 실제 결과인 그룹별 중앙값(ACTIVE 30세, PRE-CREATE 35세)을 그대로 쓴 예시예요. 표에 보이는 몇 행이 아니라 그룹 전체로 계산한 값이에요.

- 그룹 전체가 비어 있어 그룹 통계로도 못 채운 칸은 `_fill_remaining()`이 마무리해요.
- `strategy`, `group_col`, `fallback_value`를 **인자**로 받으니까, 코드를 고치지 않고 전략을 바꿀 수 있어요.
- **순서**가 중요해요. 나이의 그룹 키인 `club_member_status`를 먼저 채워야 나이도 그룹 기준으로 채울 수 있어요.

### 2-3. ③ 텍스트 → 숫자

**`add_text_features()` · 260줄**

```python
self.df["name_word_count"] = names.str.split().str.len()   # 단어 수
self.df["desc_length"]     = descriptions.str.len()        # 글자 수
```

**포인트**

- `.str`도 벡터 연산이에요. for문 없이 147,801행을 한 번에 처리해요.
- `str.split()`은 단어 리스트를 만들고, 그다음 `str.len()`은 리스트의 길이(단어 수)를 세요. 'Pascal Top' → `['Pascal', 'Top']` → 2.

### 2-4. ④ 사진 → 숫자 (가장 중요한 부분)

이 단계는 **배열 모양(shape)이 어떻게 바뀌는지** 따라가면 쉽게 이해돼요.

| 순서 | 코드 위치 | shape | 무슨 일이 일어났나요? |
| --- | --- | --- | --- |
| (a) | `read_image_resized()` 64줄 | `(1750, 1166, 3)` | JPG 한 장을 배열로 읽었어요 |
| (b) | 같은 함수 65 ~ 67줄 | `(96, 64, 3)` | 같은 간격의 행·열만 골라 줄였어요 |
| (c) | `load_product_images()` 94줄 | `(3000, 96, 64, 3)` | 3,000장을 쌓았어요 (사진 번호 축이 생김) |
| (d) | `to_grayscale()` 112줄 | `(3000, 96, 64)` | RGB 3개를 밝기 하나로 바꿨어요 (색 축이 사라짐) |
| (e) | `calculate_image_features()` 123 ~ 124줄 | `(3000,)` | 세로·가로 축을 없애 사진마다 숫자 하나를 남겼어요 |
| (f) | `add_image_features()` 286줄 | 구매 표에 컬럼 +7 | 상품 ID로 구매 표에 붙였어요 |

```python
# (a)(b) 한 장 읽고 줄이기: (1750, 1166, 3) → (96, 64, 3)
image = plt.imread(path)
rows = np.linspace(0, 1749, 96).round().astype(int)   # 남길 행 번호 96개
cols = np.linspace(0, 1165, 64).round().astype(int)   # 남길 열 번호 64개
small = image[rows][:, cols, :3]                      # 인덱싱만으로 축소

# (c) 3,000장 쌓기: → (3000, 96, 64, 3)
#     파일 읽기는 스레드 8개가 나눠 맡고, 결과는 .npz 캐시로 저장해요
images = np.stack(resized)

# (d) 흑백 변환: (3000, 96, 64, 3) @ (3,) → (3000, 96, 64)
gray = images.astype(np.float64) @ np.array([0.299, 0.587, 0.114])

# (e) 사진별 통계: axis=(1, 2)로 세로·가로를 없애요 → (3000,)
image_mean = gray.mean(axis=(1, 2))           # 사진별 밝기
image_std  = gray.std(axis=(1, 2))            # 사진별 명암 대비
edge = np.abs(np.diff(gray, axis=2))          # 옆 픽셀과의 차이 → 윤곽

# (f) 상품 ID와 묶어 표로 만든 뒤 구매 표에 붙여요
self.df = self.df.merge(image_features, on="article_id", how="left")
```

**포인트**

- 파일 읽기 (a) ~ (c)만 어쩔 수 없이 한 장씩 해요. **계산 (d) ~ (e)는 for문 없이 배열 연산 몇 줄**로 끝나요. 이게 과제 목표 ①의 핵심이에요.
- (d)의 `@`는 마지막 축(RGB 3개)과 가중치 3개를 곱해서 더하는 연산이에요. 사진 3,000장 × 6,144픽셀(96 × 64)을 한 번에 처리해요.
- (e)의 `axis=(1, 2)`는 "세로 축과 가로 축을 없애라"는 뜻이에요. 남는 건 사진 번호 축 하나라서 사진마다 숫자 하나가 나와요.
- (f) 사진은 **상품마다 한 번만** 계산하고 merge로 붙여요. 같은 상품이 100번 팔려도 다시 계산하지 않아요.

> [!WARNING]
> merge 뒤에는 **행 수가 그대로인지** 꼭 확인하세요. 이미지 피처 표에 같은 상품 ID가 두 번 있으면 그 상품의 구매 행이 두 배로 늘어나요.

### 2-5. ⑤ 이상치: IQR로 찾고, 사본에서만 자르기

**`calculate_iqr_bounds()` · 42줄, `detect_outliers()` · 292줄, `clip_outliers()` · 304줄**

```python
# 경계 계산
q1, q3 = np.nanpercentile(values, [25, 75])
iqr = q3 - q1
lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr

# 찾기: 원본은 건드리지 않아요
is_outlier = ~data[column].between(lower, upper)

# 처리: 사본(copy)에서만 경계값으로 잘라요
clipped = data.copy()
clipped[column] = clipped[column].clip(lower=lower, upper=upper)
```

**포인트**

- `detect_outliers`는 **찾기만** 하고 원본을 바꾸지 않아요.
- `clip_outliers`는 `copy()`한 **사본만** 바꿔요. 그래서 원본 가격은 RFM 계산에 그대로 남아요.
- `threshold=1.5`가 인자라서 3.0으로 바꾸면 극단값만 잡을 수 있어요.
- `data` 인자로 상품 단위 표처럼 **다른 표**에도 같은 로직을 쓸 수 있어요(노트북 셀 20에서 `units_sold`에 적용).

### 2-6. ⑥ 통계·상관: 분석 단위 바꾸기

**`summarize_numeric()` · 321줄, `summarize_articles()` · 338줄, `calculate_weekly_sales()` · 362줄**

```python
# 기술통계
target.mean(), target.median(), target.std(), target.quantile(0.25), target.quantile(0.75)

# 상관
data[columns].corr(method="spearman")

# 상품 단위로 묶기: 147,801행 → 3,000행
self.df.groupby("article_id").agg(units_sold=("article_id", "size"),
                                   avg_price=("price", "mean"))

# 주 단위로 묶기 → 라인 차트
week_start = self.df["t_dat"].dt.to_period("W-SUN").dt.start_time
```

**포인트**

- 같은 데이터를 `groupby`로 **상품 단위, 주 단위**로 바꿔 가며 봐요. 개념 편 2-2절 '분석 단위'를 코드로 옮긴 거예요.
- 사진 피처와 판매량의 상관은 **상품 단위 표**에서 계산해요. 구매 행에서 계산하면 인기 상품의 피처가 수백 번 세어져요.

### 2-7. ⑦ RFM: 구매 표를 고객 표로 바꾸기

**`calculate_rfm()` · 382줄**

```python
reference_date = self.df["t_dat"].max()          # 기준일 = 마지막 구매일

rfm = self.df.groupby("customer_id").agg(
    last_purchase=("t_dat", "max"),
    Frequency=("t_dat", "nunique"),              # 서로 다른 구매일 수
    Monetary=("price", "sum"),
)
rfm["Recency"] = (reference_date - rfm["last_purchase"]).dt.days
```

`groupby("customer_id")`를 하는 순간 **147,801행이 고객 30,000행으로** 바뀌어요.

점수는 두 가지 방법으로 매겨요.

```python
# R, M: 순위로 5등분 (qcut). R은 작을수록 좋으니 레이블을 5 → 1로 뒤집어요
ranks = values.rank(method="first")             # 동점에도 다른 순위 → qcut 오류 방지
pd.qcut(ranks, q=5, labels=[5, 4, 3, 2, 1])

# F: 미리 정한 경계로 나누기 (cut). 1회 고객이 절반이 넘어서 순위로 나누면 불공평해요
pd.cut(freq, bins=[0, 1, 2, 3, 5, np.inf], labels=[1, 2, 3, 4, 5])
```

| 함수 | 나누는 방법 | 결과 |
| --- | --- | --- |
| `pd.qcut` | 사람 수가 같아지게 | 구간마다 약 6,000명 |
| `pd.cut` | 정해 둔 경계값으로 | 1회 고객 16,452명이 모두 1점 |

### 2-8. ⑧ 세그먼트: 점수로 그룹 나누기

**`segment_customers()` · 442줄, `summarize_segments()` · 468줄**

```python
is_vip   = (r >= 4) & (f >= 4) & (m >= 4)
is_loyal = (r >= 3) & (f >= 3)
is_new   = (r >= 4) & (f <= 2)
...
self.rfm["Segment"] = np.select(
    [is_vip, is_loyal, is_new, is_at_risk, is_churned],
    ["VIP", "Loyal", "New", "At Risk", "Churned"],
    default="Regular",
)
```

**포인트**

- 조건 비교도 30,000명에게 한 번에 적용하는 **벡터 연산**이에요. if문을 반복하지 않아요.
- `np.select`는 **앞의 조건부터** 확인해요. VIP 조건을 만족하는 고객은 Loyal 조건도 만족하지만, VIP가 앞에 있으니 VIP가 돼요.
- `summarize_segments()`가 그룹별 고객 수, 평균 R·F·M, 매출 비중을 계산해요. 이 숫자가 README 인사이트의 **근거**가 돼요.

> [!TIP]
> 평가에서 "코드로 처리 흐름을 설명해 보세요"라고 하면, 2-0절의 표를 떠올리며 이렇게 말하면 돼요.
>
> "`load_data`로 표 3개를 합치고, `handle_missing_values`로 그룹별 중앙값과 최빈값으로 빈칸을 채웠습니다. 텍스트는 단어 수와 글자 수로, 사진은 `(3000, 96, 64, 3)` 배열로 쌓은 뒤 `@`로 흑백 변환하고 `mean(axis=(1, 2))`로 사진별 밝기를 구해 컬럼으로 붙였습니다. IQR로 이상치를 찾되 분석용 사본에서만 잘랐고, 마지막으로 `groupby("customer_id")`로 고객 단위 RFM을 계산해 `np.select`로 6개 그룹으로 나눴습니다."


---

## 3. 주요 함수·메서드의 입력과 결과

> [!WARNING]
> 'self.df 변경' 열이 '예'인 메서드는 조심하세요. 같은 셀을 두 번 실행하면 이미 바뀐 데이터에 한 번 더 적용돼요.

| 이름 | 입력 | 반환 | self.df 변경 |
| --- | --- | --- | --- |
| `calculate_iqr_bounds(values, multiplier)` | 수치 Series, 배수 | `(lower, upper)` | 해당 없음 |
| `read_image_resized(path, height, width)` | JPG 경로 | `(96, 64, 3)` uint8 배열 | 해당 없음 |
| `load_product_images(image_dir, article_ids, cache_path, max_workers)` | 폴더, 상품 ID 목록, 캐시 경로, 스레드 수 | `(N, 96, 64, 3)` 배열 | 해당 없음 (캐시 파일을 저장할 수 있음) |
| `to_grayscale(images)` | `(N, H, W, 3)` | `(N, H, W)` 실수 배열 | 해당 없음 |
| `calculate_image_features(gray_images)` | `(N, H, W)` | 피처 이름 → 길이 N 배열 사전 | 해당 없음 |
| `load_data()` | (생성 때 받은 폴더) | 147,801×35 표 | 예: 새로 만듦 |
| `summarize_missing()` | 없음 | 결측 있는 컬럼 표 | 아니오 |
| `handle_missing_values(strategy, group_col, columns, fallback_value)` | 전략 등 | `{컬럼: 처리 건수}` | 예: 결측 채움(또는 행 삭제) |
| `add_text_features(name_col, desc_col)` | 텍스트 컬럼 | 없음 | 예: 컬럼 2개 추가 |
| `add_image_features(images, article_ids, article_col)` | 이미지 배열, ID 목록 | 상품별 피처 표 (3,000행) | 예: 컬럼 7개 추가 |
| `detect_outliers(column, threshold, data)` | 컬럼, 배수, 표(선택) | `(이상치 행, lower, upper)` | 아니오 |
| `clip_outliers(columns, threshold, data)` | 컬럼 목록 등 | 자른 사본 | 아니오 |
| `summarize_numeric(columns, data)` | 컬럼 목록, 표(선택) | 통계 표 | 아니오 |
| `calculate_correlations(columns, data, method)` | 컬럼 목록 등 | 상관행렬 | 아니오 |
| `summarize_articles()` | 없음 | 상품 단위 표 (3,000행) | 아니오 |
| `calculate_weekly_sales()` | 없음 | 주별 표 | 아니오 |
| `calculate_rfm(..., reference_date, n_bins, frequency_edges)` | 기준일 등 | 고객 RFM 표 | 아니오 (`self.rfm` 저장) |
| `segment_customers()` | 없음 | `Segment` 붙은 RFM | 아니오 (`self.rfm` 수정) |
| `summarize_segments()` | 없음 | 세그먼트 요약 표 | 아니오 |

> [!TIP]
> 출력(`print`)은 노트북에서만 하고, `pipeline.py`의 함수·메서드는 모두 값을 반환해요. 그래서 같은 메서드를 화면 없이 다른 스크립트에서도 쓸 수 있어요.

---

## 4. 작은 입력으로 따라가 보기

아래는 원리를 보여 주려고 만든 **설명용 예시**예요(실제 실행 결과가 아니에요). 종이에 직접 계산해 보면서 따라오세요.

### 4-1. 이미지 2장이 피처가 되기까지

2×2 크기 컬러 이미지 2장이 있다고 해 볼게요. 배열 shape은 `(2, 2, 2, 3)`이에요.

| 이미지 | 픽셀 (R, G, B) | 흑백 밝기 (0.299R + 0.587G + 0.114B) |
| --- | --- | --- |
| 0번 | 4개 모두 (255, 255, 255) | `[[255, 255], [255, 255]]` |
| 1번 | 위 2개 (255, 255, 255), 아래 2개 (0, 0, 0) | `[[255, 255], [0, 0]]` |

1. `to_grayscale` → `(2, 2, 2, 3) @ (3,)` = `(2, 2, 2)`. 마지막 축(RGB)이 사라져요.
2. `mean(axis=(1, 2))` → `[255.0, 127.5]`. 0번은 완전히 흰색, 1번은 절반이 검정이에요.
3. `std(axis=(1, 2))` → `[0.0, 127.5]`. 0번은 모든 픽셀이 같아 대비 0, 1번은 흰색·검정이 반반이라 대비가 커요.
4. `np.diff(axis=1)`(세로 방향 차이) → 0번은 `[[0, 0]]`, 1번은 `[[-255, -255]]`. 절댓값 평균은 0과 255예요. 가로 방향 차이는 둘 다 0이에요. 두 방향 평균을 내면 `image_edge` = `[0.0, 127.5]`예요.
5. `image_hist_1`(밝기 0 ~ 63 비율) → `[0.0, 0.5]`, `image_hist_4`(192 ~ 255) → `[1.0, 0.5]`.

### 4-2. 구매 4행이 RFM이 되기까지

| t_dat | customer_id | article_id | price |
| --- | --- | --- | --- |
| 2020-09-20 | A | 0001 | 0.03 |
| 2020-09-20 | A | 0002 | 0.02 |
| 2020-09-01 | A | 0001 | 0.03 |
| 2020-08-23 | B | 0003 | 0.05 |

기준일은 이 4행 중 가장 늦은 날짜인 2020-09-20이에요.

| 고객 | last_purchase | Frequency | Monetary | Recency |
| --- | --- | --- | --- | --- |
| A | 2020-09-20 | 2 (9/20, 9/1 두 날) | 0.08 | 0 |
| B | 2020-08-23 | 1 | 0.05 | 28 |

A는 구매 행이 3개지만 구매일이 2개라 Frequency 2예요. 고정 경계 `[0, 1, 2, 3, 5, inf]`로 F 점수를 매기면 A는 (1, 2] 구간이라 2점, B는 (0, 1] 구간이라 1점이에요.

---

## 5. 줄별 해설: `src/pipeline.py`

import 줄, 빈 줄, 주석만 있는 줄, 독스트링, 괄호만 있는 줄은 제외했어요. 번호는 실제 파일의 줄 번호예요.

### 상수와 도우미 함수 (21 ~ 138줄)

이름 붙은 상수로 '왜 그 값인지'를 드러냈어요. `calculate_iqr_bounds`는 IQR 수식을 그대로 옮긴 함수이고, 이미지 함수 네 개는 '파일 읽기 → 쌓기 → 흑백 → 통계' 순서로 이어져요. 반복문은 파일을 읽을 때(93줄)와 히스토그램 구간 4개를 돌 때(135줄)만 쓰고, 픽셀 계산은 모두 배열 연산이에요. 파일 읽기는 기본으로 스레드 8개가 나눠 맡는다(92 ~ 93줄).

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 21 | `TRANSACTIONS_FILE = "transactions_sample.csv"` | 구매 기록 파일 이름. 파일 이름을 상수로 두면 바꿀 때 한곳만 고치면 돼요. |
| 22 | `ARTICLES_FILE = "articles_sample.csv"` | 상품 정보 파일 이름. |
| 23 | `CUSTOMERS_FILE = "customers_sample.csv"` | 고객 정보 파일 이름. |
| 26 | `IMAGE_HEIGHT = 96                    # 원본 1750x1166(세로x가로)을` | 줄인 이미지의 세로 크기 96픽셀. |
| 27 | `IMAGE_WIDTH = 64                     # 비율(약 3:2)을 유지해 줄인 크기` | 줄인 이미지의 가로 크기 64픽셀. 원본 1750×1166의 세로:가로 비율(약 3:2)을 유지해요. |
| 28 | `GRAY_WEIGHTS = np.array([0.299, 0.587, 0.114])  # RGB → 밝기(ITU-R BT.601)` | RGB를 밝기로 바꿀 가중치. 사람 눈이 초록에 가장 민감하다는 표준(ITU-R BT.601) 값이에요. 셋을 더하면 1이라 결과도 0 ~ 255 범위예요. |
| 29 | `HISTOGRAM_EDGES = [0, 64, 128, 192, 256]  # 밝기 4구간: 어두움 ~ 밝음` | 밝기 히스토그램 구간 경계. [0,64), [64,128), [128,192), [192,256) 네 구간이에요. |
| 30 | `DEFAULT_IMAGE_WORKERS = 8            # 이미지 읽기 스레드 수 (측정: 아래 참고)` | 사진을 동시에 읽을 스레드 수 기본값 8. 바로 아래 주석에 같은 PC에서 잰 시간(600장 기준)을 남겨 왜 8인지 알 수 있게 했어요. |
| 34 | `DEFAULT_IQR_MULTIPLIER = 1.5` | IQR 배수 기본값 1.5. |
| 35 | `DEFAULT_SCORE_BINS = 5               # RFM 점수를 1~5점으로 매긴다` | R·M 점수 구간 수. 5면 1 ~ 5점. |
| 39 | `DEFAULT_FREQUENCY_EDGES = [0, 1, 2, 3, 5, np.inf]` | Frequency 점수 경계. `pd.cut`은 (왼쪽, 오른쪽] 구간이라 (0,1]=1회, (1,2]=2회, (2,3]=3회, (3,5]=4 ~ 5회, (5,∞)=6회 이상이 돼요. `np.inf`는 무한대예요. |
| 42 | `def calculate_iqr_bounds(values, multiplier=DEFAULT_IQR_MULTIPLIER):` | IQR 경계를 계산하는 함수 정의. DataFrame 상태 없이 Series 하나만 있으면 되는 계산이라 클래스 밖에 둬요. |
| 53 | `q1, q3 = np.nanpercentile(values, [25, 75])` | NumPy로 25% 위치의 값 Q1과 75% 위치의 값 Q3를 한 번에 구해요. 결과 배열 두 칸을 `q1, q3`로 나눠 받아요. `nanpercentile`은 결측(NaN)을 건너뛰므로 pandas `quantile()`과 같은 값이 나와요. |
| 54 | `iqr = q3 - q1` | IQR = Q3 − Q1. 가운데 50% 값이 퍼진 폭이에요. |
| 55 | `return q1 - multiplier * iqr, q3 + multiplier * iqr` | 하한(Q1 − 배수×IQR)과 상한(Q3 + 배수×IQR)을 튜플로 반환해요. 호출하는 쪽에서 `lower, upper = ...`로 나눠 받아요. IQR이 0이면(값 대부분이 같으면) 하한=상한=Q1이 되어 그 값과 다른 모든 값이 이상치가 돼요. |
| 58 | `def read_image_resized(path, height=IMAGE_HEIGHT, width=IMAGE_WIDTH):` | 이미지 파일 하나를 읽어 줄이는 함수 정의. 크기 기본값은 위의 상수예요. |
| 64 | `image = plt.imread(path)                 # JPG → (세로, 가로, 3) 배열` | `plt.imread`로 JPG를 읽어요. 결과는 shape `(1750, 1166, 3)`, 자료형 uint8(0 ~ 255)인 배열이에요. 축 순서는 (세로, 가로, 채널)이에요. |
| 65 | `rows = np.linspace(0, image.shape[0] - 1, height).round().astype(int)` | `np.linspace(0, 1749, 96)`은 0부터 1749까지를 같은 간격으로 나눈 96개 값이에요. `round().astype(int)`로 정수 행 번호로 바꿔요. 남길 행 96개를 고르는 줄이에요. |
| 66 | `cols = np.linspace(0, image.shape[1] - 1, width).round().astype(int)` | 같은 방식으로 남길 열 번호 64개를 골라요. |
| 67 | `return image[rows][:, cols, :3]          # 알파 채널이 있으면 버린다` | `image[rows]`로 행 96개를 고르면 `(96, 1166, 3)`, 다시 `[:, cols, :3]`로 열 64개와 채널 3개를 고르면 `(96, 64, 3)`이 돼요. 가까운 픽셀 하나를 대표로 남기는 최근접 다운샘플링이에요. `:3`은 PNG처럼 투명도(알파) 채널이 4번째에 있는 경우를 대비해요. |
| 70 | `def load_product_images(image_dir, article_ids, cache_path=None,` | 여러 상품의 이미지를 한 배열로 모으는 함수 정의 시작. 캐시 경로는 선택 인자예요. |
| 71 | `max_workers=DEFAULT_IMAGE_WORKERS):` | (인자 이어짐) 동시에 읽을 스레드 수. 기본값은 위의 상수 8이에요. |
| 82 | `article_ids = list(article_ids)` | `numpy` 배열 등이 들어와도 비교할 수 있도록 상품 ID를 리스트로 바꿔요. |
| 83 | `if cache_path is not None and Path(cache_path).exists():` | 캐시 경로를 받았고 그 파일이 실제로 있는지 확인해요. `and`는 앞이 False면 뒤를 보지 않으므로 경로가 None일 때 `Path(None)` 오류가 나지 않아요. |
| 84 | `cached = np.load(cache_path)` | `.npz` 캐시를 열어요. 저장할 때 붙인 이름(`images`, `article_ids`)으로 배열을 꺼낼 수 있어요. |
| 85 | `if list(cached["article_ids"]) == article_ids:` | 캐시에 저장된 상품 ID 순서가 이번 요청과 똑같은지 확인해요. 다르면 이미지와 ID가 어긋나므로 캐시를 쓰지 않아요. |
| 86 | `return cached["images"]` | 같으면 저장해 둔 이미지 배열을 바로 반환한다(조기 반환). 3,000장을 다시 읽지 않아요. |
| 90 | `paths = [Path(image_dir) / f"{aid}.jpg" for aid in article_ids]` | 상품 ID마다 사진 경로를 미리 만들어 둬요. |
| 92 | `with ThreadPoolExecutor(max_workers=max_workers) as executor:` | `ThreadPoolExecutor`는 스레드 여러 개를 띄워 일을 나눠 맡기는 표준 라이브러리 도구예요. `max_workers=1`이면 스레드 하나가 한 장씩 읽으므로 직렬 읽기 코드를 따로 두지 않았어요. `with` 블록이 끝나면 모든 스레드가 일을 마칠 때까지 기다렸다가 정리해요. |
| 93 | `resized = list(executor.map(read_image_resized, paths))` | `executor.map`이 경로마다 `read_image_resized`를 여러 스레드에서 동시에 실행해요. 끝나는 순서는 달라도 결과는 입력 순서대로 돌려주므로, `list`로 모으면 상품 ID 순서와 이미지 순서가 같아요. 3,000장 기준 38.1초 → 16.2초. |
| 94 | `images = np.stack(resized)               # (N, H, W, 3)` | `np.stack`이 같은 모양의 배열 3,000개를 새 축(0번)으로 쌓아 `(3000, 96, 64, 3)` 배열 하나를 만들어요. |
| 96 | `if cache_path is not None:` | 캐시 경로를 받았는지 확인해요. |
| 97 | `Path(cache_path).parent.mkdir(parents=True, exist_ok=True)` | 캐시를 저장할 폴더(`data/processed`)가 없으면 만들어요. `parents=True`는 상위 폴더까지, `exist_ok=True`는 이미 있어도 오류 없이 넘어가게 해요. |
| 98 | `np.savez(cache_path, images=images, article_ids=article_ids)` | 이미지 배열과 상품 ID 목록을 한 `.npz` 파일에 이름을 붙여 저장해요. |
| 99 | `return images` | 쌓은 이미지 배열을 반환해요. |
| 102 | `def to_grayscale(images):` | 컬러 배열을 흑백 밝기 배열로 바꾸는 함수 정의. |
| 112 | `return images.astype(np.float64) @ GRAY_WEIGHTS` | `astype(np.float64)`로 uint8을 실수로 바꾼 뒤 `@`(행렬곱)를 해요. `(3000, 96, 64, 3) @ (3,)`은 마지막 축 3개 값에 가중치를 곱해 더하므로 결과는 `(3000, 96, 64)`예요. 예: (R,G,B)=(200,100,50)이면 0.299×200+0.587×100+0.114×50=124.2. 가중치가 실수라 `astype` 없이도 결과는 실수가 되지만, 이후 평균·표준편차를 실수로 계산한다는 의도를 코드에 드러내려고 명시해요. |
| 115 | `def calculate_image_features(gray_images):` | 흑백 배열에서 이미지별 피처를 계산하는 함수 정의. |
| 121 | `image_axes = (1, 2)` | 줄일 축을 이름 있는 변수로 둬요. 축 0은 이미지 번호, 1은 세로, 2는 가로예요. |
| 122 | `features = {` | 피처 이름과 값을 담을 사전을 만들어요. |
| 123 | `"image_mean": gray_images.mean(axis=image_axes),   # 전체 밝기` | `mean(axis=(1, 2))`는 세로·가로 축을 함께 없애고 이미지 축만 남겨요. 결과 shape `(3000,)`, 이미지마다 평균 밝기 하나예요. |
| 124 | `"image_std": gray_images.std(axis=image_axes),     # 명암 대비` | 같은 방식의 표준편차. 밝기가 평균에서 얼마나 퍼져 있는지, 즉 명암 대비예요. NumPy `std`는 기본적으로 n으로 나누는 모집단 표준편차예요. |
| 128 | `horizontal_diff = np.abs(np.diff(gray_images, axis=2))` | `np.diff(axis=2)`는 가로 방향으로 옆 픽셀과의 차이를 구해요. 가로가 64 → 63칸으로 하나 줄어 `(3000, 96, 63)`이 돼요. `np.abs`로 크기만 남겨요. |
| 129 | `vertical_diff = np.abs(np.diff(gray_images, axis=1))` | 세로 방향(axis=1)으로 아래 픽셀과의 차이. `(3000, 95, 64)`. |
| 130 | `features["image_edge"] = (horizontal_diff.mean(axis=image_axes)` | 두 차이 배열의 이미지별 평균을 구해 더해요. 모양은 달라도 `axis=(1, 2)` 평균 결과는 둘 다 `(3000,)`이라 더할 수 있어요. |
| 131 | `+ vertical_diff.mean(axis=image_axes)) / 2` | (위 줄에 이어짐) 2로 나눠 가로·세로 평균을 내요. 윤곽이 많은(무늬·주름이 많은) 사진일수록 값이 커요. |
| 134 | `bin_pairs = zip(HISTOGRAM_EDGES[:-1], HISTOGRAM_EDGES[1:])` | `zip`으로 경계 목록을 한 칸 어긋나게 짝지어 (0,64), (64,128), (128,192), (192,256) 구간 쌍을 만들어요. |
| 135 | `for bin_index, (low, high) in enumerate(bin_pairs, start=1):` | 구간마다 반복해요. `enumerate(..., start=1)`로 구간 번호를 1부터 붙여요. 반복은 4번뿐이고, 각 반복 안의 계산은 3,000장 전체에 대한 배열 연산이에요. |
| 136 | `in_bin = (gray_images >= low) & (gray_images < high)` | 픽셀마다 이 구간에 속하면 True인 불리언 배열 `(3000, 96, 64)`. `&`는 두 조건이 모두 True인 원소만 True로 만들어요. |
| 137 | `features[f"image_hist_{bin_index}"] = in_bin.mean(axis=image_axes)` | True=1, False=0으로 평균을 내면 '구간에 속한 픽셀 비율'이 돼요. `image_hist_1`(어두움) ~ `image_hist_4`(밝음) 4개 컬럼이 생겨요. |
| 138 | `return features` | 피처 사전을 반환해요. 값은 모두 길이 3,000인 1차원 배열이에요. |

**확인 질문 C1** — 112줄에서 `astype(np.float64)` 없이 uint8 배열에 바로 `@ GRAY_WEIGHTS`를 하면 결과 자료형은 무엇이 될까요? 그런데도 실수로 먼저 바꿔 두는 이유는 무엇일까요?

<details>
<summary><b>▶ 정답 보기</b></summary>

결과는 **float64**예요. NumPy는 uint8 배열과 float64 가중치를 계산할 때 더 넓은 자료형인 float64로 맞춰요(자료형 승격). 그래서 `astype` 없이도 값은 같아요.

그래도 명시해 두면 '이후 평균·표준편차를 실수로 계산한다'는 의도가 코드에 드러나요. 나중에 가중치를 정수로 바꾸는 등 다른 연산을 붙여도 자료형을 따로 신경 쓰지 않아도 돼요.

</details>

### 클래스 생성과 데이터 로드 (141 ~ 175줄)

세 CSV를 읽을 때 ID를 문자열로 지정하고, LEFT JOIN 두 번으로 구매 단위 표 하나를 만들어요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 141 | `class DataAnalyzer:` | 분석 파이프라인 클래스 정의. |
| 149 | `def __init__(self, data_dir):` | 객체를 만들 때 실행되는 초기화 메서드. 데이터 폴더 경로만 받아요. |
| 150 | `self.data_dir = Path(data_dir)` | 경로 문자열을 `Path` 객체로 바꿔 저장해요. `/` 연산자로 하위 경로를 이어 붙일 수 있어요. |
| 151 | `self.df = None` | 구매 단위 데이터를 담을 자리. 아직 읽지 않았으므로 `None`. |
| 152 | `self.rfm = None` | 고객 단위 RFM 결과를 담을 자리. `calculate_rfm()`이 채워요. |
| 157 | `def load_data(self):` | 세 CSV를 읽어 합치는 메서드 정의. |
| 163 | `id_types = {"article_id": str, "customer_id": str}` | 상품 ID·고객 ID를 문자열로 읽도록 지정할 사전. 숫자로 읽으면 `0108775015`의 앞자리 0이 사라져요. |
| 164 | `transactions = pd.read_csv(self.data_dir / TRANSACTIONS_FILE,` | 구매 CSV를 읽어요. 경로는 `Path / 파일이름`으로 만들어요. |
| 165 | `dtype=id_types, parse_dates=["t_dat"])` | (인자 이어짐) `parse_dates`로 `t_dat` 문자열을 날짜형으로 바꿔 읽어요. 그래야 날짜끼리 빼기(Recency)와 주 단위 묶기가 돼요. |
| 166 | `articles = pd.read_csv(self.data_dir / ARTICLES_FILE,` | 상품 CSV를 읽어요. |
| 167 | `dtype=id_types)` | (인자 이어짐) 같은 ID 자료형 지정. |
| 168 | `customers = pd.read_csv(self.data_dir / CUSTOMERS_FILE,` | 고객 CSV를 읽어요. |
| 169 | `dtype=id_types)` | (인자 이어짐) 같은 ID 자료형 지정. |
| 172 | `df = transactions.merge(articles, on="article_id", how="left")` | 구매 표에 상품 정보를 `article_id` 기준으로 붙여요. `how="left"`는 구매 행을 모두 남긴다(SQL의 LEFT JOIN). 상품 쪽 컬럼 24개가 추가돼요. 두 표 모두 ID를 문자열로 읽어 키 모양이 같으므로 바로 merge돼요. |
| 173 | `df = df.merge(customers, on="customer_id", how="left")` | 같은 방식으로 고객 정보를 `customer_id` 기준으로 붙여요. 결과는 147,801행 × 35컬럼이에요. |
| 174 | `self.df = df` | 완성한 표를 객체 상태 `self.df`에 저장해요. |
| 175 | `return self.df` | 같은 표를 반환해 노트북에서 바로 `head()` 등을 볼 수 있게 해요. |

### 결측치 처리 (180 ~ 255줄)

`handle_missing_values`는 전략 이름에 따라 `_group_statistic`이 그룹 통계 Series를 만들고 `fillna`가 결측 칸에만 넣어요. 그룹 전체가 비어 남은 칸은 `_fill_remaining`이 처리해요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 180 | `def summarize_missing(self):` | 결측 현황 표를 만드는 메서드 정의. `self.df`를 바꾸지 않아요. |
| 182 | `missing_count = self.df.isna().sum()` | `isna()`는 칸마다 결측이면 True인 표를 만들고, `sum()`은 True를 1로 세어 컬럼별 결측 개수를 내요. |
| 183 | `missing_ratio = missing_count / len(self.df) * 100` | 결측 개수 ÷ 전체 행 수 × 100 = 결측 비율(%). |
| 184 | `summary = pd.DataFrame({"missing_count": missing_count,` | 두 Series를 컬럼으로 하는 새 표를 만들어요. |
| 185 | `"missing_ratio_pct": missing_ratio.round(2)})` | (이어짐) 비율은 소수 둘째 자리로 반올림해요. |
| 186 | `return summary[summary["missing_count"] > 0]` | 결측이 1개 이상인 컬럼만 골라 반환해요. 35개 컬럼 중 문제 있는 것만 보기 위해서예요. |
| 188 | `def handle_missing_values(self, strategy="group_median", group_col=None,` | 결측 대치 메서드 정의 시작. 기본 전략은 그룹 중앙값이에요. |
| 189 | `columns=None, fallback_value=None):` | (인자 이어짐) 처리할 컬럼 목록과, 그룹 통계로도 못 채운 칸에 쓸 대체값. |
| 203 | `if columns is None:` | 처리할 컬럼을 주지 않았는지 확인해요. |
| 204 | `raise ValueError("처리할 columns 를 지정하세요.")` | 주지 않았으면 무엇이 필요한지 알려 주는 오류를 내고 멈춰요. |
| 205 | `if strategy == "constant" and fallback_value is None:` | 상수 전략인데 채울 값을 주지 않았는지 확인해요. |
| 206 | `raise ValueError("constant 전략에는 fallback_value 가 필요합니다.")` | 그렇다면 바로 오류를 내요. 미리 확인하지 않으면 `fillna(None)`에서 pandas가 원인을 알기 어려운 메시지를 띄워요. |
| 208 | `if strategy == "drop":` | 삭제 전략인지 확인해요. |
| 209 | `before = len(self.df)` | 삭제 전 행 수를 기억해요. |
| 210 | `self.df = self.df.dropna(subset=columns).reset_index(drop=True)` | `dropna(subset=...)`로 지정 컬럼에 결측이 있는 행을 지우고 `reset_index(drop=True)`로 행 번호를 0부터 다시 매겨요. 새 표를 `self.df`에 다시 넣어요. |
| 211 | `return {"dropped_rows": before - len(self.df)}` | 지운 행 수를 사전으로 반환한다(조기 반환). |
| 213 | `report = {}` | 컬럼별 처리 건수를 담을 빈 사전. |
| 214 | `for column in columns:` | 처리할 컬럼마다 반복해요. |
| 215 | `missing_before = int(self.df[column].isna().sum())` | 채우기 전 결측 개수를 기억해요. NumPy 정수를 `int()`로 일반 정수로 바꿔요. |
| 216 | `if strategy == "constant":` | 상수 전략인지 확인해요. |
| 217 | `self.df[column] = self.df[column].fillna(fallback_value)` | 결측 칸을 `fallback_value` 하나로 채워요. 이 노트북에서는 FN·Active를 0으로 채울 때 써요. |
| 218 | `else:` | 그룹 전략이면 아래를 실행해요. |
| 219 | `group_values = self._group_statistic(strategy, group_col,` | 행마다 '자기 그룹의 통계값'이 든 Series를 받아요. |
| 220 | `column)` | (인자 이어짐) |
| 221 | `self.df[column] = self.df[column].fillna(group_values)` | `fillna(Series)`는 행 번호가 같은 위치끼리 맞춰 결측 칸만 채워요. 값이 있는 칸은 그대로예요. |
| 222 | `self._fill_remaining(column, fallback_value)` | 그룹 전체가 결측이라 남은 칸을 처리해요. |
| 223 | `missing_after = int(self.df[column].isna().sum())` | 채운 뒤 결측 개수를 세어요. |
| 224 | `report[column] = missing_before - missing_after` | 채운 건수 = 전 − 후. |
| 225 | `return report` | 컬럼별 처리 건수 사전을 반환해요. |
| 227 | `def _group_statistic(self, strategy, group_col, column):` | 전략 이름에 맞는 그룹 통계를 만드는 내부 메서드. 이름 앞 `_`는 '클래스 안에서만 쓰는 도우미'라는 관례 표시예요. |
| 233 | `if group_col is None:` | 그룹 기준 컬럼을 주지 않았는지 확인해요. |
| 234 | `raise ValueError("그룹 전략에는 group_col 이 필요합니다.")` | 없으면 오류를 내요. 그룹 없이 그룹 통계를 낼 수 없기 때문이에요. |
| 235 | `statistics = {"group_mean": "mean", "group_median": "median",` | 전략 이름과 그룹 통계를 짝지은 사전. 평균·중앙값은 pandas가 아는 집계 이름(문자열)을 써요. |
| 236 | `"group_mode": self._first_mode}` | (이어짐) pandas `transform`에는 '최빈값' 이름의 집계가 없어서 직접 만든 함수 `_first_mode`를 값으로 넣어요. 전략을 늘릴 때 이 사전에 한 줄만 더하면 돼요. |
| 237 | `if strategy not in statistics:` | 사전에 없는 전략 이름인지 확인해요. |
| 238 | `raise ValueError(f"지원하지 않는 strategy: {strategy}")` | 세 전략이 아니면 오류를 내요. |
| 239 | `return self.df.groupby(group_col)[column].transform(` | 그룹 기준으로 묶고 대상 컬럼만 고른 뒤 `transform`으로 그룹 통계를 원래 행 개수만큼 펼쳐 반환해요. `agg`는 그룹 수만큼으로 줄어들어 `fillna`에 바로 쓸 수 없어요. 결측인 그룹 키는 그룹에서 빠져요. |
| 240 | `statistics[strategy])` | (인자 이어짐) 사전에서 전략에 맞는 통계를 꺼내 넘겨요. |
| 242 | `@staticmethod` | 정적 메서드 데코레이터. 아래 메서드는 `self`가 필요 없어요. |
| 243 | `def _first_mode(values):` | 그룹 하나의 최빈값을 구하는 함수 정의. |
| 245 | `modes = values.mode()` | `mode()`는 가장 많이 나온 값들을 Series로 반환해요. 동률이면 여러 개이고, 결측은 세지 않아요. |
| 246 | `return np.nan if modes.empty else modes.iloc[0]` | 조건 표현식으로 한 줄에 처리해요. 모든 값이 결측이라 최빈값이 없으면(`modes.empty`) NaN을 반환해 결측으로 남기고 나중에 `_fill_remaining`이 처리해요. 최빈값이 있으면 첫 번째 값을 골라요. 동률이면 정렬상 첫 값이에요. |
| 248 | `def _fill_remaining(self, column, fallback_value):` | 그룹 통계로 못 채운 칸을 처리하는 내부 메서드 정의. |
| 250 | `if fallback_value is not None:` | 대체값을 줬는지 확인해요. |
| 251 | `self.df[column] = self.df[column].fillna(fallback_value)` | 줬으면 남은 결측을 그 값으로 채운다(예: `UNKNOWN`). |
| 252 | `return` | 대체값을 썼으면 끝내요. |
| 253 | `if pd.api.types.is_numeric_dtype(self.df[column]):` | 대체값이 없을 때, 컬럼이 숫자형인지 확인해요. |
| 254 | `overall_median = self.df[column].median()` | 숫자형이면 컬럼 전체 중앙값을 구해요. |
| 255 | `self.df[column] = self.df[column].fillna(overall_median)` | 그 값으로 남은 결측을 채워요. 문자형은 알맞은 값을 추측할 수 없어 그대로 둬요. |

**확인 질문 C2** — 239줄의 `transform("mean")`을 `groupby(...)[column].mean()`으로 바꾸면 221줄 `fillna`가 의도대로 동작하지 않아요. 왜일까요?

<details>
<summary><b>▶ 정답 보기</b></summary>

`mean()`은 **그룹 수만큼** 행이 있는 Series(인덱스 = 그룹 값, 예: ACTIVE·PRE-CREATE)를 돌려줘요. `fillna`는 인덱스를 맞춰서 채우는데, `self.df`의 인덱스는 행 번호(0, 1, 2…)라서 그룹 값과 맞지 않아 거의 채워지지 않아요.

`transform`은 **원래 행 번호를 그대로 가진** Series를 돌려줘서 위치가 맞아요.

</details>

### 텍스트·이미지 피처 (260 ~ 287줄)

이미지 피처는 '상품 단위로 한 번 계산 → 구매 행에 merge' 순서예요. 구매 14만 행마다 사진을 계산하지 않고 상품 3,000개만 계산해요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 260 | `def add_text_features(self, name_col="prod_name",` | 텍스트 피처 메서드 정의 시작. 상품명 컬럼 기본값은 `prod_name`. |
| 261 | `desc_col="detail_desc"):` | (인자 이어짐) 상세 설명 컬럼 기본값은 `detail_desc`. |
| 264 | `names = self.df[name_col].fillna("")` | 결측을 빈 문자열로 바꾼 상품명 사본. 단어 수만 셀 것이라 `strip()`은 하지 않아요. `split()`이 앞뒤·연속 공백을 알아서 무시하기 때문이에요. |
| 265 | `descriptions = self.df[desc_col].fillna("").str.strip()` | 결측을 빈 문자열로 바꾸고 앞뒤 공백을 지운 상세 설명 사본. 글자 수를 셀 것이라 앞뒤 공백을 지워야 해요. |
| 266 | `self.df["name_word_count"] = names.str.split().str.len()` | `str.split()`은 공백 기준 단어 리스트를 만들고, 그다음 `str.len()`은 리스트 길이, 즉 단어 수를 세어요. 'Pascal Top' → 2. |
| 267 | `self.df["desc_length"] = descriptions.str.len()` | 문자열에 바로 `str.len()`을 쓰면 글자 수예요. |
| 269 | `def add_image_features(self, images, article_ids,` | 이미지 피처를 붙이는 메서드 정의 시작. |
| 270 | `article_col="article_id"):` | (인자 이어짐) 상품 ID 컬럼 이름. |
| 280 | `if len(images) != len(article_ids):` | 이미지 수와 ID 수가 다른지 확인해요. 다르면 어떤 사진이 어떤 상품인지 어긋나요. |
| 281 | `raise ValueError("이미지 수와 상품 ID 수가 다릅니다.")` | 어긋나면 오류를 내고 멈춰요. |
| 282 | `gray_images = to_grayscale(images)` | `(N, 96, 64, 3)` → `(N, 96, 64)` 흑백 변환. |
| 283 | `features = calculate_image_features(gray_images)` | 이미지별 피처 사전을 계산해요. |
| 284 | `image_features = pd.DataFrame({article_col: list(article_ids),` | 첫 컬럼에 상품 ID, 이어서 피처들을 넣은 표를 만들어요. |
| 285 | `**features})` | (이어짐) `**features`는 사전의 키·값을 그대로 풀어 넣는 문법이에요. 피처 7개 컬럼이 생겨요. |
| 286 | `self.df = self.df.merge(image_features, on=article_col, how="left")` | 상품 ID를 키로 구매 표에 피처를 붙여요. 같은 상품이 여러 번 팔렸으면 같은 피처가 그 행마다 복사돼요. `merge`는 새 표를 만들므로 `self.df`에 다시 넣어요. |
| 287 | `return image_features` | 상품별 피처 표(3,000행)를 반환해요. |

**확인 질문 C3** — 286줄 merge 뒤 `self.df`의 행 수는 늘어날까요, 그대로일까요? 이미지 피처 표에 상품 ID가 한 번씩만 있다는 점을 떠올리며 설명해 봐요.

<details>
<summary><b>▶ 정답 보기</b></summary>

**그대로예요**(147,801행). 이미지 피처 표에는 상품 ID가 한 번씩만 있으니까, 구매 행 하나에 붙는 피처 행도 하나뿐이에요.

만약 피처 표에 같은 상품 ID가 두 번 있었다면 그 상품의 구매 행이 두 배로 늘어났을 거예요. merge 전후에 행 수를 확인하는 습관이 필요한 이유예요.

</details>

### 이상치·통계·상품/주별 요약 (292 ~ 377줄)

`detect_outliers`와 `clip_outliers`는 `self.df`를 바꾸지 않아요. `data` 인자로 상품 단위 표 같은 다른 표에도 같은 로직을 써요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 292 | `def detect_outliers(self, column, threshold=DEFAULT_IQR_MULTIPLIER,` | IQR 이상치를 찾는 메서드 정의 시작. |
| 293 | `data=None):` | (인자 이어짐) `data`를 주면 다른 표(예: 상품 단위 표)에서 찾아요. |
| 299 | `data = self.df if data is None else data` | 조건 표현식. 표를 따로 주지 않았으면(`None`) `self.df`를, 줬으면 그 표를 써요. |
| 300 | `lower, upper = calculate_iqr_bounds(data[column], threshold)` | 모듈 함수로 경계를 계산해요. |
| 301 | `is_outlier = ~data[column].between(lower, upper)   # 경계 밖` | `between(lower, upper)`는 경계 안(양 끝 포함)이면 True예요. 앞의 `~`가 True와 False를 뒤집어 경계 밖이면 True가 돼요. `(값 < 하한) \| (값 > 상한)`과 결과가 같아요. |
| 302 | `return data[is_outlier], lower, upper` | 이상치 행만 고른 표와 두 경계를 함께 반환해요. 원본은 바뀌지 않아요. |
| 304 | `def clip_outliers(self, columns, threshold=DEFAULT_IQR_MULTIPLIER,` | 경계로 자른 사본을 만드는 메서드 정의 시작. |
| 305 | `data=None):` | (인자 이어짐) |
| 311 | `data = self.df if data is None else data` | 조건 표현식. 표를 따로 주지 않았으면(`None`) `self.df`를, 줬으면 그 표를 써요. |
| 312 | `clipped = data.copy()` | `copy()`로 사본을 만들어요. 이후 수정이 원본에 영향을 주지 않아요. |
| 313 | `for column in columns:` | 자를 컬럼마다 반복해요. |
| 314 | `lower, upper = calculate_iqr_bounds(clipped[column], threshold)` | 컬럼마다 경계를 계산해요. |
| 315 | `clipped[column] = clipped[column].clip(lower=lower, upper=upper)` | `clip`으로 하한보다 작으면 하한, 상한보다 크면 상한으로 바꿔요. 행 수는 그대로예요. |
| 316 | `return clipped` | 자른 사본을 반환해요. |
| 321 | `def summarize_numeric(self, columns, data=None):` | 기술 통계 표를 만드는 메서드 정의. |
| 323 | `data = self.df if data is None else data` | 조건 표현식. 표를 따로 주지 않았으면(`None`) `self.df`를, 줬으면 그 표를 써요. 이 구조 덕분에 원본·사본·상품 단위 표를 같은 메서드로 요약해요. |
| 324 | `target = data[columns]` | 필요한 컬럼만 골라요. |
| 325 | `return pd.DataFrame({` | 통계별 Series를 컬럼으로 하는 표를 만들어요. |
| 326 | `"mean": target.mean(),` | 컬럼별 평균. |
| 327 | `"median": target.median(),` | 컬럼별 중앙값. |
| 328 | `"std": target.std(),` | 컬럼별 표준편차. Pandas `std`는 n−1로 나누는 표본 표준편차다(NumPy 기본값과 달라요). |
| 329 | `"q1": target.quantile(0.25),` | 컬럼별 Q1. |
| 330 | `"q3": target.quantile(0.75),` | 컬럼별 Q3. |
| 333 | `def calculate_correlations(self, columns, data=None, method="pearson"):` | 상관행렬 메서드 정의. 방식 기본값은 Pearson. |
| 335 | `data = self.df if data is None else data` | 표를 따로 주지 않았으면 `self.df`를 써요. |
| 336 | `return data[columns].corr(method=method)` | 고른 컬럼끼리 모든 쌍의 상관계수를 계산한 정사각 행렬을 반환해요. `method="spearman"`이면 순위 상관이에요. |
| 338 | `def summarize_articles(self, article_col="article_id",` | 상품 단위 요약 메서드 정의 시작. |
| 339 | `customer_col="customer_id", price_col="price"):` | (인자 이어짐) 고객·가격 컬럼 이름. |
| 346 | `sales = self.df.groupby(article_col).agg(` | 상품별로 묶어 여러 집계를 한 번에 해요. |
| 347 | `units_sold=(article_col, "size"),` | `units_sold` = 그룹 크기(구매 행 수) = 판매 수량. |
| 348 | `buyers=(customer_col, "nunique"),` | `buyers` = 서로 다른 고객 수. |
| 349 | `avg_price=(price_col, "mean"),` | `avg_price` = 평균 가격. |
| 351 | `feature_cols = [col for col in self.df.columns` | `self.df` 컬럼 중 이름이 `image_`, `name_`, `desc_`로 시작하는 것(만든 피처)만 골라요. |
| 352 | `if col.startswith(("image_", "name_", "desc_"))]` | (이어짐) `startswith`에 튜플을 주면 셋 중 하나로 시작하면 True예요. |
| 353 | `descriptive_cols = ["prod_name", "product_group_name",` | 결과 표에 함께 보여 줄 상품 설명 컬럼 목록. |
| 354 | `"perceived_colour_value_name",` | (목록 이어짐) |
| 355 | `"index_group_name"]` | (목록 끝) |
| 356 | `article_info = (self.df[[article_col] + descriptive_cols` | 상품 ID·설명·피처 컬럼만 고르는 식 시작. |
| 357 | `+ feature_cols]` | (컬럼 목록 이어짐) |
| 358 | `.drop_duplicates(subset=article_col)` | 같은 상품이 여러 행에 반복되므로 상품마다 첫 행만 남겨요. 피처는 상품마다 같아서 어느 행이든 결과가 같아요. |
| 359 | `.set_index(article_col))` | 상품 ID를 행 이름(인덱스)으로 바꿔요. 아래 `join`이 인덱스로 맞추기 때문이에요. |
| 360 | `return sales.join(article_info).reset_index()` | 판매 집계와 상품 정보를 상품 ID로 붙이고, 인덱스를 다시 컬럼으로 돌려 3,000행 표를 반환해요. |
| 362 | `def calculate_weekly_sales(self, date_col="t_dat", price_col="price",` | 주별 판매 집계 메서드 정의 시작. |
| 363 | `customer_col="customer_id"):` | (인자 이어짐) 고객 컬럼 이름. 다른 메서드처럼 인자로 받아 컬럼 이름이 다른 데이터에도 쓸 수 있어요. |
| 369 | `week_start = self.df[date_col].dt.to_period("W-SUN").dt.start_time` | `to_period("W-SUN")`은 날짜를 '일요일에 끝나는 주'로 바꾸고, `start_time`은 그 주의 시작일(월요일)을 줘요. 2020-06-23(화) → 2020-06-22(월). |
| 370 | `weekly = self.df.groupby(week_start).agg(` | 그 주 시작일로 묶어 여러 집계를 해요. |
| 371 | `units_sold=(price_col, "size"),` | 주별 판매 수량(행 수). |
| 372 | `revenue=(price_col, "sum"),` | 주별 가격 합계(매출). |
| 373 | `customers=(customer_col, "nunique"),` | 주별 구매 고객 수. |
| 374 | `day_count=(date_col, "nunique"),` | 그 주에 실제로 포함된 날짜 수. 첫 주는 6일, 마지막 주는 2일이에요. |
| 376 | `weekly.index.name = "week_start"` | 인덱스 이름을 `week_start`로 정해요. |
| 377 | `return weekly` | 주별 표를 반환해요. |

### RFM과 세그먼트 (382 ~ 483줄)

`calculate_rfm`은 고객 단위로 접은 뒤 점수를 매기고, `segment_customers`는 조건 리스트의 순서가 곧 우선순위예요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 382 | `def calculate_rfm(self, customer_col="customer_id", date_col="t_dat",` | RFM 메서드 정의 시작. |
| 383 | `amount_col="price", reference_date=None,` | (인자 이어짐) 금액 컬럼과 기준일. |
| 384 | `n_bins=DEFAULT_SCORE_BINS,` | (인자 이어짐) 점수 구간 수. |
| 385 | `frequency_edges=DEFAULT_FREQUENCY_EDGES):` | (인자 이어짐) Frequency 점수 경계. |
| 397 | `if reference_date is None:` | 기준일을 주지 않았는지 확인해요. |
| 398 | `reference_date = self.df[date_col].max()` | 주지 않았으면 데이터의 최종 구매일(2020-09-22)을 써요. |
| 400 | `rfm = self.df.groupby(customer_col).agg(` | 고객별로 묶어 집계 시작. 결과는 고객 ID가 인덱스인 30,000행 표예요. |
| 401 | `last_purchase=(date_col, "max"),` | 마지막 구매일 = 날짜 최댓값. |
| 402 | `Frequency=(date_col, "nunique"),` | Frequency = 서로 다른 구매일 수(`nunique`). 같은 날 여러 상품을 사도 1회예요. |
| 403 | `Monetary=(amount_col, "sum"),` | Monetary = 가격 합계. |
| 405 | `rfm["Recency"] = (reference_date - rfm["last_purchase"]).dt.days` | 기준일 − 마지막 구매일은 기간(Timedelta)이고, `.dt.days`로 일수 정수를 꺼내요. |
| 407 | `rfm["R_score"] = self._quantile_score(rfm["Recency"], n_bins,` | Recency 점수. 작을수록 좋으므로 `higher_is_better=False`. |
| 408 | `higher_is_better=False)` | (인자 이어짐) |
| 409 | `if frequency_edges is None:` | F 경계를 주지 않았는지 확인해요. |
| 410 | `rfm["F_score"] = self._quantile_score(rfm["Frequency"], n_bins)` | 주지 않았으면 R·M처럼 순위 5등분으로 점수를 매겨요. |
| 411 | `else:` | 경계를 줬으면 아래를 실행해요. |
| 412 | `rfm["F_score"] = self._fixed_bin_score(rfm["Frequency"],` | 방문 횟수 자체로 구간을 나눠 점수를 매겨요. |
| 413 | `frequency_edges)` | (인자 이어짐) |
| 414 | `rfm["M_score"] = self._quantile_score(rfm["Monetary"], n_bins)` | Monetary 점수. 클수록 높은 점수. |
| 415 | `rfm["RFM_score"] = rfm["R_score"] + rfm["F_score"] + rfm["M_score"]` | 세 점수의 합(3 ~ 15). 참고용 종합 점수. |
| 417 | `self.rfm = rfm.drop(columns="last_purchase")` | 중간 계산용 `last_purchase` 컬럼을 빼고 `self.rfm`에 저장해요. |
| 418 | `return self.rfm` | RFM 표를 반환해요. |
| 420 | `@staticmethod` | 정적 메서드 데코레이터. |
| 421 | `def _quantile_score(values, n_bins, higher_is_better=True):` | 분위수 점수 함수 정의. |
| 427 | `ranks = values.rank(method="first")` | 값이 같아도 먼저 나온 순서대로 서로 다른 순위(1, 2, 3, …)를 줘요. 경계 중복 오류를 막아요. |
| 428 | `labels = (range(1, n_bins + 1) if higher_is_better` | 점수 레이블. 클수록 좋은 지표면 `range(1, 6)` → 1, 2, 3, 4, 5. |
| 429 | `else range(n_bins, 0, -1))   # 작을수록 좋으면 5점부터` | (이어짐) 작을수록 좋은 지표(Recency)면 `range(5, 0, -1)` → 5, 4, 3, 2, 1. 세 번째 인자 −1은 1씩 줄어든다는 뜻이에요. |
| 430 | `return pd.qcut(ranks, q=n_bins, labels=list(labels)).astype(int)` | `pd.qcut`이 순위를 같은 인원 5구간으로 나눠 레이블을 붙이고, 범주형 결과를 `astype(int)`로 정수로 바꿔 반환해요. `range`는 `list`로 바꿔 넘겨요. |
| 432 | `@staticmethod` | 정적 메서드 데코레이터. |
| 433 | `def _fixed_bin_score(values, edges):` | 고정 경계 점수 함수 정의. |
| 439 | `labels = list(range(1, len(edges)))` | 점수 레이블. 경계가 6개면 구간은 5개라 `[1, 2, 3, 4, 5]`예요. |
| 440 | `return pd.cut(values, bins=edges, labels=labels).astype(int)` | `pd.cut`이 값을 경계 구간에 넣고 레이블을 붙여요. 3회 → (2,3] → 3점, 4회 → (3,5] → 4점. |
| 442 | `def segment_customers(self):` | 세그먼트 규칙 메서드 정의. |
| 452 | `r_score = self.rfm["R_score"]` | R 점수 Series를 짧은 이름으로 꺼내요. |
| 453 | `f_score = self.rfm["F_score"]` | F 점수. |
| 454 | `m_score = self.rfm["M_score"]` | M 점수. |
| 456 | `is_vip = (r_score >= 4) & (f_score >= 4) & (m_score >= 4)` | VIP 조건: 세 점수 모두 4 이상. 비교 결과는 고객마다 True/False인 Series예요. |
| 457 | `is_loyal = (r_score >= 3) & (f_score >= 3)` | Loyal 조건: R과 F가 3 이상. |
| 458 | `is_new = (r_score >= 4) & (f_score <= 2)` | New 조건: 최근(R 4 이상)인데 방문이 적음(F 2 이하 = 1 ~ 2회). |
| 459 | `is_at_risk = (r_score <= 2) & (f_score >= 3)` | At Risk 조건: 오래됐는데(R 2 이하) 방문이 많았음(F 3 이상 = 3회 이상). |
| 460 | `is_churned = (r_score <= 2) & (f_score <= 2)` | Churned 조건: 오래됐고 방문도 적음. |
| 462 | `conditions = [is_vip, is_loyal, is_new, is_at_risk, is_churned]` | 조건을 우선순위 순서대로 리스트에 담아요. 좁은 조건(VIP)이 앞에 있어야 해요. |
| 463 | `segment_names = ["VIP", "Loyal", "New", "At Risk", "Churned"]` | 조건과 같은 순서의 이름 리스트. |
| 464 | `self.rfm["Segment"] = np.select(conditions, segment_names,` | `np.select`는 고객마다 조건 리스트를 앞에서부터 확인해 처음 True인 조건의 이름을 골라요. |
| 465 | `default="Regular")` | (이어짐) 어느 조건에도 맞지 않으면 `Regular`. |
| 466 | `return self.rfm` | 세그먼트가 붙은 RFM 표를 반환해요. |
| 468 | `def summarize_segments(self):` | 세그먼트 요약 메서드 정의. |
| 470 | `summary = self.rfm.groupby("Segment").agg(` | 세그먼트별로 묶어 집계 시작. |
| 471 | `customers=("Recency", "size"),` | 고객 수 = 그룹 크기(`size`). |
| 472 | `avg_recency_days=("Recency", "mean"),` | 평균 Recency. |
| 473 | `avg_frequency=("Frequency", "mean"),` | 평균 Frequency. |
| 474 | `avg_monetary=("Monetary", "mean"),` | 평균 Monetary. |
| 475 | `total_monetary=("Monetary", "sum"),` | Monetary 합계. |
| 477 | `summary["customer_share_pct"] = (` | 고객 비율(%) 컬럼 계산 시작. |
| 478 | `summary["customers"] / summary["customers"].sum() * 100` | 그룹 고객 수 ÷ 전체 고객 수 × 100. |
| 480 | `summary["revenue_share_pct"] = (` | 매출 비중(%) 컬럼 계산 시작. |
| 481 | `summary["total_monetary"] / summary["total_monetary"].sum() * 100` | 그룹 매출 ÷ 전체 매출 × 100. |
| 483 | `return summary.sort_values("total_monetary", ascending=False)` | 매출이 큰 세그먼트부터 정렬해 반환해요. |

**확인 질문 C4** — 462줄에서 `is_loyal`을 `is_vip`보다 앞에 두면 VIP 고객은 몇 명이 될까요?

<details>
<summary><b>▶ 정답 보기</b></summary>

**0명**이에요. VIP 조건(R≥4, F≥4, M≥4)을 만족하면 Loyal 조건(R≥3, F≥3)도 항상 만족해요. Loyal이 앞에 오면 VIP 후보가 모두 Loyal로 먼저 분류돼요. 그래서 **더 좁은 조건을 앞에** 둬야 해요.

</details>

---

## 6. 줄별 해설: `scripts/make_hm_sample.py`

Kaggle 노트북에서 실행하는 스크립트예요. 함수 네 개가 '기간 거르기 → 상품 고르기 → 고객 고르기 → 저장'을 나눠 맡고 `main()`이 순서대로 불러요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 32 | `INPUT_DIR = Path(` | Kaggle 노트북에서 대회 데이터가 연결되는 폴더 경로 시작. |
| 33 | `"/kaggle/input/competitions/h-and-m-personalized-fashion-recommendations"` | (경로 문자열) Kaggle에 연결된 대회 데이터의 실제 위치예요. 직접 `os.listdir('/kaggle/input')`으로 확인한 값이에요. |
| 35 | `OUTPUT_DIR = Path("/kaggle/working/hm_sample")` | 잘라 낸 파일을 모을 임시 폴더. `/kaggle/working`은 Kaggle 노트북의 출력 폴더예요. |
| 36 | `ZIP_BASE_NAME = "/kaggle/working/hm_sample"   # .zip은 자동으로 붙는다` | 만들 zip 파일 경로(확장자 제외). `make_archive`가 `.zip`을 붙여요. |
| 38 | `START_DATE = "2020-06-23"` | 샘플 기간 시작일. 데이터 마지막 날에서 약 3개월 전이에요. |
| 39 | `END_DATE = "2020-09-22"` | 샘플 기간 종료일(원본 마지막 날). |
| 40 | `N_ARTICLES = 3000` | 남길 상품 수. |
| 41 | `N_CUSTOMERS = 30000` | 남길 고객 수. |
| 42 | `RANDOM_SEED = 42` | 고객 무작위 선택 시드. 같은 시드면 같은 고객이 뽑혀요. |
| 43 | `ARTICLE_ID_DIGITS = 10` | 상품 ID 자릿수. |
| 46 | `def image_path(article_id):` | 상품 ID로 사진 경로를 만드는 함수 정의. |
| 48 | `return INPUT_DIR / "images" / article_id[:3] / f"{article_id}.jpg"` | `article_id[:3]`(앞 3자리)가 하위 폴더 이름이에요. 예: `0108775015` → `images/010/0108775015.jpg`. |
| 51 | `def load_transactions_in_period():` | 전체 구매 기록을 읽고 기간을 거르는 함수 정의. |
| 53 | `transactions = pd.read_csv(` | 구매 CSV(약 3,179만 행)를 읽는 호출 시작. |
| 54 | `INPUT_DIR / "transactions_train.csv",` | (인자) 읽을 파일 경로. |
| 55 | `dtype={"customer_id": str, "article_id": str,` | (인자) ID는 문자열로 읽어요. |
| 56 | `"price": "float32", "sales_channel_id": "int8"},` | (인자 이어짐) 가격은 `float32`, 채널은 `int8`로 읽어 메모리를 줄여요. |
| 57 | `parse_dates=["t_dat"],` | (인자) 날짜 컬럼을 날짜형으로 읽어요. |
| 59 | `transactions["article_id"] = (transactions["article_id"]` | 상품 ID를 10자리로 맞추는 식 시작. |
| 60 | `.str.zfill(ARTICLE_ID_DIGITS))` | (이어짐) `str.zfill`로 앞자리를 0으로 채워요. |
| 61 | `in_period = transactions["t_dat"].between(START_DATE, END_DATE)` | `between`은 시작일 이상·종료일 이하면 True다(양끝 포함). |
| 62 | `return transactions[in_period]` | 기간 안의 행만 반환해요. 이 단계에서 3,981,458행이 남았어요. |
| 65 | `def choose_top_articles(transactions):` | 인기 상품을 고르는 함수 정의. |
| 67 | `sales_count = transactions["article_id"].value_counts()` | `value_counts()`는 상품별 판매 행 수를 많은 순서로 세어요. |
| 68 | `with_image = [aid for aid in sales_count.index` | 판매량 순서를 유지하며 사진 파일이 있는 상품만 남겨요. |
| 69 | `if image_path(aid).exists()]` | (이어짐) `exists()`로 파일이 실제로 있는지 확인해요. 원본 설명대로 사진이 없는 상품도 있어요. |
| 70 | `return with_image[:N_ARTICLES]` | 앞에서부터 3,000개를 반환해요. |
| 73 | `def choose_customers(transactions):` | 고객을 무작위로 고르는 함수 정의. |
| 75 | `rng = np.random.default_rng(RANDOM_SEED)` | 시드 42로 고정한 난수 생성기. |
| 76 | `all_customers = transactions["customer_id"].unique()` | 구매 고객 ID 목록(중복 없이). |
| 77 | `sample_size = min(N_CUSTOMERS, len(all_customers))` | 고객이 30,000명보다 적으면 있는 만큼만 뽑도록 작은 값을 골라요. |
| 78 | `return rng.choice(all_customers, size=sample_size, replace=False)` | `replace=False`로 같은 고객을 두 번 뽑지 않아요. |
| 81 | `def save_sample(transactions, customer_ids):` | 샘플 파일을 저장하는 함수 정의. |
| 83 | `image_out_dir = OUTPUT_DIR / "images"` | 사진을 모을 폴더 경로. |
| 84 | `image_out_dir.mkdir(parents=True, exist_ok=True)` | 폴더를 만든다(상위 폴더 포함, 이미 있어도 오류 없음). |
| 85 | `used_articles = transactions["article_id"].unique()` | 최종 구매 기록에 남은 상품 ID 목록. |
| 87 | `articles = pd.read_csv(INPUT_DIR / "articles.csv",` | 상품 CSV를 읽어요. |
| 88 | `dtype={"article_id": str})` | (인자) 상품 ID를 문자열로 읽어요. |
| 89 | `articles["article_id"] = articles["article_id"].str.zfill(` | 상품 ID를 10자리로 맞추는 식 시작. |
| 90 | `ARTICLE_ID_DIGITS)` | (인자) 자릿수 10. |
| 91 | `articles = articles[articles["article_id"].isin(used_articles)]` | 남은 상품의 정보만 골라요. |
| 93 | `customers = pd.read_csv(INPUT_DIR / "customers.csv",` | 고객 CSV를 읽어요. |
| 94 | `dtype={"customer_id": str})` | (인자) 고객 ID를 문자열로 읽어요. |
| 95 | `customers = customers[customers["customer_id"].isin(customer_ids)]` | 고른 고객의 정보만 골라요. |
| 97 | `transactions.to_csv(OUTPUT_DIR / "transactions_sample.csv", index=False)` | 구매 기록을 CSV로 저장해요. `index=False`는 행 번호를 저장하지 않아요. |
| 98 | `articles.to_csv(OUTPUT_DIR / "articles_sample.csv", index=False)` | 상품 정보를 저장해요. |
| 99 | `customers.to_csv(OUTPUT_DIR / "customers_sample.csv", index=False)` | 고객 정보를 저장해요. |
| 101 | `for aid in used_articles:` | 남은 상품마다 반복해요. |
| 102 | `shutil.copy(image_path(aid), image_out_dir / f"{aid}.jpg")` | 원본 사진을 그대로 복사해요. 하위 폴더 없이 `images/{상품ID}.jpg`로 평평하게 저장해요. |
| 103 | `return len(articles), len(customers)` | 저장한 상품 수와 고객 수를 반환해요. |
| 106 | `def main():` | 전체 순서를 연결하는 함수 정의. |
| 107 | `transactions = load_transactions_in_period()` | 기간 내 구매 기록을 읽어요. |
| 108 | `print("기간 내 구매 행:", len(transactions))` | 남은 행 수를 출력해요. |
| 110 | `top_articles = choose_top_articles(transactions)` | 인기 상품 3,000개를 골라요. |
| 111 | `transactions = transactions[transactions["article_id"]` | 그 상품의 구매만 남기는 식 시작. |
| 112 | `.isin(top_articles)]` | (이어짐) `isin`은 목록에 포함되면 True예요. |
| 113 | `customer_ids = choose_customers(transactions)` | 그 구매를 한 고객 중 30,000명을 골라요. |
| 114 | `transactions = transactions[transactions["customer_id"]` | 고른 고객의 구매만 남기는 식 시작. |
| 115 | `.isin(customer_ids)]` | (이어짐) 147,801행이 남아요. |
| 117 | `article_count, customer_count = save_sample(transactions, customer_ids)` | 파일을 저장하고 상품 수·고객 수를 받아요. |
| 118 | `print("구매 행:", len(transactions), "\| 고객:", customer_count,` | 결과 규모를 출력해요. |
| 119 | `"\| 상품·사진:", article_count)` | (출력 이어짐) |
| 123 | `zip_path = shutil.make_archive(ZIP_BASE_NAME, "zip", OUTPUT_DIR)` | `OUTPUT_DIR` 안의 파일을 `hm_sample.zip` 하나로 묶고 그 경로를 받아요. |
| 124 | `shutil.rmtree(OUTPUT_DIR)` | 원래 폴더를 지워요. zip과 폴더가 둘 다 있으면 출력 용량이 두 배가 돼요. |
| 125 | `size_mb = Path(zip_path).stat().st_size / 1_000_000` | zip 크기를 MB로 바꿔요. `1_000_000`의 `_`는 읽기 쉽게 쓴 숫자 구분자예요. |
| 126 | `print(f"zip: {zip_path} ({size_mb:.1f} MB)")` | zip 경로와 크기를 소수 첫째 자리까지 출력해요. |
| 129 | `if __name__ == "__main__":` | 이 파일을 직접 실행했을 때만 아래를 실행해요. Kaggle 셀에 붙여 넣어 실행해도 `__name__`이 `"__main__"`이라 실행돼요. |
| 130 | `main()` | 전체 과정을 실행해요. |

**확인 질문 C5** — 68 ~ 70줄에서 사진이 있는지 확인하기 전에 먼저 3,000개를 자르면(`sales_count.index[:3000]`) 어떤 문제가 생길까요?

<details>
<summary><b>▶ 정답 보기</b></summary>

판매 상위 3,000개 중 사진이 없는 상품이 섞여 있으면, 사진을 복사하는 102줄에서 `FileNotFoundError`가 나거나, 그 상품을 거른 뒤에는 3,000개보다 적게 남아요. **사진 확인을 먼저 하고 자르면** '사진이 있는 상품 3,000개'를 정확히 얻을 수 있어요.

</details>

---

## 7. 줄별 해설: `scripts/run_notebook.py`

노트북을 nbconvert로 실행하고 실행 증거를 `outputs/run_log.txt`에 남기는 스크립트예요. `run_nbconvert`가 실행, `summarize_cells`가 셀별 결과 수집, `list_new_figures`가 이번에 저장된 그림 찾기, `build_log`가 기록 문자열 만들기를 맡고 `main()`이 순서대로 불러요. 실행 기록은 노트북 메타데이터(셀 실행 시각)와 파일 수정 시각에서 읽으므로, 사람이 손으로 적은 값이 아니에요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 24 | `PROJECT_ROOT = Path(__file__).resolve().parent.parent` | 이 스크립트 위치(`scripts/`)의 부모, 즉 `A1-1` 폴더. `resolve()`로 절대 경로를 만들어 어디서 실행해도 같은 폴더를 가리켜요. |
| 25 | `NOTEBOOK = PROJECT_ROOT / "notebooks" / "analysis_report.ipynb"` | 실행할 노트북 경로. |
| 26 | `CACHE_DIR = PROJECT_ROOT / "data" / "processed"` | 이미지 캐시 폴더. `--fresh`일 때 지워요. |
| 27 | `FIGURE_DIR = PROJECT_ROOT / "outputs" / "figures"` | 그림 폴더. 이번 실행에서 저장된 그림을 찾을 때 써요. |
| 28 | `LOG_PATH = PROJECT_ROOT / "outputs" / "run_log.txt"` | 실행 기록을 저장할 파일 경로. |
| 29 | `TIMEOUT_SECONDS = 900                 # 셀 하나가 이보다 오래 걸리면 실패` | 셀 하나의 최대 실행 시간(초). 넘으면 nbconvert가 실패로 처리해요. |
| 30 | `PACKAGES = ["numpy", "pandas", "matplotlib", "seaborn", "nbconvert",` | 버전을 기록할 라이브러리 목록 시작. |
| 31 | `"ipykernel"]` | (목록 끝) |
| 33 | `KEY_OUTPUT_PREFIXES = ["구매 행 수:", "고객 수:", "상품 수:", "최대 차이:",` | 노트북 출력 중 로그에 옮길 줄의 시작 문구 목록 시작. 데이터 규모·벡터화 검증·RFM 결과를 보여 주는 줄이에요. |
| 34 | `"F 점수별 고객 수:", "1회 구매 고객 비율:",` | (목록 이어짐) |
| 35 | `"상위 10% 고객의 구매 금액 비중:"]` | (목록 끝) |
| 36 | `SLOW_CELL_COUNT = 5                   # 기록할 오래 걸린 셀 수` | 로그에 적을 '오래 걸린 셀' 개수. |
| 39 | `def run_nbconvert():` | nbconvert 실행 함수 정의. |
| 41 | `command = [sys.executable, "-m", "nbconvert", "--to", "notebook",` | 실행할 명령 목록 시작. `sys.executable`은 지금 이 스크립트를 실행 중인 Python(가상환경의 Python)이에요. `-m nbconvert`로 같은 환경의 nbconvert를 불러요. |
| 42 | `"--execute", "--inplace",` | `--execute`는 셀을 실제로 실행하고, `--inplace`는 결과를 원래 노트북 파일에 덮어써요. |
| 43 | `f"--ExecutePreprocessor.timeout={TIMEOUT_SECONDS}",` | 셀당 시간 제한을 넘겨요. |
| 44 | `NOTEBOOK.name]` | 노트북 파일 이름. 아래에서 작업 폴더를 `notebooks/`로 정하므로 이름만 써요. |
| 46 | `result = subprocess.run(command, cwd=NOTEBOOK.parent,` | `subprocess.run`으로 명령을 실행하고 끝날 때까지 기다려요. `cwd`로 작업 폴더를 `notebooks/`로 바꿔 노트북 안의 `Path.cwd().parent`가 A1-1을 가리키게 해요. |
| 47 | `capture_output=True, text=True,` | `capture_output=True`로 화면 출력을 문자열로 받고, `text=True`로 바이트가 아닌 문자열로 받아요. |
| 48 | `encoding="utf-8", errors="replace")` | UTF-8로 읽고, 해독할 수 없는 글자는 대체 문자로 바꿔 오류를 막아요. |
| 49 | `return result.returncode, result.stdout + result.stderr` | 반환 코드(0이면 성공)와 표준 출력·표준 오류를 합친 문자열을 반환해요. |
| 52 | `def parse_timestamp(text):` | 시각 문자열을 datetime으로 바꾸는 함수 정의. |
| 54 | `return datetime.fromisoformat(text.replace("Z", "+00:00"))` | 노트북 메타데이터 시각은 끝에 `Z`(UTC)가 붙어요. `fromisoformat`이 읽을 수 있게 `+00:00`으로 바꿔요. |
| 57 | `def summarize_cells(notebook):` | 셀별 실행 결과를 요약하는 함수 정의. |
| 59 | `code_cells = []` | 코드 셀 요약을 담을 리스트. |
| 60 | `key_lines = []` | 핵심 출력 줄을 담을 리스트. |
| 61 | `for position, cell in enumerate(notebook["cells"], start=1):` | 모든 셀을 위치 번호(1부터)와 함께 돌아요. 마크다운 셀도 세어야 노트북 화면의 셀 순서와 번호가 맞아요. |
| 62 | `if cell["cell_type"] != "code":` | 코드 셀이 아니면 |
| 63 | `continue` | 건너뛰어요. |
| 64 | `errors = [output for output in cell["outputs"]` | 출력 중 오류(`error`)나 표준 오류(`stderr`) 출력만 골라요. |
| 65 | `if output["output_type"] == "error"` | (조건 이어짐) |
| 66 | `or output.get("name") == "stderr"]` | (조건 이어짐) `get`은 키가 없으면 None을 돌려줘 오류를 막아요. |
| 67 | `timing = cell["metadata"].get("execution", {})` | nbconvert가 기록한 셀 실행 시각 정보. 없으면 빈 사전. |
| 68 | `seconds = None` | 소요 시간 기본값. 시각 정보가 없으면 None으로 남아요. |
| 69 | `if "iopub.execute_input" in timing:` | 실행 시작 시각이 기록되어 있는지 확인해요. |
| 70 | `start = parse_timestamp(timing["iopub.execute_input"])` | 셀 코드가 커널에 들어간 시각. |
| 71 | `end = parse_timestamp(timing["iopub.status.idle"])` | 커널이 셀 실행을 마치고 쉬게 된 시각. |
| 72 | `seconds = (end - start).total_seconds()` | 두 시각의 차이를 초로 바꿔요. |
| 73 | `code_cells.append({"position": position,` | 셀 위치·실행 여부·오류 수·소요 시간을 사전으로 저장하기 시작. |
| 74 | `"executed": cell["execution_count"] is not None,` | `execution_count`가 None이 아니면 실행된 셀이에요. |
| 75 | `"errors": len(errors), "seconds": seconds})` | (오류 수와 소요 시간) |
| 77 | `for output in cell["outputs"]:` | 이 셀의 출력마다 반복해요. |
| 78 | `if output.get("name") != "stdout":` | 표준 출력(`print` 결과)이 아니면 |
| 79 | `continue` | 건너뛰어요. |
| 80 | `for line in "".join(output["text"]).splitlines():` | 출력 문자열을 줄 단위로 나눠 반복해요. |
| 81 | `if line.startswith(tuple(KEY_OUTPUT_PREFIXES)):` | 줄이 핵심 문구 중 하나로 시작하는지 확인해요. `startswith`에 튜플을 주면 하나라도 맞으면 True예요. |
| 82 | `key_lines.append(f"[셀 {position}] {line}")` | 셀 위치를 붙여 핵심 줄 목록에 추가해요. |
| 83 | `return code_cells, key_lines` | 셀 요약과 핵심 줄을 반환해요. |
| 86 | `def list_new_figures(started_at):` | 이번 실행에서 저장된 그림을 찾는 함수 정의. |
| 88 | `figures = []` | 그림 정보를 담을 리스트. |
| 89 | `for path in sorted(FIGURE_DIR.glob("*.png")):` | 그림 폴더의 PNG 파일을 이름순으로 돌아요. |
| 90 | `modified = path.stat().st_mtime` | 파일 수정 시각(초 단위 숫자). |
| 91 | `if modified >= started_at:` | 실행 시작 이후에 수정됐으면, 즉 이번 실행에서 저장됐으면 |
| 92 | `saved_at = datetime.fromtimestamp(modified).strftime("%H:%M:%S")` | 수정 시각을 시:분:초 문자열로 바꿔요. |
| 93 | `size_kb = path.stat().st_size / 1000` | 파일 크기를 KB로 바꿔요. |
| 94 | `figures.append(f"{path.name} ({size_kb:.0f} KB, {saved_at})")` | 이름·크기·저장 시각을 한 줄로 추가해요. |
| 95 | `return figures` | 그림 목록을 반환해요. |
| 98 | `def build_log(info):` | 로그 문자열을 만드는 함수 정의. |
| 100 | `cells = info["cells"]` | 셀 요약 목록. |
| 101 | `cache_note = ("예 (--fresh, 사진 3,000장을 새로 읽음)" if info["fresh"]` | 캐시를 지웠는지에 따라 다른 설명 문구를 고른다(조건 표현식). |
| 102 | `else "아니오 (data/processed 캐시 사용)")` | (이어짐) |
| 103 | `timed = [cell for cell in cells if cell["seconds"] is not None]` | 소요 시간이 기록된 셀만 골라요. |
| 104 | `slowest = sorted(timed, key=lambda cell: cell["seconds"],` | 소요 시간이 긴 순서로 정렬해 앞의 5개만 남겨요. `key`에 준 `lambda`가 정렬 기준(초)을 꺼내요. |
| 105 | `reverse=True)[:SLOW_CELL_COUNT]` | (이어짐) `[:SLOW_CELL_COUNT]`로 앞 5개. |
| 106 | `lines = [` | 로그 줄 목록 시작. |
| 107 | `"A1-1 분석 노트북 실행 기록",` | 제목 줄. |
| 108 | `"=" * 40,` | 구분선. 문자열에 정수를 곱하면 그만큼 반복돼요. |
| 109 | `f"노트북      : {NOTEBOOK.relative_to(PROJECT_ROOT)}",` | 노트북 경로를 A1-1 기준 상대 경로로 적어요. |
| 110 | `f"실행 시작   : {info['started']}",` | 실행 시작 시각. |
| 111 | `f"실행 종료   : {info['finished']}",` | 실행 종료 시각. |
| 112 | `f"소요 시간   : {info['elapsed']:.1f}초",` | 소요 시간(소수 첫째 자리). |
| 113 | `f"캐시 삭제   : {cache_note}",` | 캐시 삭제 여부. |
| 114 | `f"반환 코드   : {info['returncode']} (0이면 성공)",` | nbconvert 반환 코드. |
| 115 | `f"환경        : Python {platform.python_version()}, "` | Python 버전과 |
| 116 | `f"{platform.system()} {platform.release()}",` | 운영체제 이름·버전. |
| 117 | `"라이브러리  : " + ", ".join(f"{name} {version(name)}"` | 라이브러리 이름과 설치 버전을 쉼표로 이어 붙여요. `importlib.metadata.version`이 설치된 버전을 읽어요. |
| 118 | `for name in PACKAGES),` | (이어짐) |
| 119 | `"",` | 빈 줄. |
| 120 | `f"코드 셀     : {len(cells)}개 중 "` | 코드 셀 수와 |
| 121 | `f"{sum(cell['executed'] for cell in cells)}개 실행, "` | 실행된 셀 수(True를 1로 세어 합산)와 |
| 122 | `f"오류·stderr 출력 {sum(cell['errors'] for cell in cells)}건",` | 오류·stderr 출력 수. |
| 123 | `"오래 걸린 셀 (전체 셀 기준 위치):",` | 다음 목록의 제목. |
| 125 | `lines += [f"  셀 {cell['position']:>2}: {cell['seconds']:.2f}초"` | 오래 걸린 셀마다 '셀 위치: 초' 줄을 추가해요. `:>2`는 두 칸 오른쪽 정렬이에요. |
| 126 | `for cell in slowest]` | (이어짐) |
| 127 | `lines += ["", f"이번 실행에서 저장된 그림: {len(info['figures'])}개"]` | 그림 목록 제목. |
| 128 | `lines += [f"  {name}" for name in info["figures"]]` | 그림마다 한 줄씩 추가해요. |
| 129 | `lines += ["", "핵심 결과 출력:"]` | 핵심 출력 제목. |
| 130 | `lines += [f"  {line}" for line in info["key_lines"]]` | 핵심 줄마다 한 줄씩 추가해요. |
| 131 | `lines += ["", "nbconvert 출력:", info["nbconvert_output"].strip()]` | nbconvert 화면 출력 전체를 덧붙여요. |
| 132 | `return "\n".join(lines) + "\n"` | 줄 목록을 줄바꿈으로 이어 하나의 문자열로 반환해요. |
| 135 | `def main():` | 전체 순서를 연결하는 함수 정의. |
| 136 | `fresh = "--fresh" in sys.argv` | 명령줄 인자에 `--fresh`가 있는지 확인해요. |
| 137 | `if fresh and CACHE_DIR.exists():` | 있고 캐시 폴더가 있으면 |
| 138 | `shutil.rmtree(CACHE_DIR)` | 캐시 폴더를 통째로 지워 사진을 새로 읽게 해요. |
| 140 | `started_at = time.time()` | 실행 시작 시각(초 단위 숫자). 소요 시간과 그림 저장 시각 비교에 써요. |
| 141 | `started = datetime.now().astimezone().isoformat(timespec="seconds")` | 사람이 읽을 시작 시각. `astimezone()`으로 PC의 시간대(+09:00)를 붙여요. |
| 142 | `returncode, nbconvert_output = run_nbconvert()` | 노트북을 실행해요. |
| 143 | `elapsed = time.time() - started_at` | 소요 시간(초). |
| 144 | `finished = datetime.now().astimezone().isoformat(timespec="seconds")` | 종료 시각. |
| 146 | `notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))` | 실행이 끝난 노트북 파일을 JSON으로 읽어요. `.ipynb`는 JSON 형식이에요. |
| 147 | `cells, key_lines = summarize_cells(notebook)` | 셀 요약과 핵심 줄을 얻어요. |
| 148 | `log_text = build_log({` | 로그 문자열을 만드는 호출 시작. 필요한 값을 사전 하나로 넘겨요. |
| 149 | `"started": started, "finished": finished, "elapsed": elapsed,` | (시각 정보) |
| 150 | `"fresh": fresh, "returncode": returncode, "cells": cells,` | (실행 조건과 결과) |
| 151 | `"key_lines": key_lines, "figures": list_new_figures(started_at),` | (핵심 줄과 그림 목록) |
| 152 | `"nbconvert_output": nbconvert_output,` | (nbconvert 출력) |
| 154 | `LOG_PATH.write_text(log_text, encoding="utf-8")` | 로그를 UTF-8 파일로 저장해요. |
| 155 | `print(log_text)` | 화면에도 출력해요. |
| 157 | `has_errors = any(cell["errors"] for cell in cells)` | 오류가 있는 셀이 하나라도 있는지 확인해요. |
| 158 | `if returncode != 0 or has_errors:` | nbconvert가 실패했거나 셀 오류가 있으면 |
| 159 | `sys.exit(1)` | 종료 코드 1로 끝내 실패를 알려요. 자동화 도구가 이 값으로 성공 여부를 판단할 수 있어요. |
| 162 | `if __name__ == "__main__":` | 이 파일을 직접 실행했을 때만 아래를 실행해요. |
| 163 | `main()` | 전체 과정을 실행해요. |

**확인 질문 C6** — 91줄에서 실행을 시작한 뒤에 수정된 그림만 고르는 이유는 무엇일까요? 이 조건이 없으면, 노트북이 그림 저장에 실패해도 로그가 어떻게 보일까요?

<details>
<summary><b>▶ 정답 보기</b></summary>

그림 폴더에는 이전 실행에서 저장한 PNG가 그대로 남아 있어요. 시각 조건 없이 폴더의 파일을 모두 적으면, 이번 실행에서 그림 저장이 실패해도 예전 그림 9개가 그대로 기록되어 **성공한 것처럼 보여요**. 실행 시작 이후에 수정된 파일만 고르면 이번 실행이 실제로 만든 그림만 남아요.

</details>

---

## 8. 줄별 해설: `notebooks/analysis_report.ipynb`

위치는 `셀 N`(마크다운 셀을 포함한 전체 셀 기준 1부터)과 셀 ID, 셀 내부 원본 줄 번호(1부터)예요. 실행 번호 `In [n]`과는 달라요. import 줄과 주석 줄은 제외했어요.

### 셀 2 · `a331688c` · A1-1 H&M 고객 분석 리포트: 단골 찾기

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 11 | `PROJECT_ROOT = Path.cwd().parent` | 현재 폴더(`notebooks/`)의 부모, 즉 `A1-1` 폴더를 프로젝트 루트로 잡아요. 노트북을 `notebooks/`에서 실행한다는 전제예요. |
| 12 | `sys.path.insert(0, str(PROJECT_ROOT / "src"))` | `src` 폴더를 모듈 검색 경로 맨 앞에 넣어 `pipeline.py`를 import할 수 있게 해요. |
| 15 | `DATA_DIR = PROJECT_ROOT / "data" / "raw"` | 샘플 데이터 폴더 경로. |
| 16 | `IMAGE_DIR = DATA_DIR / "images"` | 상품 사진 폴더 경로. |
| 17 | `IMAGE_CACHE = PROJECT_ROOT / "data" / "processed" / "images_96x64.npz"` | 줄인 이미지 배열을 저장할 캐시 파일 경로. 파일 이름에 크기(96x64)를 넣어 크기를 바꾸면 다른 캐시를 쓰게 해요. |
| 18 | `FIGURE_DIR = PROJECT_ROOT / "outputs" / "figures"` | 그림 저장 폴더 경로. |
| 19 | `FIGURE_DIR.mkdir(parents=True, exist_ok=True)` | 그림 폴더가 없으면 만들어요. |
| 21 | `IQR_MULTIPLIER = 1.5` | IQR 배수. 노트북 전체에서 이 이름으로 써요. |
| 22 | `PRICE_LABEL = "price (변환된 가격)"` | 가격 축 레이블. 변환된 값이라는 것을 그림마다 밝히려고 상수로 둬요. |
| 25 | `KOREAN_FONTS = ["Malgun Gothic", "AppleGothic", "NanumGothic",` | 한글을 지원하는 글꼴 후보 목록 시작(Windows·macOS·Linux 순). |
| 26 | `"Noto Sans CJK KR"]` | (목록 이어짐) |
| 27 | `installed_fonts = {font.name for font in font_manager.fontManager.ttflist}` | Matplotlib이 아는 글꼴 이름을 집합(set)으로 모아요. 집합은 `in` 검사가 빨라요. |
| 28 | `for font_name in KOREAN_FONTS:` | 후보를 순서대로 확인해요. |
| 29 | `if font_name in installed_fonts:` | 설치돼 있으면 |
| 30 | `plt.rcParams["font.family"] = font_name` | 그 글꼴을 기본 글꼴로 지정하고 |
| 31 | `break` | 더 찾지 않고 반복을 끝내요. |
| 32 | `plt.rcParams["axes.unicode_minus"] = False  # 마이너스 기호 깨짐 방지` | 한글 글꼴에서 음수 기호가 네모로 깨지는 것을 막아요. |
| 33 | `sns.set_theme(style="whitegrid", font=plt.rcParams["font.family"])` | Seaborn 기본 스타일(흰 바탕 격자)을 적용하면서 고른 글꼴을 유지해요. |
| 34 | `pd.set_option("display.float_format", "{:,.4f}".format)` | 표의 실수를 천 단위 쉼표와 소수 넷째 자리로 보여 준다(표시만 바뀌고 값은 그대로예요). 가격이 0.02 수준이라 넷째 자리까지 필요해요. |
| 35 | `pd.set_option("display.width", 120)` | 표 출력 폭을 넓혀요. |
| 36 | `pd.set_option("display.max_columns", 40)` | 35개 컬럼 중 최대 40개까지 생략 없이 보여 줘요. |
| 39 | `def save_figure(fig, file_name):` | 그림 저장 도우미 함수 정의. |
| 41 | `fig.savefig(FIGURE_DIR / file_name, dpi=120, bbox_inches="tight")` | 그림을 PNG로 저장해요. `bbox_inches="tight"`는 여백을 잘라 제목이 잘리지 않게 해요. |

### 셀 4 · `daa8ba05` · 1. 데이터 로드와 기본 탐색

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `analyzer = DataAnalyzer(DATA_DIR)` | 데이터 폴더 경로를 넘겨 분석 객체를 만들어요. 아직 파일을 읽지 않아요. |
| 2 | `raw_df = analyzer.load_data()` | 세 CSV를 읽어 합치고 `self.df`에 저장해요. 반환값을 `raw_df`로도 받아요. |
| 3 | `raw_df.head()` | 앞 5행을 표시해요. |

### 셀 5 · `8d3e0ee9` · 1. 데이터 로드와 기본 탐색

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `raw_df.info()` | 컬럼별 자료형·결측 아닌 개수·메모리를 출력해요. |

### 셀 6 · `06752d01` · 1. 데이터 로드와 기본 탐색

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `raw_df.describe()` | 수치·날짜 컬럼의 개수·평균·최솟값·사분위수·최댓값·표준편차를 표시해요. |

### 셀 7 · `50b3c8f0` · 1. 데이터 로드와 기본 탐색

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `print("구매 행 수:", len(raw_df))` | 구매 행 수. |
| 2 | `print("고객 수:", raw_df["customer_id"].nunique())` | 고유 고객 수. |
| 3 | `print("상품 수:", raw_df["article_id"].nunique())` | 고유 상품 수. |
| 4 | `print("기간:", raw_df["t_dat"].min().date(), "~", raw_df["t_dat"].max().date())` | 가장 이른·늦은 구매일. `.date()`로 시각 없이 날짜만 보여 줘요. |
| 5 | `print("판매 채널 비율(1=매장, 2=온라인):",` | 채널 비율 출력 시작. |
| 6 | `raw_df["sales_channel_id"].value_counts(normalize=True)` | `value_counts(normalize=True)`는 개수 대신 비율을 줘요. |
| 7 | `.round(3).to_dict())` | 소수 셋째 자리로 반올림해 사전으로 바꿔요. |
| 8 | `print("완전히 같은 행:", int(raw_df.duplicated().sum()))` | `duplicated()`는 앞에 똑같은 행이 있으면 True예요. 합계가 완전히 같은 행 수예요. |

### 셀 10 · `390daf72` · 2. 결측치 처리

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `analyzer.summarize_missing()` | 결측이 있는 컬럼과 개수·비율 표. |

### 셀 11 · `e6e6bdbe` · 2. 결측치 처리

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `age_before = analyzer.df["age"].copy()   # 대치 영향 확인용 원본 사본` | 대치하기 전 나이 컬럼을 `copy()`로 따로 보관해요. 아래 점검 셀에서 대치 전후를 비교하는 데 써요. 복사하지 않으면 대치 후 값이 같이 바뀌어 비교할 수 없어요. |
| 5 | `reports = {` | 처리 결과를 모을 사전 시작. |
| 6 | `"flags": analyzer.handle_missing_values(` | FN·Active 처리 호출 시작. |
| 7 | `strategy="constant", columns=["FN", "Active"], fallback_value=0),` | 빈칸을 0(구독·활성 아님)으로 채워요. |
| 8 | `"club_member_status": analyzer.handle_missing_values(` | 회원 상태 처리 호출 시작. |
| 9 | `strategy="group_mode", group_col="Active",` | 같은 Active 값끼리의 최빈값으로 채워요. |
| 10 | `columns=["club_member_status"], fallback_value="UNKNOWN"),` | 그룹에 값이 하나도 없으면 `UNKNOWN`. |
| 11 | `"fashion_news_frequency": analyzer.handle_missing_values(` | 뉴스 수신 빈도 처리 호출 시작. |
| 12 | `strategy="group_mode", group_col="FN",` | 같은 FN 값끼리의 최빈값으로 채워요. |
| 13 | `columns=["fashion_news_frequency"], fallback_value="NONE"),` | 그룹에 값이 없으면 `NONE`. |
| 14 | `"age": analyzer.handle_missing_values(` | 나이 처리 호출 시작. |
| 15 | `strategy="group_median", group_col="club_member_status",` | 같은 회원 상태끼리의 중앙값으로 채워요. 회원 상태를 먼저 채웠으므로 그룹 키에 결측이 없어요. |
| 16 | `columns=["age"]),` | 대체값을 안 줬으므로 남은 결측은 전체 중앙값으로 채워져요. |
| 17 | `"detail_desc": analyzer.handle_missing_values(` | 상세 설명 처리 호출 시작. |
| 18 | `strategy="group_mode", group_col="product_code",` | 같은 상품코드(색만 다른 같은 상품)끼리의 최빈값으로 채워요. |
| 19 | `columns=["detail_desc"], fallback_value=""),` | 그룹에 설명이 없으면 빈 문자열. |
| 21 | `for name, report in reports.items():` | 사전의 (이름, 결과) 쌍마다 반복해요. |
| 22 | `print(name, report)` | 처리 건수를 출력해요. |
| 24 | `print("처리 후 남은 결측 컬럼 수:", len(analyzer.summarize_missing()))` | 처리 후 결측이 남은 컬럼 수(0이어야 해요). |
| 25 | `print("회원 상태별 나이 중앙값:",` | 회원 상태별 나이 중앙값 출력 시작. |
| 26 | `analyzer.df.groupby("club_member_status")["age"].median().to_dict())` | 그룹 중앙값이 서로 다른지 확인해 그룹 대치의 근거로 삼아요. |

### 셀 12 · `047f6a98` · 2. 결측치 처리

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 3 | `age_after = analyzer.df["age"]` | 대치 후 나이 컬럼. |
| 4 | `was_imputed = age_before.isna()` | 대치 전에 비어 있던 행이면 True인 조건. 채운 행만 골라낼 때 써요. |
| 5 | `status = analyzer.df["club_member_status"]` | 그룹 기준(회원 상태) 컬럼을 짧은 이름으로 꺼내요. |
| 6 | `print(f"대치한 행: {was_imputed.sum()}행 ({was_imputed.mean() * 100:.2f}%)")` | 채운 행 수와 비율을 출력해요. `mean()`은 True 비율이에요. |
| 7 | `print("채운 값 종류:", age_after[was_imputed].value_counts().to_dict())` | 채운 행에 들어간 값의 종류와 개수. 값이 그룹 중앙값 몇 개뿐이면 분산이 줄어든다는 증거예요. |
| 8 | `pd.DataFrame({` | 그룹별 비교 표를 만드는 식 시작. |
| 9 | `"observed_mean": age_before.groupby(status).mean(),` | 대치 전 관측값만으로 낸 그룹 평균. `mean()`은 NaN을 빼고 계산해요. |
| 10 | `"observed_std": age_before.groupby(status).std(),` | 대치 전 관측값의 그룹 표준편차. |
| 11 | `"after_std": age_after.groupby(status).std(),` | 대치 후 그룹 표준편차. |
| 12 | `"imputed_rows": was_imputed.groupby(status).sum(),` | 그룹별로 채운 행 수. |
| 13 | `}).assign(std_change_pct=lambda table: (table["after_std"]` | `assign`으로 표준편차 변화율(%) 컬럼을 덧붙여요. `lambda table:`은 방금 만든 표를 받아 계산하는 짧은 함수예요. |
| 14 | `/ table["observed_std"] - 1) * 100)` | (이어짐) 대치 후 ÷ 대치 전 − 1, ×100. 음수면 분산이 줄었다는 뜻이에요. |

### 셀 15 · `23023051` · 3. 피처 엔지니어링: 텍스트·이미지

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `analyzer.add_text_features(name_col="prod_name", desc_col="detail_desc")` | 상품명 단어 수·설명 글자 수 컬럼을 추가해요. |
| 3 | `article_ids = sorted(analyzer.df["article_id"].unique())` | 상품 ID를 정렬해 고정된 순서의 목록을 만들어요. 캐시의 순서 비교도 이 순서를 기준으로 해요. |
| 4 | `images = load_product_images(IMAGE_DIR, article_ids, cache_path=IMAGE_CACHE)` | 사진 3,000장을 `(3000, 96, 64, 3)` 배열로 읽어요. 캐시가 있으면 캐시를 읽어요. |
| 5 | `print("이미지 배열:", images.shape, images.dtype)` | 배열 모양과 자료형(uint8)을 출력해요. |
| 6 | `print("흑백 변환 후:", to_grayscale(images).shape)` | 흑백 변환 후 모양 `(3000, 96, 64)`을 확인해요. |
| 8 | `image_features = analyzer.add_image_features(images, article_ids)` | 이미지 피처를 계산해 `self.df`에 붙이고 상품별 피처 표를 받아요. |
| 9 | `print("이미지가 연결된 상품 수:", len(image_features))` | 이미지가 연결된 상품 수(3,000). |
| 10 | `image_features.head()` | 상품별 피처 표 앞 5행. |

### 셀 16 · `8bcf6c81` · 3. 피처 엔지니어링: 텍스트·이미지

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 2 | `sample_index = [0, 1, 2]` | 비교할 이미지 번호 3개. |
| 3 | `gray_samples = to_grayscale(images[sample_index])` | 3장만 흑백으로 바꿔요. 리스트로 인덱싱하면 `(3, 96, 64)`. |
| 4 | `loop_means = [gray_samples[i].mean() for i in range(len(sample_index))]` | 반복문(리스트 컴프리헨션)으로 한 장씩 평균을 계산해요. |
| 5 | `print("axis 연산:", image_features["image_mean"].iloc[sample_index]` | axis 연산 결과 출력 시작. |
| 6 | `.round(4).tolist())` | (이어짐) 소수 넷째 자리로 반올림해 리스트로 바꿔요. |
| 7 | `print("반복문   :", np.round(loop_means, 4).tolist())` | 반복문 결과를 같은 자리로 출력해요. |
| 8 | `print("최대 차이:", float(np.max(np.abs(` | 두 결과의 최대 차이 출력 시작. |
| 9 | `image_features["image_mean"].iloc[sample_index].to_numpy()` | axis 연산 결과를 NumPy 배열로 꺼내요. |
| 10 | `- np.array(loop_means)))))` | 반복문 결과를 빼서 절댓값의 최댓값을 구해요. 0.0이면 완전히 같아요. |

### 셀 17 · `82d85210` · 3. 피처 엔지니어링: 텍스트·이미지

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 2 | `articles = analyzer.summarize_articles()` | 상품 단위 요약 표(3,000행)를 만들어요. |
| 3 | `colour_check = (articles.groupby("perceived_colour_value_name")` | 원본의 체감 색 밝기 라벨별로 묶는 식 시작. |
| 4 | `.agg(products=("article_id", "size"),` | 라벨별 상품 수. |
| 5 | `image_mean=("image_mean", "mean"),` | 라벨별 사진 평균 밝기의 평균. |
| 6 | `image_std=("image_std", "mean"),` | 라벨별 명암 대비의 평균. |
| 7 | `dark_pixel_ratio=("image_hist_1", "mean"))` | 라벨별 어두운 픽셀(0 ~ 63) 비율의 평균. |
| 8 | `.sort_values("image_mean"))` | 평균 밝기 순으로 정렬해요. |
| 9 | `colour_check` | 표를 표시해요. |

### 셀 20 · `d4c4bdbc` · 4. IQR 이상치 탐지와 처리

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `outlier_rows = []` | 컬럼별 결과를 모을 빈 리스트. |
| 2 | `targets = [("price", None), ("age", None), ("units_sold", articles)]` | (컬럼, 표) 쌍 목록. `None`이면 `self.df`, 표를 주면 그 표에서 찾아요. |
| 3 | `for column, table in targets:` | 쌍마다 반복해요. |
| 4 | `data = analyzer.df if table is None else table` | 비율 계산에 쓸 실제 표를 골라요. 조건 표현식(`A if 조건 else B`)이에요. |
| 5 | `outliers, lower, upper = analyzer.detect_outliers(` | 이상치 행과 경계를 받아요. |
| 6 | `column, threshold=IQR_MULTIPLIER, data=table)` | (인자) 컬럼, 배수, 표. |
| 7 | `outlier_rows.append({` | 한 컬럼의 결과를 사전으로 만들어 추가하기 시작. |
| 8 | `"column": column, "rows": len(data),` | 컬럼 이름과 전체 행 수. |
| 9 | `"lower": lower, "upper": upper,` | 하한과 상한. |
| 10 | `"outlier_count": len(outliers),` | 이상치 개수. |
| 11 | `"outlier_pct": len(outliers) / len(data) * 100,` | 이상치 비율(%). |
| 12 | `"max_value": data[column].max(),` | 최댓값(얼마나 극단적인지 확인). |
| 14 | `outlier_table = pd.DataFrame(outlier_rows).set_index("column")` | 사전 리스트를 표로 만들고 컬럼 이름을 행 이름으로 써요. |
| 15 | `outlier_table` | 표를 표시해요. |

### 셀 21 · `0e3d64c1` · 4. IQR 이상치 탐지와 처리

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `clipped_df = analyzer.clip_outliers(["price", "age"],` | 구매 단위 price·age를 경계로 자른 사본. |
| 2 | `threshold=IQR_MULTIPLIER)` | (인자) 배수. |
| 3 | `clipped_articles = analyzer.clip_outliers(["units_sold"],` | 상품 단위 판매 수량을 자른 사본. |
| 4 | `threshold=IQR_MULTIPLIER,` | (인자) 배수. |
| 5 | `data=articles)` | (인자) 상품 단위 표를 지정해요. |
| 7 | `panels = [("price", analyzer.df, clipped_df, PRICE_LABEL),` | (컬럼, 처리 전 표, 처리 후 표, 축 이름) 목록 시작. |
| 8 | `("age", analyzer.df, clipped_df, "나이 (세)"),` | (목록 이어짐) |
| 9 | `("units_sold", articles, clipped_articles, "상품별 판매 수량 (개)")]` | (목록 끝) |
| 10 | `fig, axes = plt.subplots(2, 3, figsize=(14, 8))` | 2행 3열 그림 칸. 위 행은 처리 전, 아래 행은 처리 후. |
| 11 | `for col_index, (column, before, after, label) in enumerate(panels):` | 칸 번호와 목록 항목을 함께 꺼내요. |
| 12 | `sns.boxplot(y=before[column], ax=axes[0, col_index], color="#9db4d6")` | 위 칸에 처리 전 박스플롯을 그려요. |
| 13 | `sns.boxplot(y=after[column], ax=axes[1, col_index], color="#e3a67a")` | 아래 칸에 처리 후 박스플롯을 그려요. |
| 14 | `axes[0, col_index].set(title=f"{column} 처리 전",` | 위 칸 제목·축 레이블 지정 시작. |
| 15 | `xlabel=f"{column} (원본, {len(before):,}행)",` | x축 레이블에 컬럼 이름과 처리 전 행 수를 적어요. 박스플롯은 y축만 쓰지만, 미션 조건(모든 차트에 축 레이블)에 맞춰 x축도 무엇을 그렸는지 밝혀요. |
| 16 | `ylabel=label)` | (y축 레이블) |
| 17 | `axes[1, col_index].set(title=f"{column} 처리 후 (IQR 경계로 자름)",` | 아래 칸 제목과 y축 레이블 지정 시작. |
| 18 | `xlabel=f"{column} (자른 값, {len(after):,}행)",` | 아래 칸 x축 레이블. 자르기는 행을 지우지 않으므로 행 수가 위 칸과 같아요. |
| 19 | `ylabel=label)` | (인자 이어짐) |
| 20 | `fig.suptitle("IQR 이상치 처리 전후 박스플롯")` | 전체 제목. |
| 21 | `fig.tight_layout()` | 칸끼리 글자가 겹치지 않게 간격을 자동 조정해요. |
| 22 | `save_figure(fig, "01_boxplot_outlier_before_after.png")` | PNG로 저장해요. |
| 23 | `plt.show()` | 화면에 표시해요. |

### 셀 22 · `d644b242` · 4. IQR 이상치 탐지와 처리

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `pd.concat({` | 두 요약 표를 옆으로 붙이는 식 시작. 사전 키가 위쪽 컬럼 이름이 돼요. |
| 2 | `"before": analyzer.summarize_numeric(["price", "age"]),` | 처리 전 요약. |
| 3 | `"after": analyzer.summarize_numeric(["price", "age"], data=clipped_df),` | 처리 후 요약(`data`로 사본 지정). |
| 4 | `}, axis=1)` | `axis=1`은 옆으로(컬럼 방향) 붙인다는 뜻이에요. |

### 셀 25 · `6da993fa` · 5. 기술 통계와 분포

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `print("[구매 단위]")` | 구분 제목 출력. |
| 2 | `display(analyzer.summarize_numeric(["price", "age"]))` | 구매 단위 통계 표. 셀 중간 표는 `display()`로 보여 줘요. |
| 3 | `print("[상품 단위]")` | 구분 제목 출력. |
| 4 | `ARTICLE_NUMERIC = ["units_sold", "avg_price", "name_word_count",` | 상품 단위로 볼 컬럼 목록 시작. |
| 5 | `"desc_length", "image_mean", "image_std", "image_edge"]` | (목록 이어짐) |
| 6 | `analyzer.summarize_numeric(ARTICLE_NUMERIC, data=articles)` | 상품 단위 통계 표. |

### 셀 26 · `1dec5c75` · 5. 기술 통계와 분포

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `fig, axes = plt.subplots(2, 2, figsize=(12, 8))` | 2×2 그림 칸. |
| 2 | `sns.histplot(clipped_df["price"], bins=40, ax=axes[0, 0])` | 왼쪽 위: 자른 가격의 히스토그램(40구간). |
| 3 | `axes[0, 0].set(title="구매 가격 분포 (이상치 처리 후)",` | 제목·축 레이블 지정 시작. |
| 4 | `xlabel=PRICE_LABEL, ylabel="구매 행 수")` | (인자 이어짐) |
| 5 | `sns.histplot(analyzer.df.drop_duplicates("customer_id")["age"],` | 오른쪽 위: 고객마다 한 행만 남겨 나이 히스토그램을 그려요. 구매 행으로 그리면 많이 산 고객이 여러 번 세어져요. |
| 6 | `bins=40, ax=axes[0, 1])` | (인자 이어짐) |
| 7 | `axes[0, 1].set(title="고객 나이 분포 (고객 1명당 1번)",` | 제목 지정 시작. |
| 8 | `xlabel="나이 (세)", ylabel="고객 수")` | (축 레이블) |
| 9 | `sns.histplot(articles["image_mean"], bins=30, ax=axes[1, 0])` | 왼쪽 아래: 상품별 사진 밝기 히스토그램. |
| 10 | `axes[1, 0].set(title="상품 사진 밝기 분포",` | 제목 지정 시작. |
| 11 | `xlabel="image_mean (0=검정, 255=흰색)", ylabel="상품 수")` | (축 레이블) |
| 12 | `sns.histplot(articles["desc_length"], bins=30, ax=axes[1, 1])` | 오른쪽 아래: 상품별 설명 글자 수 히스토그램. |
| 13 | `axes[1, 1].set(title="상세 설명 글자 수 분포",` | 제목 지정 시작. |
| 14 | `xlabel="desc_length (글자)", ylabel="상품 수")` | (축 레이블) |
| 15 | `fig.tight_layout()` | 간격 자동 조정. |
| 16 | `save_figure(fig, "02_histograms.png")` | PNG로 저장. |
| 17 | `plt.show()` | 화면에 표시. |

### 셀 29 · `7822b638` · 6. 상관 분석

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `CORR_COLUMNS = ["units_sold", "avg_price", "image_mean", "image_std",` | 상관을 볼 상품 단위 컬럼 목록 시작. |
| 2 | `"image_edge", "name_word_count", "desc_length"]` | (목록 이어짐) |
| 3 | `pearson_raw = analyzer.calculate_correlations(CORR_COLUMNS, data=articles)` | 원본 상품 표의 Pearson 상관행렬. |
| 4 | `spearman_clipped = analyzer.calculate_correlations(` | 판매량을 자른 상품 표의 Spearman 상관행렬 계산 시작. |
| 5 | `CORR_COLUMNS, data=clipped_articles, method="spearman")` | (인자) 컬럼, 사본, 방식. |
| 7 | `pairs = [("image_mean", "image_std"), ("image_mean", "avg_price"),` | 해석할 변수 쌍 목록 시작. |
| 8 | `("image_edge", "avg_price"), ("desc_length", "avg_price"),` | (이어짐) |
| 9 | `("image_mean", "units_sold"), ("avg_price", "units_sold")]` | (끝) |
| 10 | `pd.DataFrame({` | 쌍별 비교 표를 만드는 식 시작. |
| 11 | `"pair": [f"{a} - {b}" for a, b in pairs],` | 쌍 이름 문자열 리스트. |
| 12 | `"pearson_raw": [pearson_raw.loc[a, b] for a, b in pairs],` | 행렬에서 `loc[a, b]`로 해당 쌍의 Pearson 값을 꺼내요. |
| 13 | `"spearman_clipped": [spearman_clipped.loc[a, b] for a, b in pairs],` | 같은 쌍의 Spearman 값. |
| 14 | `}).set_index("pair").round(3)` | 쌍 이름을 행 이름으로 쓰고 소수 셋째 자리로 반올림해요. |

### 셀 30 · `c3131fd9` · 6. 상관 분석

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `fig, ax = plt.subplots(figsize=(8, 6.5))` | 그림 한 칸 생성. |
| 2 | `sns.heatmap(spearman_clipped, annot=True, fmt=".2f", cmap="RdBu_r",` | 상관행렬 히트맵. `annot=True`는 칸에 숫자 표시, `RdBu_r`은 음수 파랑·양수 빨강. |
| 3 | `vmin=-1, vmax=1, ax=ax)` | 색 범위를 −1 ~ 1로 고정해 0이 흰색이 되게 해요. |
| 4 | `ax.set(title="상품 단위 변수 상관행렬 (Spearman, 판매량 이상치 처리 후)",` | 제목 지정 시작. |
| 5 | `xlabel="변수", ylabel="변수")` | (축 레이블) |
| 6 | `save_figure(fig, "03_heatmap_correlation.png")` | PNG로 저장. |
| 7 | `plt.show()` | 화면에 표시. |

### 셀 31 · `c77ffdc6` · 6. 상관 분석

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `COLOUR_ORDER = ["Dark", "Medium Dusty", "Medium", "Bright",` | 색 밝기 라벨을 어두운 순서로 정한 목록 시작. |
| 2 | `"Dusty Light", "Light"]` | (목록 끝) |
| 3 | `scatter_data = articles[articles["perceived_colour_value_name"]` | 목록에 있는 라벨의 상품만 고르는 식 시작. Undefined 1개가 빠져요. |
| 4 | `.isin(COLOUR_ORDER)]` | (이어짐) |
| 5 | `fig, ax = plt.subplots(figsize=(9, 6))` | 그림 한 칸 생성. |
| 6 | `sns.scatterplot(data=scatter_data, x="image_mean", y="avg_price",` | x=사진 밝기, y=평균 가격 산점도 시작. |
| 7 | `hue="perceived_colour_value_name", hue_order=COLOUR_ORDER,` | 점 색을 원본 색 라벨로 나눠요. |
| 8 | `palette="viridis", alpha=0.6, s=18, ax=ax)` | 어두움→밝음이 보라→노랑으로 보이게 `viridis` 색표를 쓰고, 반투명(`alpha`)·작은 점(`s`)으로 겹친 정도가 보이게 해요. |
| 9 | `ax.set(title="상품 사진 밝기와 평균 가격 (상품 3,000개)",` | 제목 지정 시작. |
| 10 | `xlabel="image_mean (사진 평균 밝기, 0~255)", ylabel=PRICE_LABEL)` | (축 레이블) |
| 11 | `ax.legend(title="원본 색 밝기 라벨")` | 범례 제목. |
| 12 | `save_figure(fig, "04_scatter_image_price.png")` | PNG로 저장. |
| 13 | `plt.show()` | 화면에 표시. |
| 15 | `print("밝기 4분위별 평균 가격·판매 수량:")` | 다음 표의 제목을 출력해요. |
| 16 | `brightness_quartile = pd.qcut(articles["image_mean"], 4,` | `pd.qcut`으로 사진 밝기를 같은 상품 수(750개씩)의 4구간으로 나눠요. |
| 17 | `labels=["Q1 어두움", "Q2", "Q3", "Q4 밝음"])` | (구간 이름) |
| 18 | `articles.groupby(brightness_quartile, observed=True).agg(` | 밝기 구간별로 묶어 집계 시작. `observed=True`는 실제로 있는 구간만 남겨요. |
| 19 | `products=("article_id", "size"), avg_price=("avg_price", "mean"),` | 구간별 상품 수와 평균 가격. |
| 20 | `mean_units=("units_sold", "mean"),` | 평균 판매 수량. |
| 21 | `median_units=("units_sold", "median"))` | 판매 수량 중앙값. |

### 셀 34 · `a79b47a9` · 7. 범주형·시계열 분석

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `group_units = (analyzer.df["product_group_name"].value_counts().head(8))` | 상품군별 판매 행 수를 많은 순으로 세어 상위 8개를 골라요. |
| 2 | `fig, ax = plt.subplots(figsize=(10, 5))` | 그림 한 칸 생성. |
| 3 | `sns.barplot(x=group_units.values, y=group_units.index, ax=ax,` | 가로 막대그래프. 상품군 이름이 길어 y축에 둬요. |
| 4 | `color="#5b8fc9")` | (막대 색) |
| 5 | `ax.set(title="상품군별 판매 수량 상위 8개", xlabel="판매 수량 (구매 행 수)",` | 제목·축 레이블 지정 시작. |
| 6 | `ylabel="상품군")` | (y축 레이블) |
| 7 | `save_figure(fig, "05_bar_product_group.png")` | PNG로 저장. |
| 8 | `plt.show()` | 화면에 표시. |
| 9 | `print("상위 3개 상품군 비중(%):",` | 상위 3개 상품군 비중 출력 시작. |
| 10 | `(group_units.head(3) / len(analyzer.df) * 100).round(1).to_dict())` | 상품군 행 수 ÷ 전체 행 수 × 100. |

### 셀 35 · `eb98edd1` · 7. 범주형·시계열 분석

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `weekly = analyzer.calculate_weekly_sales()` | 주별 판매 수량·매출·고객 수·포함 날짜 수 표. |
| 2 | `weekly["avg_price_per_unit"] = weekly["revenue"] / weekly["units_sold"]` | 상품 1개당 평균 가격 = 매출 ÷ 판매 수량. |
| 3 | `display(weekly)` | 표를 표시한다(Jupyter의 `display`). |
| 5 | `full_weeks = weekly[weekly["day_count"] == 7]` | 7일이 모두 포함된 주만 남겨요. 일부 날짜만 있는 첫 주·마지막 주를 같은 선에 그리면 판매 수량이 왜곡돼요. |
| 6 | `fig, axes = plt.subplots(2, 1, figsize=(11, 8), sharex=True)` | 위아래 2칸 그림. `sharex=True`로 x축(날짜)을 공유해요. |
| 7 | `axes[0].plot(full_weeks.index, full_weeks["units_sold"], marker="o",` | 위 칸: 주별 판매 수량 선 그래프. |
| 8 | `label="판매 수량")` | (선 이름) |
| 9 | `axes[0].set(title="주별 판매 수량 추이 (7일이 모두 포함된 주)",` | 제목 지정 시작. |
| 10 | `xlabel="주 시작일 (월요일)", ylabel="판매 수량 (개)")` | x축·y축 레이블. `sharex=True`로 아래 칸과 x축을 공유하지만 위 칸에도 레이블을 둬요. |
| 11 | `axes[0].tick_params(labelbottom=True)   # 위 칸에도 날짜 눈금 표시` | `sharex=True`이면 위 칸의 날짜 눈금이 기본으로 숨겨져요. `labelbottom=True`로 다시 보이게 해요. |
| 12 | `axes[1].plot(full_weeks.index, full_weeks["avg_price_per_unit"],` | 아래 칸: 주별 1개당 평균 가격 선 그래프. |
| 13 | `marker="o", color="#d1603d")` | (점 표시와 선 색) |
| 14 | `axes[1].set(title="주별 상품 1개당 평균 가격 추이", xlabel="주 시작일 (월요일)",` | 제목·x축 레이블 지정 시작. |
| 15 | `ylabel=PRICE_LABEL)` | (y축 레이블) |
| 16 | `fig.tight_layout()` | 간격 자동 조정. |
| 17 | `save_figure(fig, "06_line_weekly_sales.png")` | PNG로 저장. |
| 18 | `plt.show()` | 화면에 표시. |

### 셀 38 · `605171a0` · 8. RFM 고객 세분화

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `reference_date = analyzer.df["t_dat"].max()` | 가장 늦은 구매일을 기준일로 정해요. |
| 2 | `print("Recency 기준일(최종 구매일):", reference_date.date())` | 기준일 출력. |
| 4 | `rfm = analyzer.calculate_rfm(reference_date=reference_date)` | 기준일을 넘겨 RFM을 계산해요. F는 기본 경계(1·2·3·4 ~ 5·6+회)로 점수화돼요. |
| 5 | `rfm = analyzer.segment_customers()` | 세그먼트를 붙여요. 같은 `self.rfm`을 수정해 반환해요. |
| 6 | `print("고객 수:", len(rfm))` | 고객 수 출력. |
| 7 | `print("총 구매 가격 합계:", round(rfm["Monetary"].sum(), 2),` | 고객별 금액 합계 출력 시작. |
| 8 | `"/ 구매 행 가격 합계:", round(analyzer.df["price"].sum(), 2))` | 구매 행 가격 합계와 비교해요. 같으면 집계에서 빠진 금액이 없어요. |
| 9 | `print("F 점수별 고객 수:", rfm["F_score"].value_counts().sort_index()` | F 점수별 고객 수 출력 시작. |
| 10 | `.to_dict())` | (사전으로 바꿈) |
| 11 | `rfm.head()` | 앞 5명 표시. |

### 셀 39 · `e971bfd7` · 8. RFM 고객 세분화

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `rfm[["Recency", "Frequency", "Monetary"]].describe()` | R·F·M 값 분포 요약. |

### 셀 40 · `ac72badc` · 8. RFM 고객 세분화

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `segment_summary = analyzer.summarize_segments()` | 세그먼트 요약 표를 받아요. |
| 2 | `segment_summary` | 표 표시. |

### 셀 41 · `b8f7bde4` · 8. RFM 고객 세분화

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `SEGMENT_ORDER = ["VIP", "Loyal", "New", "Regular", "At Risk", "Churned"]` | 그림에 쓸 세그먼트 순서(좋은 고객 → 이탈 고객). |
| 2 | `counts = rfm["Segment"].value_counts().reindex(SEGMENT_ORDER)` | 세그먼트별 고객 수를 세고 정한 순서로 재배열해요. |
| 3 | `fig, ax = plt.subplots(figsize=(9, 5))` | 그림 한 칸 생성. |
| 4 | `sns.barplot(x=counts.index, y=counts.values, ax=ax, color="#5b8fc9")` | 세로 막대그래프. |
| 5 | `for index, value in enumerate(counts.values):` | 막대 순서 번호와 값을 함께 꺼내요. |
| 6 | `ax.text(index, value, f"{value:,}", ha="center", va="bottom")` | 막대 위 가운데에 고객 수를 쉼표 넣어 적어요. |
| 7 | `ax.set(title="RFM 세그먼트별 고객 수", xlabel="세그먼트", ylabel="고객 수")` | 제목과 축 레이블. |
| 8 | `save_figure(fig, "07_bar_segment_customers.png")` | PNG로 저장. |
| 9 | `plt.show()` | 화면에 표시. |

### 셀 42 · `8079d42e` · 8. RFM 고객 세분화

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `rf_table = rfm.pivot_table(index="R_score", columns="F_score",` | R 점수(행) × F 점수(열) 칸마다 평균 Monetary를 계산하는 피벗 표 시작. |
| 2 | `values="Monetary", aggfunc="mean")` | (값 컬럼과 집계 방식) |
| 3 | `rf_table = rf_table.sort_index(ascending=False)` | R 점수 5가 위로 오게 행을 내림차순 정렬해요. |
| 5 | `fig, ax = plt.subplots(figsize=(8, 6))` | 그림 한 칸 생성. |
| 6 | `sns.heatmap(rf_table, annot=True, fmt=".3f", cmap="YlOrRd", ax=ax)` | 피벗 표 히트맵. 가격 수준이 작아 소수 셋째 자리로 표시해요. |
| 7 | `ax.set(title="R 점수 x F 점수별 평균 구매 금액 (Monetary)",` | 제목 지정 시작. |
| 8 | `xlabel="F 점수 (방문 횟수)", ylabel="R 점수 (최근성)")` | (축 레이블) |
| 9 | `save_figure(fig, "08_heatmap_rf_monetary.png")` | PNG로 저장. |
| 10 | `plt.show()` | 화면에 표시. |

### 셀 43 · `eed02888` · 8. RFM 고객 세분화

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `fig, ax = plt.subplots(figsize=(9, 6))` | 그림 한 칸 생성. |
| 2 | `sns.scatterplot(data=rfm, x="Frequency", y="Monetary", hue="Segment",` | 고객별 Frequency(x)·Monetary(y) 산점도, 세그먼트별 색. |
| 3 | `hue_order=SEGMENT_ORDER, alpha=0.5, s=15, ax=ax)` | 범례 순서·투명도·점 크기. |
| 4 | `ax.set(xscale="log", yscale="log",` | 두 축 모두 로그로 바꿔요. 값 범위가 넓어 일반 축에서는 점이 한쪽에 몰려요. |
| 5 | `title="고객별 방문 횟수와 구매 금액 (로그 축)",` | (제목) |
| 6 | `xlabel="Frequency (구매일 수)", ylabel="Monetary (가격 합계)")` | (축 레이블) |
| 9 | `plain_number = plt.FuncFormatter(lambda value, _: f"{value:g}")` | 로그 축 눈금을 0.1, 1처럼 일반 숫자로 쓰는 표시 함수. 기본 표시(10^-1)는 수식 글꼴이라 한글 글꼴 환경에서 마이너스가 깨져요. `lambda`는 이름 없는 짧은 함수예요. |
| 10 | `ax.xaxis.set_major_formatter(plain_number)` | x축에 적용. |
| 11 | `ax.yaxis.set_major_formatter(plain_number)` | y축에 적용. |
| 12 | `save_figure(fig, "09_scatter_rfm_segments.png")` | PNG로 저장. |
| 13 | `plt.show()` | 화면에 표시. |
| 15 | `rfm[["Recency", "Frequency", "Monetary"]].corr(method="spearman").round(3)` | 고객 단위 R·F·M의 Spearman 상관행렬. |

### 셀 44 · `66635c69` · 8. RFM 고객 세분화

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 2 | `total_monetary = rfm["Monetary"].sum()` | 전체 구매 금액. |
| 3 | `top_customers = rfm["Monetary"].sort_values(ascending=False)` | Monetary를 큰 순서로 정렬해요. |
| 4 | `top10_share = (top_customers.head(int(len(rfm) * 0.1)).sum()` | 상위 10% 인원(`int`로 소수점 버림)의 금액 합계 계산 시작. |
| 5 | `/ total_monetary * 100)` | ÷ 전체 × 100 = 금액 비중. |
| 6 | `one_visit = (rfm["Frequency"] == 1).mean() * 100` | Frequency가 1인지 True/False → 평균은 True 비율 → ×100은 %. |
| 7 | `print(f"1회 구매 고객 비율: {one_visit:.1f}%")` | 1회 구매 비율 출력. |
| 8 | `print(f"상위 10% 고객의 구매 금액 비중: {top10_share:.1f}%")` | 상위 10% 금액 비중 출력. |
| 10 | `f_means = rfm.groupby("Frequency")["Monetary"].mean()` | 방문 횟수별 평균 금액. |
| 11 | `print("방문 1회 → 2회 평균 금액:", round(f_means.loc[1], 3), "→",` | 1회와 2회의 평균 금액 출력 시작. |
| 12 | `round(f_means.loc[2], 3))` | (이어짐) |
| 14 | `new_customers = rfm[rfm["Segment"] == "New"]` | New 고객만 골라요. |
| 15 | `print("New Recency 중앙값:", new_customers["Recency"].median(),` | New의 Recency 중앙값 출력 시작. |
| 16 | `"/ 2회 방문 비율(%):",` | (이어짐) |
| 17 | `round((new_customers["Frequency"] == 2).mean() * 100, 1))` | New 중 이미 2회 방문한 비율. |
| 19 | `at_risk = rfm[rfm["Segment"] == "At Risk"]` | At Risk 고객만 골라요. |
| 20 | `print("At Risk 평균 방문:", round(at_risk["Frequency"].mean(), 2),` | At Risk 평균 방문 출력 시작. |
| 21 | `"/ Recency 중앙값:", at_risk["Recency"].median(),` | Recency 중앙값. |
| 22 | `"/ 평균 금액:", round(at_risk["Monetary"].mean(), 3))` | 평균 금액. |
| 24 | `online_share = (analyzer.df.assign(online=analyzer.df["sales_channel_id"]` | 구매 행마다 온라인(채널 2)이면 True인 `online` 컬럼을 임시로 붙인 사본을 만들어요. `assign`은 원본을 바꾸지 않아요. |
| 25 | `== 2)` | (비교식 이어짐) |
| 26 | `.groupby("customer_id")["online"].mean())` | 고객별 온라인 행 비율(True 평균). |
| 27 | `print("세그먼트별 온라인 구매 비율:",` | 세그먼트별 온라인 비율 출력 시작. |
| 28 | `rfm.join(online_share)["online"].groupby(rfm["Segment"]).mean()` | RFM 표에 고객별 온라인 비율을 붙이고 세그먼트별 평균을 내요. |
| 29 | `.round(3).to_dict())` | (반올림해 사전으로) |
