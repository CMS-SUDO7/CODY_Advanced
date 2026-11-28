# A2-1 코드 편: 코드 해설

> AI가 어떻게 학습하는지 수학으로 직접 풀어보기
>
> 이 문서는 **코드**를 다뤄요. "어느 줄이 무엇을 하고, 데이터가 어떻게 바뀌는가"를 따라가는 게 목표예요.
> 개념 설명은 짝꿍 문서인 [개념 편](basic_knowledge.md)에 있어요.
>
> 문서 상태: 초안 (AI 사전평가 반영 전)

---

## 목차

| 장 | 내용 | 이 장을 읽고 나면 |
| --- | --- | --- |
| [0](#0-이-문서-사용법) | 이 문서 사용법 | 어떤 순서로 읽을지 알아요 |
| [1](#1-전체-구조) | 전체 구조 | 파일 8개가 각각 무슨 일을 하는지 알아요 |
| [2](#2-처리-흐름-따라가기) | 처리 흐름 따라가기 | 실행 한 번에 그림 14개와 검증 수치가 어떻게 나오는지 설명할 수 있어요 |
| [3](#3-주요-함수메서드의-입력과-결과) | 함수·메서드의 입력과 결과 | 어떤 함수가 파일이나 객체 상태를 바꾸는지 알아요 |
| [4](#4-작은-입력으로-따라가-보기) | 작은 입력으로 따라가 보기 | 신발끈 넓이, SVD 복원, 수치 Gradient를 손으로 계산해 봐요 |
| [5](#5-줄별-해설-srclinear_algebrapy) | 줄별 해설: `src/linear_algebra.py` | 행렬 변환·Power Iteration·SVD 코드를 한 줄씩 이해해요 |
| [6](#6-줄별-해설-srccalculuspy) | 줄별 해설: `src/calculus.py` | 중심차분과 Gradient 그림 코드를 이해해요 |
| [7](#7-줄별-해설-srcoptimizerpy) | 줄별 해설: `src/optimizer.py` | 옵티마이저 클래스와 경로 그림 코드를 이해해요 |
| [8](#8-줄별-해설-srcplot_utilspy) | 줄별 해설: `src/plot_utils.py` | 글꼴·저장 도우미를 이해해요 |
| [9](#9-줄별-해설-scriptsrun_allpy) | 줄별 해설: `scripts/run_all.py` | 실험 조건과 실행 기록 코드를 이해해요 |
| [10](#10-줄별-해설-notebooksbackprop_derivationipynb) | 줄별 해설: 역전파 노트북 | 순전파·역전파 함수와 검증 셀을 이해해요 |
| [11](#11-줄별-해설-notebooksprobability_lossipynb) | 줄별 해설: 확률 노트북 | 분포·소프트맥스·MLE 검증 셀을 이해해요 |
| [12](#12-실행과-확인-범위) | 실행과 확인 범위 | 다시 실행하는 법과 원문 요구사항 충족 상태를 알아요 |

---

## 0. 이 문서 사용법

### 읽는 순서

1. **1장, 2장**을 먼저 읽어요. 2장은 전체 흐름을 코드 조각과 함께 보여 주는 '지도'예요. 평가에서 "처리 과정을 코드로 설명해 보세요"라는 질문에 바로 쓸 수 있어요.
2. **4장**에서 작은 예시를 손으로 따라 계산해 봐요. 숫자가 어떻게 바뀌는지 직접 보면 오래 기억에 남아요.
3. **5장**은 핵심 파일인 `src/linear_algebra.py`의 줄별 해설이에요. 2장에서 궁금했던 줄을 찾아 읽어요.
4. **6장부터**는 필요할 때 찾아보는 참고 자료예요. 역전파를 공부할 때는 10장을 꼭 함께 보세요.

### 표시 기호

| 표시 | 뜻 |
| --- | --- |
| `> [!TIP]` 상자 | 꼭 기억해야 할 핵심 |
| `> [!WARNING]` 상자 | 실수하기 쉬운 부분 |
| **▶ 정답 보기** | 클릭하면 확인 질문의 정답이 열려요 |
| 원본 줄 | 실제 파일의 줄 번호예요. 에디터에서 그 줄로 바로 이동할 수 있어요 |

---

## 1. 전체 구조

이 프로젝트의 파일은 역할이 분명하게 나뉘어 있어요. 한마디로 **"계산은 `src/` 세 모듈, 실험 조건과 실행 기록은 `run_all.py`, 수식 유도와 손계산은 노트북"**이에요.

| 파일 | 역할 | 실행 방식 |
| --- | --- | --- |
| `src/linear_algebra.py` | 행렬 변환·det·Power Iteration·SVD 압축과 그림 | 직접 실행하지 않고 `run_all.py`가 import |
| `src/calculus.py` | 중심차분 수치 미분, Gradient 그림 | `run_all.py`와 역전파 노트북이 import |
| `src/optimizer.py` | `VanillaGD`, `Momentum` 클래스, 경로 실행·그림 | `run_all.py`가 import |
| `src/plot_utils.py` | 한글 글꼴, 로그 눈금 글자, PNG 저장 | 위 모듈과 노트북이 import |
| `scripts/run_all.py` | 모든 실험 실행, 노트북 전체 실행, `outputs/run_log.txt` 기록 | A2-1 폴더에서 `.venv\Scripts\python scripts\run_all.py` |
| `notebooks/backprop_derivation.ipynb` | 2층 신경망 순전파·역전파 유도, 손계산, NumPy·수치 미분 검증 | Jupyter로 열거나 `run_all.py`가 nbconvert로 실행 |
| `notebooks/probability_loss.ipynb` | 정규·베르누이 분포, 소프트맥스, MSE·CE와 MLE | 위와 같음 |
| `requirements.txt` | 라이브러리와 확인한 버전 | `pip install -r requirements.txt` |

```mermaid
flowchart LR
    R["scripts/run_all.py<br/>np.random.seed(42)"] --> LA["linear_algebra<br/>원 (2,100) · 사진 (256,256)"]
    R --> CA["calculus<br/>격자 (201,201) · 화살표 36개"]
    R --> OP["optimizer<br/>경로 (T+1, 2)"]
    R --> NB["nbconvert<br/>노트북 2개"]
    NB --> BP["backprop_derivation<br/>x (2,) → ŷ 스칼라 → ∂L/∂W1 (2,2)"]
    NB --> PL["probability_loss<br/>PDF · PMF · softmax · MLE"]
    LA --> OUT["outputs/*.png 14개"]
    CA --> OUT
    OP --> OUT
    BP --> OUT
    PL --> OUT
    R --> LOG["outputs/run_log.txt"]
```

### 사용한 모듈/라이브러리

| 모듈 | 사용 위치 | 용도 |
| --- | --- | --- |
| `numpy` | 모든 파일 | 모든 수학 계산 (`np.linalg.eig`는 검증 함수에서만) |
| `matplotlib.pyplot` | `src/*.py`, `run_all.py`, 노트북 | 그림 그리기, 이미지 읽기·저장 |
| `matplotlib.font_manager` | `plot_utils.py` | 설치된 글꼴 목록 확인 |
| `matplotlib.ticker.FuncFormatter` | `plot_utils.py` | 로그 눈금 글자 형식 |
| `matplotlib.cbook` | `run_all.py` | 내장 샘플 사진 경로 |
| `pathlib.Path` (표준) | `plot_utils.py`, `run_all.py`, 노트북 | 경로 다루기 |
| `sys` (표준) | `run_all.py`, 노트북 | `sys.path`에 프로젝트 루트 추가, 현재 Python 경로 |
| `subprocess` (표준) | `run_all.py` | nbconvert 실행 |
| `json` (표준) | `run_all.py` | 실행된 노트북 출력 읽기 |
| `platform`, `time`, `datetime` (표준) | `run_all.py` | 실행 환경·시각·소요 시간 기록 |
| `importlib.metadata.version` (표준) | `run_all.py` | 설치된 라이브러리 버전 기록 |
| `nbconvert`, `ipykernel` | `run_all.py`가 실행 | 노트북을 새 커널에서 처음부터 끝까지 실행 |

> [!NOTE]
> `seaborn`은 원문 허용 목록에 있어 `requirements.txt`에 넣었지만, 필요한 그림을 Matplotlib만으로 그릴 수 있어 코드에서는 import하지 않았어요.

---

## 2. 처리 흐름 따라가기

이 장은 `run_all.py`를 한 번 실행했을 때 **시드 고정부터 그림 14개와 실행 기록까지** 어떻게 진행되는지 코드와 함께 따라가요. 줄 하나하나보다 **흐름**을 잡는 게 목표예요.

### 2-0. 흐름 지도

> [!TIP]
> 전체 흐름을 한 문장으로 말하면 이래요.
> **① 시드와 글꼴을 고정하고 → ② 단위 원에 행렬을 곱해 면적비를 det와 비교하고 → ③ Power Iteration으로 고유값을 구해 eig로 검증하고 → ④ 사진을 SVD로 압축·복원하고 → ⑤ 중심차분으로 미분과 Gradient를 구하고 → ⑥ GD·Momentum 경로를 학습률별로 비교하고 → ⑦ 두 노트북을 새 커널에서 실행해 역전파와 MLE를 검증하고 → ⑧ 모든 수치를 run_log.txt에 기록해요.**

| 단계 | 하는 일 | 주요 함수 | 데이터 모양 | 노트북 절 |
| --- | --- | --- | --- | --- |
| ① | 시드·글꼴·출력 폴더 준비 | `main()`, `use_korean_font()` | — | 두 노트북 셀 2 |
| ② | 행렬 변환과 면적 검사 | `plot_all_transformations()`, `check_area_ratio()` | 원 `(2, 100)`, 격자 `(2, 81)` | — |
| ③ | Power Iteration과 검증 | `power_iteration()`, `compare_with_numpy_eig()` | 벡터 `(2,)`, `(3,)` | — |
| ④ | SVD 압축·복원 | `load_grayscale_square()`, `svd_compress()`, `svd_reconstruct()` | `(600, 512, 3)` → `(256, 256)` → U_k `(256, k)` | — |
| ⑤ | 수치 미분과 Gradient | `check_square_derivative()`, `plot_gradient_field()` | 격자 `(201, 201)`, 화살표 `(36, 2)` | — |
| ⑥ | 옵티마이저 실험 | `run_optimizer()`, `plot_paths()`, `plot_distance_curves()` | 경로 `(101, 2)`, `(21, 2)`, `(1001, 2)` | — |
| ⑦ | 노트북 실행 | `run_notebooks()` | 역전파 x `(2,)` → ∂L/∂W1 `(2, 2)` | 역전파 1~8절, 확률 1~6절 |
| ⑧ | 실행 기록 저장 | `main()` | 텍스트 82줄 안팎 | — |

②~④가 **선형대수**, ⑤가 **미적분**, ⑥이 **최적화**, ⑦이 **역전파와 확률/통계**예요.

### 2-1. 행렬 변환 시각화와 면적 검사

**`check_area_ratio()` · 132줄, `plot_transformation()` · 151줄 (`src/linear_algebra.py`)**

```python
def check_area_ratio(matrix, points):
    det = determinant_2x2(matrix)
    area_before = polygon_area(points)
    area_after = polygon_area(apply_transform(matrix, points))
    area_ratio = area_after / area_before
    error_percent = abs(area_ratio - abs(det)) / abs(det) * 100
    ...
def plot_transformation(matrix, title, ax=None, show_grid=True):
    ...
    circle = make_unit_circle()
    moved_circle = apply_transform(matrix, circle)
    area_check = check_area_ratio(matrix, circle)
```

**포인트**

- 점 묶음은 `(2, N)`이에요. 열 하나가 점 하나라서 `matrix @ points` 한 번으로 점 100개가 모두 변환돼요. `(2, 2) @ (2, 100) → (2, 100)`.
- 넓이는 `polygon_area()`(신발끈 공식)로 **직접** 재고, `determinant_2x2()`의 `a·d − b·c`와 비교해요. 원리는 [개념 편 3-2절](basic_knowledge.md#3-2-행렬식-determinant-det)에 있어요.
- `run_all.py`는 원문 세 변환(`linear_transformations.png`)에 더해 det ≠ 1인 두 행렬(`determinant_area.png`)도 같은 함수로 검사해요.

> [!WARNING]
> 오차를 `abs(det)`과 비교해야 해요. det = −1.5인 뒤집기 행렬의 면적비는 1.5예요. 부호를 그대로 쓰면 오차가 200%로 나와 잘못 실패 처리돼요.

### 2-2. Power Iteration과 eig 검증

**`power_iteration()` · 227줄, `compare_with_numpy_eig()` · 285줄**

```python
    if initial_vector is None:
        initial_vector = np.random.rand(size)
    vector = initial_vector / np.linalg.norm(initial_vector)
    eigenvalue = vector @ matrix @ vector
    ...
    for iteration in range(1, max_iterations + 1):
        next_vector = matrix @ vector
        vector = next_vector / np.linalg.norm(next_vector)
        new_eigenvalue = vector @ matrix @ vector
        ...
        if abs(new_eigenvalue - eigenvalue) < tolerance:
            return {...}
```

**포인트**

- 시작 벡터는 `np.random.rand`로 만들어요. `main()`이 `np.random.seed(42)`를 먼저 불러서 매번 같은 벡터가 나와요.
- 매 반복은 '곱하기 → 길이 1로 맞추기 → 레일리 몫으로 고유값 추정 → 변화가 1e-6보다 작으면 멈춤'이에요. A = [[4, 1], [1, 3]]은 12회 만에 멈췄어요.
- `np.linalg.eig`는 `compare_with_numpy_eig()` 안에서만 불러요. 고유값 계산 경로(`power_iteration`)에는 없어요. 원문 제약을 코드 구조로 지킨 거예요.

### 2-3. SVD 이미지 압축·복원

**`load_grayscale_square()` · 385줄, `svd_compress()` · 406줄, `svd_reconstruct()` · 426줄**

```python
    image = plt.imread(image_path)   # 읽기만 Matplotlib, 변환은 NumPy
    if image.ndim == 3:
        image = to_grayscale(image)
    ...
    u, sigma, vt = np.linalg.svd(image, full_matrices=False)
    return u[:, :k], sigma[:k], vt[:k, :]
    ...
    return (u_k * sigma_k) @ vt_k
```

| 순서 | 코드 위치 | shape | 무슨 일이 일어났나요? |
| --- | --- | --- | --- |
| 1 | `plt.imread` (395줄) | `(600, 512, 3)` | JPG를 정수 RGB 배열로 읽어요 |
| 2 | `to_grayscale` (361줄) | `(600, 512)` | `@ [0.299, 0.587, 0.114]`로 밝기 가중합 |
| 3 | `center_crop_square` (370줄) | `(512, 512)` | 가운데 정사각형만 남겨요 |
| 4 | `downsample_by_block_mean` (380~382줄) | `(256, 2, 256, 2)` → `(256, 256)` | 2×2 블록 평균으로 절반 크기 |
| 5 | `svd_compress(image, 50)` | U_k `(256, 50)`, σ_k `(50,)`, Vt_k `(50, 256)` | 큰 특이값 50개만 남겨요 |
| 6 | `svd_reconstruct` | `(256, 50) * (50,)` → `(256, 50)` → `@ (50, 256)` → `(256, 256)` | 복원 이미지 |

**포인트**

- 512 ÷ 256 = 2라서 `factor = 2`예요. `reshape(256, 2, 256, 2)`로 2×2 블록을 축 1, 3에 모은 뒤 `mean(axis=(1, 3))`로 평균 내요.
- `u_k * sigma_k`는 브로드캐스팅으로 U_k의 j번째 열에 σ_j를 곱해요. `np.diag(sigma_k)`로 k×k 행렬을 만들지 않아도 돼요.
- 256×256을 고른 이유는 [개념 편 3-5절](basic_knowledge.md#3-5-svd와-저랭크-근사-singular-value-decomposition)의 NOTE에 있어요.

### 2-4. 수치 미분과 Gradient 시각화

**`numerical_gradient()` · 39줄, `contour_tangent_check()` · 109줄, `plot_gradient_field()` · 136줄 (`src/calculus.py`)**

```python
    for index in range(point.size):
        forward = point.copy()
        backward = point.copy()
        forward.flat[index] += step
        backward.flat[index] -= step
        gradient.flat[index] = (func(forward) - func(backward)) / (2 * step)
    ...
            point = radius * np.array([np.cos(angle), np.sin(angle)])
            tangent = np.array([-np.sin(angle), np.cos(angle)])
            gradient = numerical_gradient(func, point)
            cosine = (gradient @ tangent
                      / (np.linalg.norm(gradient) * np.linalg.norm(tangent)))
```

**포인트**

- 좌표 하나만 ±h 움직인 복사본 두 개를 만들어 편미분을 구해요. `point.copy()`가 있어서 원래 위치가 바뀌지 않아요.
- 화살표는 반지름 1, 2, 3인 원 위 12개씩, 36개 점에 놓여요. 접선은 원의 매개변수식에서 따로 구하므로 Gradient 계산과 독립이에요. cos의 최댓값 1.41e-11이 '수직'의 수치 근거예요.
- `.flat`은 배열을 1차원처럼 접근하게 해 줘서, 같은 함수가 `(2,)`뿐 아니라 역전파 노트북의 W1(4개로 편 것)에도 쓰여요.

### 2-5. 옵티마이저 실험

**`Momentum.step()` · 69줄, `run_optimizer()` · 113줄 (`src/optimizer.py`)**

```python
        if self.velocity is None:
            self.velocity = np.zeros_like(params, dtype=float)
        self.velocity = self.beta * self.velocity - self.learning_rate * grads
        return params + self.velocity
    ...
    optimizer.reset()   # 이전 실험의 속도가 남아 있으면 결과가 달라진다
    params = np.asarray(start, dtype=float)
    path = [params]
    for _ in range(num_steps):
        params = optimizer.step(params, grad_func(params))
        path.append(params)
    return np.array(path)
```

**포인트**

- `VanillaGD`와 `Momentum`은 `step(params, grads)`와 `reset()`이라는 **같은 사용법**을 가져서, `run_optimizer()` 하나로 둘 다 돌릴 수 있어요.
- 경로는 `(num_steps + 1, 2)` 배열이에요. 100회 실험이면 `(101, 2)`, 0행이 시작점 (5, 5)예요.
- `run_all.py`는 이 경로로 ① 원형 lr = 0.1 비교, ② 학습률 5개 발산 실험, ③ 타원형 lr 3개 비교, ④ 학습률 13개 스윕을 해요. 결과 해석은 [개념 편 4-2절](basic_knowledge.md#4-2-학습률과-momentum-실험-결과-예시와-다른-진짜-결과)에 있어요.

> [!WARNING]
> `step()`이 새 배열을 **돌려주고** 입력 `params`를 고치지 않아요(`params - ...`는 새 배열을 만듦). 그래서 `path.append(params)`로 쌓은 점들이 서로 다른 배열이에요. 만약 `params -= ...`처럼 제자리 수정을 했다면 리스트의 모든 원소가 같은 배열을 가리켜 경로가 전부 마지막 점이 돼요.

### 2-6. 역전파 노트북: 손계산과 NumPy 비교

**`notebooks/backprop_derivation.ipynb` 셀 7 `forward()`·`backward()`, 셀 11 비교**

```python
    z1 = w1 @ x + b1          # (2,2) @ (2,) + (2,) → (2,)
    a1 = sigmoid(z1)          # (2,)
    z2 = w2 @ a1 + b2         # (2,) @ (2,) → 스칼라
    y_pred = sigmoid(z2)      # 스칼라
    ...
    grads["dL/dz2"] = grads["dL/dy_pred"] * y_pred * (1 - y_pred)
    grads["dL/dW2"] = grads["dL/dz2"] * a1
    grads["dL/da1"] = grads["dL/dz2"] * w2
    grads["dL/dz1"] = grads["dL/da1"] * a1 * (1 - a1)
    grads["dL/dW1"] = np.outer(grads["dL/dz1"], x)
```

| 순서 | 값 | shape | 실제 출력 |
| --- | --- | --- | --- |
| 1 | z1 | `(2,)` | [0.1, 0.3] |
| 2 | a1 | `(2,)` | [0.525, 0.5744] |
| 3 | z2 | scalar | 0.6072 |
| 4 | y_pred | scalar | 0.6473 |
| 5 | ∂L/∂z2 | scalar | −0.3527 |
| 6 | ∂L/∂W2 | `(2,)` | [−0.1852, −0.2026] |
| 7 | ∂L/∂z1 | `(2,)` | [−0.044, −0.0517] |
| 8 | ∂L/∂W1 | `(2, 2)` | [[−0.044, 0.0], [−0.0517, 0.0]] |

**포인트**

- `forward()`가 중간값을 모두 `cache` 사전에 담아 돌려주고, `backward()`가 그것을 재사용해요. 역전파가 순전파의 중간값을 기억해야 하는 이유가 코드로 보여요.
- ∂L/∂z2는 공식 ŷ − y를 바로 쓰지 않고 ∂L/∂ŷ × ŷ(1 − ŷ)로 **연쇄 법칙 그대로** 계산했어요. 결과가 ŷ − y와 같은 것은 유도가 맞았다는 확인이 돼요.
- 셀 11은 손계산 표의 4자리 값을 사전으로 적어 두고 NumPy 값을 4자리로 반올림해 `np.array_equal`로 비교해요. 셀 13은 `src/calculus.py`의 `numerical_gradient()`로 한 번 더 확인해요.

### 2-7. 확률 노트북: 분포·소프트맥스·MLE 검증

**`notebooks/probability_loss.ipynb` 셀 4·6·8·10·12**

```python
def softmax(scores):
    shifted = scores - np.max(scores)
    exponentials = np.exp(shifted)
    return exponentials / np.sum(exponentials)
...
predictions = candidate_slopes[:, None] * x_data + 1.0
residuals = y_data - predictions
mse = np.mean(residuals ** 2, axis=1)                          # (4001,)
```

**포인트**

- 정규 PDF와 베르누이 PMF를 식 그대로 함수로 만들고 넓이(합)가 1인지 출력해요.
- 소프트맥스는 최댓값을 빼서 overflow를 막아요. 빼지 않은 계산이 `[nan, nan, nan]`이 되는 것도 함께 보여 줘요.
- MLE 검증은 '후보값 수천 개를 한 번에 계산 → `argmin`으로 최소 위치 비교' 방식이에요. `candidate_slopes[:, None]`이 `(4001, 1)`이 되어 `(50,)`과 브로드캐스팅되면 `(4001, 50)` 예측 표가 한 번에 만들어져요.

### 2-8. 실행 기록 저장

**`run_notebooks()` · 278줄, `main()` · 309줄 (`scripts/run_all.py`)**

```python
    np.random.seed(RANDOM_SEED)
    use_korean_font()
    ...
    for step in (run_linear_algebra, run_calculus,
                 run_quadratic_experiments, run_elliptic_experiments,
                 run_notebooks):
        step(log)
        plt.close("all")   # 그림을 계속 쌓아 두면 메모리를 차지한다
        log.append("")
    ...
    LOG_PATH.write_text(text, encoding="utf-8")
```

**포인트**

- 각 단계 함수는 `log` 리스트에 줄을 덧붙이기만 하고, 파일 쓰기는 `main()` 마지막에 한 번만 해요.
- 노트북은 `nbconvert --execute --inplace`로 **새 커널**에서 위에서 아래로 실행돼요. 실행 후 노트북 JSON을 다시 읽어 오류 출력 수와 `[검증]`으로 시작하는 줄을 기록해요.

> [!TIP]
> 평가에서 "코드로 처리 흐름을 설명해 보세요"라고 하면, 2-0절의 표를 떠올리며 이렇게 말하면 돼요.
>
> "`run_all.py`의 `main()`이 `np.random.seed(42)`로 시드를 고정한 뒤 다섯 단계를 차례로 부릅니다. 선형대수 단계는 `(2, 100)` 단위 원에 회전·스케일링·전단 행렬을 곱하고 신발끈 공식 넓이를 `|det|`와 비교하며, `power_iteration()`으로 구한 고유값을 `np.linalg.eig`와 비교하고, 256×256 흑백 사진을 `np.linalg.svd`로 분해해 k = 10, 50, 100으로 복원합니다. 미적분 단계는 중심차분으로 x² 미분과 36개 점의 Gradient를 구해 등고선 위에 그리고, 최적화 단계는 `VanillaGD`와 `Momentum`을 `run_optimizer()`로 돌려 `(101, 2)` 경로를 학습률별로 비교합니다. 마지막으로 두 노트북을 nbconvert로 실행해 역전파 손계산과 NumPy 값의 4자리 일치, MSE·CE와 MLE의 관계를 확인하고 모든 수치를 `outputs/run_log.txt`에 남깁니다."

---

## 3. 주요 함수·메서드의 입력과 결과

> [!WARNING]
> '상태·파일 변경' 열이 '예'인 함수는 조심하세요. `Momentum.step()`은 부를 때마다 `self.velocity`를 바꾸므로, 같은 객체로 실험을 두 번 하려면 `reset()`을 먼저 불러야 해요(`run_optimizer()`가 자동으로 불러요). 그림 함수에 `save_path`를 주면 같은 이름의 PNG를 덮어써요.

| 이름 | 입력 | 반환 | 상태·파일 변경 |
| --- | --- | --- | --- |
| `make_unit_circle(num_points=100)` | 점 개수 | `(2, 100)` 배열 | 아니오 |
| `make_grid_points(...)` | 범위, 축당 점 수 | `(2, 81)` 배열 | 아니오 |
| `rotation_matrix(theta)` / `scaling_matrix(sx, sy)` / `shear_matrix(k)` | 각도·배율·전단 계수 | `(2, 2)` 행렬 | 아니오 |
| `apply_transform(matrix, points)` | `(2, 2)`, `(2, N)` | `(2, N)` | 아니오 |
| `determinant_2x2(matrix)` | `(2, 2)` | 실수 det | 아니오 |
| `polygon_area(points)` | `(2, N)` 꼭짓점 | 넓이(실수) | 아니오 |
| `check_area_ratio(matrix, points)` | 행렬, 점 묶음 | det·넓이·면적비·오차·통과 dict | 아니오 |
| `plot_transformation(matrix, title, ax=None, ...)` | 행렬, 제목, 축 | (축, 면적 검사 dict) | 예: 받은 축에 그림을 그림 |
| `plot_all_transformations(theta, scale, shear_k, save_path)` | 변환 조건 | (fig, {이름: (행렬, 검사)}) | 예: PNG 저장 |
| `power_iteration(matrix, initial_vector=None, ...)` | 정사각 행렬 | 고유값·고유벡터·반복 수·수렴 여부·기록 dict | 예: 시작 벡터를 만들 때 전역 난수 상태를 씀 |
| `compare_with_numpy_eig(matrix, power_result)` | 행렬, 위 결과 | eig 값·오차·통과 dict (**검증용**) | 아니오 |
| `plot_power_iteration(matrix, power_result, save_path)` | 행렬, 결과 | fig | 예: PNG 저장 |
| `to_grayscale(rgb_image)` | `(H, W, 3)` | `(H, W)` | 아니오 |
| `center_crop_square(image)` | `(H, W)` | `(s, s)` (s = 짧은 변) | 아니오 |
| `downsample_by_block_mean(image, factor)` | `(H, W)`, 정수 | `(H/f, W/f)` | 아니오 |
| `load_grayscale_square(image_path, size)` | 경로, 크기 | `(size, size)` 0~255 | 아니오 (파일 읽기만) |
| `svd_compress(image, k)` | `(m, n)`, k | (U_k `(m, k)`, σ_k `(k,)`, Vt_k `(k, n)`) | 아니오. k가 범위 밖이면 `ValueError` |
| `svd_reconstruct(u_k, sigma_k, vt_k)` | 세 조각 | `(m, n)` | 아니오 |
| `compression_stats(image, k)` | 이미지, k | 저장량·비율·상대 오차·에너지 dict | 아니오 |
| `plot_svd_comparison(image, ks, save_path)` / `plot_singular_values(...)` | 이미지, k 목록 | fig (와 통계 list) | 예: PNG 저장 |
| `numerical_derivative(func, x, step=1e-5)` | 함수, 위치 | 근사 미분값 | 아니오 |
| `numerical_gradient(func, point, step=1e-5)` | 함수, `(n,)` | `(n,)` | 아니오 (복사본만 움직임) |
| `check_square_derivative(x=3.0)` | 위치 | 수치·해석적·오차·통과 dict | 아니오 |
| `compare_step_sizes(x=3.0, steps=...)` | h 목록 | h별 오차 list | 아니오 |
| `contour_tangent_check(func, ...)` | 함수 | 점 `(36, 2)`, Gradient `(36, 2)`, cos 최댓값 | 아니오 |
| `plot_gradient_field(func, save_path)` | 함수 | (fig, 위 dict) | 예: PNG 저장 |
| `VanillaGD(learning_rate).step(params, grads)` | `(n,)`, `(n,)` | 새 `(n,)` | 아니오 |
| `Momentum(learning_rate, beta=0.9).step(params, grads)` | `(n,)`, `(n,)` | 새 `(n,)` | 예: `self.velocity` 갱신 |
| `Momentum.reset()` | 없음 | None | 예: `self.velocity = None` |
| `run_optimizer(optimizer, grad_func, start, num_steps)` | 옵티마이저, 기울기 함수, 시작점, 횟수 | `(num_steps + 1, 2)` 경로 | 예: 옵티마이저를 reset하고 step으로 상태를 바꿈 |
| `distances_to_origin(path)` / `first_step_within(path, radius)` | 경로 | `(T,)` 거리 / 첫 진입 번호 또는 None | 아니오 |
| `plot_paths(...)` / `plot_distance_curves(...)` | 경로 dict, 제목, 축 | 축 | 예: 축에 그림, ax 없으면 PNG 저장 |
| `use_korean_font()` | 없음 | 적용한 글꼴 이름 | 예: Matplotlib 전역 설정 |
| `use_plain_log_labels(ax, axis="y")` | 축 | None | 예: 축의 눈금 형식 |
| `save_figure(fig, save_path)` | 그림, 경로 | 저장 경로 | 예: 폴더 생성, PNG 저장 |
| `forward(x, w1, b1, w2, b2, y_true)` (노트북) | 입력·가중치·정답 | 중간값 cache dict | 아니오 |
| `backward(cache, w2, y_true)` (노트북) | cache, W2, 정답 | 기울기 dict 8개 | 아니오 |
| `softmax(scores)` (노트북) | `(K,)` | `(K,)` 합 1 | 아니오 |

> [!TIP]
> **계산 함수는 값만 돌려주고, 그림·파일은 `plot_`·`save_` 이름의 함수에서만 만든다**는 원칙으로 나눴어요. 그래서 `check_area_ratio()`나 `compression_stats()`는 그림 없이도 테스트할 수 있고, 노트북은 계산 함수만 가져다 써요.

---

## 4. 작은 입력으로 따라가 보기

아래는 원리를 보여 주려고 만든 **설명용 예시**예요(실제 실행 결과가 아니에요). 종이에 직접 계산해 보면서 따라오세요. 각 결과는 실제 함수에 같은 입력을 넣어 검산했어요.

### 4-1. 단위 정사각형의 넓이가 det배 되기까지

입력: 단위 정사각형 꼭짓점 4개와 행렬 A = [[1.5, 0.5], [0.25, 1]]

```text
points = [[0, 1, 1, 0],     (2, 4)  0행 x
          [0, 0, 1, 1]]             1행 y
```

1. `polygon_area(points)` → 항 (xᵢ·yᵢ₊₁ − xᵢ₊₁·yᵢ)는 0, 1, 1, 0 → 합 2 → 넓이 **1.0**
2. `apply_transform(A, points)` → 꼭짓점이 (0, 0), (1.5, 0.25), (2, 1.25), (0.5, 1)로 이동
3. `polygon_area(...)`의 네 항

| i | xᵢ·yᵢ₊₁ − xᵢ₊₁·yᵢ |
| --- | --- |
| 0 | 0·0.25 − 1.5·0 = 0 |
| 1 | 1.5·1.25 − 2·0.25 = 1.375 |
| 2 | 2·1 − 0.5·1.25 = 1.375 |
| 3 | 0.5·0 − 0·1 = 0 |

합 2.75 → 넓이 **1.375**

4. `determinant_2x2(A)` = 1.5·1 − 0.5·0.25 = **1.375**

면적비 1.375 / 1.0 = det예요. 원(점 100개)에서도 같은 일이 일어나요.

### 4-2. SVD 한 조각으로 2×2 행렬 복원하기

입력: X = [[3, 1], [1, 3]] (설명용 행렬)

1. `np.linalg.svd(X)` → 특이값 σ = [4, 2], 첫째 방향 u1 = v1 = (−0.7071, −0.7071) (부호는 라이브러리가 정해요)
2. `svd_compress(X, 1)` → U_k `(2, 1)` = [[−0.7071], [−0.7071]], σ_k `(1,)` = [4], Vt_k `(1, 2)` = [[−0.7071, −0.7071]]
3. `svd_reconstruct` → `u_k * sigma_k` = [[−2.8284], [−2.8284]] → `@ Vt_k` = [[2, 2], [2, 2]]

| 원본 X | k = 1 복원 | 남은 차이 |
| --- | --- | --- |
| [[3, 1], [1, 3]] | [[2, 2], [2, 2]] | [[1, −1], [−1, 1]] |

X는 '모두 2인 행렬'(σ = 4 조각)과 '대각선 차이'(σ = 2 조각)의 합이에요. k = 1이면 큰 조각만 남아요. 부호가 둘 다 음수라 곱하면 양수가 되어 결과에는 영향이 없어요.

### 4-3. 수치 Gradient를 손으로

입력: f(x, y) = x² + y², 점 (1, 2), h = 1e-5

1. index 0: forward = (1.00001, 2), backward = (0.99999, 2)
   f(forward) − f(backward) = (1.00001² − 0.99999²) = 0.00004 → ÷ 0.00002 = **2**
2. index 1: forward = (1, 2.00001), backward = (1, 1.99999)
   (2.00001² − 1.99999²) = 0.00008 → ÷ 0.00002 = **4**
3. 결과 `[2, 4]` = 해석적 Gradient (2x, 2y)

원래 `point`는 `copy()` 덕분에 (1, 2) 그대로예요.

---

## 5. 줄별 해설: `src/linear_algebra.py`

import 줄, 빈 줄, 주석만 있는 줄, 독스트링, 괄호만 있는 줄은 제외했어요. 번호는 실제 파일의 줄 번호예요.

### 상수 (19~27줄)

원문 수치 기준과 실험 조건을 이름 붙은 상수로 모았어요. 기준을 바꿀 때 함수 안을 뒤지지 않고 여기만 고치면 돼요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 19 | `UNIT_CIRCLE_POINTS = 100        # 원문 지정: np.linspace(0, 2π, 100)` | 단위 원을 만들 점 개수예요. 원문 참고 사항의 값이에요 |
| 20 | `GRID_HALF_WIDTH = 1.0           # 격자 점의 범위 [-1, 1]` | 격자 점이 −1~1 범위에 놓여요 |
| 21 | `GRID_POINTS_PER_AXIS = 9        # 격자 한 축의 점 개수` | 9 × 9 = 81개 격자 점을 만들어요 |
| 22 | `AREA_TOLERANCE_PERCENT = 1.0    # 원문 기준: 면적비와 det 오차 1% 이내` | 면적 검사 합격선이에요 |
| 23 | `EIGEN_TOLERANCE_PERCENT = 5.0   # 원문 기준: eig와 비교 오차 5% 이내` | 고유값 검사 합격선이에요 |
| 24 | `POWER_MAX_ITERATIONS = 1000` | Power Iteration이 수렴하지 않아도 1000번에서 멈춰요. 무한 반복 방지예요 |
| 25 | `POWER_TOLERANCE = 1e-6          # 고유값 변화가 이보다 작으면 수렴으로 본다` | 결과 예시의 `tol=1e-6`과 같은 멈춤 기준이에요 |
| 26 | `GRAY_WEIGHTS = np.array([0.299, 0.587, 0.114])  # ITU-R BT.601 밝기 가중치` | 사람 눈이 초록에 가장 민감해서 G에 큰 가중치를 줘요. shape `(3,)` |
| 27 | `PIXEL_MAX = 255.0` | 8비트 밝기의 최댓값이에요 |

### 점 묶음과 변환 행렬 (33~112줄)

단위 원·격자 점을 `(2, N)`으로 만들고 세 변환 행렬과 det를 정의해요. 모든 함수가 새 배열을 돌려주고 입력을 바꾸지 않아요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 33 | `def make_unit_circle(num_points=UNIT_CIRCLE_POINTS):` | 단위 원 점을 만드는 함수예요 |
| 44 | `theta = np.linspace(0, 2 * np.pi, num_points)` | 0~2π를 100개로 나눠요. 끝점 2π도 포함해서 첫 점과 마지막 점이 같은 (1, 0)이에요 |
| 45 | `return np.vstack([np.cos(theta), np.sin(theta)])` | (100,) 두 개를 세로로 쌓아 `(2, 100)`을 만들어요. 0행이 x, 1행이 y예요 |
| 48 | `def make_grid_points(half_width=GRID_HALF_WIDTH,` | 격자 점을 만드는 함수예요 |
| 49 | `points_per_axis=GRID_POINTS_PER_AXIS):` | (인자 이어짐) 축당 점 개수, 기본 9개예요 |
| 55 | `axis_values = np.linspace(-half_width, half_width, points_per_axis)` | −1~1을 9개로 나눈 `(9,)` 축이에요 |
| 56 | `grid_x, grid_y = np.meshgrid(axis_values, axis_values)` | 원문 가이드의 `np.meshgrid`예요. x 좌표판과 y 좌표판 `(9, 9)` 두 장이 나와요 |
| 58 | `return np.vstack([grid_x.ravel(), grid_y.ravel()])` | 두 판을 `(81,)`로 펴서 쌓아 `(2, 81)`로 만들어요 |
| 61 | `def rotation_matrix(theta):` | 회전 행렬 R(θ)를 만드는 함수예요 |
| 70 | `return np.array([[np.cos(theta), -np.sin(theta)],` | 첫 행 [cos θ, −sin θ]예요. 첫째 열 (cos θ, sin θ)가 (1, 0)이 돌아간 위치예요 |
| 71 | `[np.sin(theta), np.cos(theta)]])` | (목록 이어짐) 둘째 행. θ = 45°면 [[0.7071, −0.7071], [0.7071, 0.7071]] |
| 74 | `def scaling_matrix(scale_x, scale_y):` | 스케일링 행렬 S(sx, sy)를 만드는 함수예요 |
| 80 | `return np.array([[scale_x, 0.0],` | 대각선에 배율을 놓아요. x는 sx배 |
| 81 | `[0.0, scale_y]])` | (목록 이어짐) y는 sy배. det = sx·sy |
| 84 | `def shear_matrix(k):` | 가로 전단 행렬 Sh(k)를 만드는 함수예요 |
| 92 | `return np.array([[1.0, k],` | x' = x + k·y. y가 클수록 옆으로 밀려요 |
| 93 | `[0.0, 1.0]])` | (목록 이어짐) y' = y. det = 1·1 − k·0 = 1 |
| 96 | `def apply_transform(matrix, points):` | 점 묶음에 변환을 적용하는 함수예요 |
| 106 | `return matrix @ points` | `(2, 2) @ (2, N) → (2, N)`. 행렬 곱 한 번으로 모든 점을 변환해요 |
| 109 | `def determinant_2x2(matrix):` | 2×2 행렬식을 직접 계산하는 함수예요 |
| 111 | `(a, b), (c, d) = matrix` | 행 두 개를 풀어 네 값을 이름에 담아요(언패킹) |
| 112 | `return a * d - b * c` | det = ad − bc. S(2, 0.5)면 2·0.5 − 0·0 = 1 |

### 넓이와 면적 검사 (115~148줄)

신발끈 공식으로 다각형 넓이를 구하고 변환 전후 비율을 |det|와 비교해요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 115 | `def polygon_area(points):` | 꼭짓점 좌표로 넓이를 구하는 함수예요 |
| 126 | `x, y = points` | `(2, N)`의 0행과 1행을 각각 `(N,)`로 꺼내요 |
| 128 | `cross_sum = np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)` | `np.roll(y, -1)`은 한 칸 당긴 yᵢ₊₁이에요(마지막 다음은 첫 점). 원소별로 xᵢyᵢ₊₁ − xᵢ₊₁yᵢ를 구해 모두 더해요 |
| 129 | `return abs(cross_sum) / 2` | 반시계면 양수, 시계면 음수라 절댓값을 취하고 2로 나눠요. 단위 원(100점)은 3.139484 |
| 132 | `def check_area_ratio(matrix, points):` | 면적비와 det를 비교하는 함수예요 |
| 139 | `det = determinant_2x2(matrix)` | 이론값 det를 구해요 |
| 140 | `area_before = polygon_area(points)` | 변환 전 넓이예요 |
| 141 | `area_after = polygon_area(apply_transform(matrix, points))` | 변환 후 넓이예요. 일반 행렬 [[1.5, 0.5], [0.25, 1]]이면 4.316791 |
| 142 | `area_ratio = area_after / area_before` | 실제 면적 배율이에요 |
| 144 | `error_percent = abs(area_ratio - abs(det)) / abs(det) * 100` | 상대 오차(%)예요. det가 음수여도 \|det\|와 비교해요 |
| 145 | `return {"det": det, "area_before": area_before,` | 결과를 dict로 묶어 돌려줘요 |
| 146 | `"area_after": area_after, "area_ratio": area_ratio,` | (dict 이어짐) 후 넓이, 면적비 |
| 147 | `"error_percent": error_percent,` | (dict 이어짐) 오차 |
| 148 | `"passed": error_percent <= AREA_TOLERANCE_PERCENT}` | (dict 이어짐) 1% 이내면 True |

**확인 질문 C1** — 128줄에서 `np.roll(y, -1)` 대신 `np.roll(y, 1)`을 쓰면 넓이는 어떻게 될까요?

<details>
<summary><b>▶ 정답 보기</b></summary>

yᵢ₊₁ 대신 yᵢ₋₁을 쓰게 되어 꼭짓점을 **반대 방향으로 도는 것**과 같아요. 각 항의 부호가 바뀌어 `cross_sum`의 부호만 반대가 되고, 129줄에서 **절댓값**을 취하므로 넓이는 같아요. (단, 두 roll을 다르게 섞으면 틀려요.)

</details>

### 변환 그림 (151~221줄)

한 축에 변환 전후를 겹쳐 그리는 함수와, 세 변환을 1×3 그림으로 묶는 함수예요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 151 | `def plot_transformation(matrix, title, ax=None, show_grid=True):` | 한 변환을 그리는 함수예요. 축을 받으면 거기에, 없으면 새로 그려요 |
| 163 | `if ax is None:` | 축을 안 받았는지 확인해요 |
| 164 | `_, ax = plt.subplots(figsize=(5, 5))` | 새 그림과 축을 만들어요. 그림 객체는 쓰지 않아 `_`로 받아요 |
| 165 | `circle = make_unit_circle()` | `(2, 100)` 단위 원이에요 |
| 166 | `moved_circle = apply_transform(matrix, circle)` | 변환된 원 `(2, 100)`이에요 |
| 167 | `area_check = check_area_ratio(matrix, circle)` | 그림 제목에 넣을 면적 검사예요 |
| 169 | `if show_grid:` | 격자도 그릴지 정해요 |
| 170 | `grid = make_grid_points()` | `(2, 81)` 격자예요 |
| 171 | `moved_grid = apply_transform(matrix, grid)` | 격자도 같은 행렬로 옮겨요. 공간 전체가 변한다는 걸 보여 줘요 |
| 172 | `ax.scatter(*grid, s=6, color="tab:blue", alpha=0.35)` | `*grid`는 0행·1행을 x, y 인자로 풀어 넣어요. 파란 점이 변환 전이에요 |
| 173 | `ax.scatter(*moved_grid, s=6, color="tab:red", alpha=0.35)` | 빨간 점이 변환 후예요 |
| 175 | `ax.plot(*circle, color="tab:blue", linewidth=3, alpha=0.5,` | 변환 전 원을 굵고 흐린 파란 선으로 그려요 |
| 176 | `label="변환 전: 단위 원")` | (인자 이어짐) 범례 글자예요 |
| 177 | `ax.plot(*moved_circle, color="tab:red", linestyle="--",` | 변환 후를 빨간 점선으로 그려요. 회전처럼 겹쳐도 둘 다 보여요 |
| 178 | `label="변환 후")` | (인자 이어짐) 범례 글자예요 |
| 180 | `ax.plot(*circle[:, 0], "o", color="tab:blue", markersize=8)` | 첫 점 (1, 0)을 파란 큰 점으로 표시해요. `circle[:, 0]`은 `(2,)` |
| 181 | `ax.plot(*moved_circle[:, 0], "o", color="tab:red", markersize=8)` | 그 점이 옮겨 간 곳이에요. 회전이 몇 도 돌았는지 보여 줘요 |
| 183 | `for column, style in [(0, "-"), (1, "--")]:` | 행렬의 두 열을 차례로 그려요 |
| 184 | `ax.annotate("", xy=matrix[:, column], xytext=(0, 0),` | 원점에서 열 벡터까지 화살표를 그려요. 열 0은 (1, 0)이 간 곳, 열 1은 (0, 1)이 간 곳이에요 |
| 185 | `arrowprops={"arrowstyle": "->", "color": "black",` | (인자 이어짐) 검은 화살표 모양 |
| 186 | `"linestyle": style})` | (인자 이어짐) 첫째 열은 실선, 둘째 열은 점선 |
| 187 | `ax.set_title(f"{title}\ndet = {area_check['det']:.4f}, "` | 제목 둘째 줄에 det를 써요 |
| 188 | `f"면적비 = {area_check['area_ratio']:.4f}")` | (위 줄에 이어짐) 실제 면적비를 나란히 써서 그림만 봐도 비교돼요 |
| 189 | `ax.set_aspect("equal")   # 가로세로 눈금을 같게 해야 원이 원으로 보인다` | x, y 눈금 1칸의 길이를 같게 해요 |
| 190 | `ax.grid(alpha=0.3)` | 옅은 눈금선이에요 |
| 191 | `ax.legend(loc="best", fontsize=8)` | 범례를 그림과 덜 겹치는 곳에 놓아요 |
| 192 | `return ax, area_check` | 축과 검사 결과를 함께 돌려줘요 |
| 195 | `def plot_all_transformations(theta, scale, shear_k, save_path=None):` | 원문 세 변환을 한 그림에 모으는 함수예요 |
| 207 | `transforms = {` | 이름: 행렬 dict를 만들어요 |
| 208 | `f"회전 R({np.degrees(theta):.0f}°)": rotation_matrix(theta),` | 라디안을 도로 바꿔 이름에 넣어요. "회전 R(45°)" |
| 209 | `f"스케일링 S({scale[0]}, {scale[1]})": scaling_matrix(*scale),` | `*scale`은 (2, 0.5)를 두 인자로 풀어요 |
| 210 | `f"전단 Sh({shear_k})": shear_matrix(shear_k),` | 전단 계수 0.8 |
| 212 | `fig, axes = plt.subplots(1, 3, figsize=(15, 5))` | 1행 3칸 그림이에요. `axes`는 축 3개 배열 |
| 213 | `results = {}` | 변환별 결과를 담을 dict예요 |
| 214 | `for ax, (name, matrix) in zip(axes, transforms.items()):` | 축 하나와 변환 하나를 짝지어 3번 돌아요 |
| 215 | `_, area_check = plot_transformation(matrix, name, ax=ax)` | 그 칸에 그리고 검사 결과만 받아요 |
| 216 | `results[name] = (matrix, area_check)` | 실행 기록에 쓰려고 저장해요 |
| 217 | `fig.suptitle("단위 원에 행렬 변환 적용 (파랑: 전, 빨강: 후, "` | 전체 제목이에요 |
| 218 | `"화살표: 기저 벡터가 옮겨 간 곳)")` | (위 줄에 이어짐) 두 문자열은 자동으로 이어 붙어요 |
| 219 | `fig.tight_layout()` | 칸끼리 겹치지 않게 간격을 조정해요 |
| 220 | `save_figure(fig, save_path)` | PNG로 저장해요(경로가 None이면 저장 안 함) |
| 221 | `return fig, results` | 그림과 결과를 돌려줘요 |

### Power Iteration과 검증 (227~307줄)

고유값을 직접 구하는 반복 함수, 부호 맞춤 도우미, `np.linalg.eig`와의 비교 함수예요. **eig는 296줄, 곧 `compare_with_numpy_eig()` 안에서만** 쓰여요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 227 | `def power_iteration(matrix, initial_vector=None,` | Power Iteration 함수예요 |
| 228 | `max_iterations=POWER_MAX_ITERATIONS,` | (인자 이어짐) 최대 1000회 |
| 229 | `tolerance=POWER_TOLERANCE):` | (인자 이어짐) 멈춤 기준 1e-6 |
| 250 | `size = matrix.shape[0]` | 행렬 크기 n이에요. A는 2, B는 3 |
| 251 | `if initial_vector is None:` | 시작 벡터를 안 받았으면 |
| 252 | `initial_vector = np.random.rand(size)` | 0~1 난수 n개를 만들어요. 시드 42 덕분에 매번 같아요 |
| 253 | `vector = initial_vector / np.linalg.norm(initial_vector)` | 길이 1로 맞춰요 |
| 254 | `eigenvalue = vector @ matrix @ vector` | 레일리 몫 bᵀAb예요. `(n,) @ (n,n) @ (n,)` → 스칼라 |
| 255 | `history = [eigenvalue]` | 수렴 그래프용 기록을 시작해요 |
| 257 | `for iteration in range(1, max_iterations + 1):` | 1부터 세어서 반복 횟수를 그대로 기록해요 |
| 258 | `next_vector = matrix @ vector` | 행렬을 곱해요. 큰 고유값 방향 성분이 더 크게 자라요 |
| 259 | `vector = next_vector / np.linalg.norm(next_vector)` | 다시 길이 1로. overflow를 막아요 |
| 260 | `new_eigenvalue = vector @ matrix @ vector` | 새 고유값 추정이에요 |
| 261 | `history.append(new_eigenvalue)` | 기록해요 |
| 262 | `if abs(new_eigenvalue - eigenvalue) < tolerance:` | 추정이 거의 안 변하면 수렴으로 봐요. A는 12회째에 True |
| 263 | `return {"eigenvalue": new_eigenvalue,` | 조기 반환. 결과 dict를 돌려줘요 |
| 264 | `"eigenvector": _fix_sign(vector),` | (dict 이어짐) 부호를 맞춘 고유벡터 |
| 265 | `"iterations": iteration, "converged": True,` | (dict 이어짐) 반복 수와 수렴 여부 |
| 266 | `"history": history}` | (dict 이어짐) 추정 기록 |
| 267 | `eigenvalue = new_eigenvalue` | 다음 비교를 위해 현재 값을 저장해요 |
| 269 | `return {"eigenvalue": eigenvalue, "eigenvector": _fix_sign(vector),` | 1000회까지 수렴 못 한 경우의 반환이에요 |
| 270 | `"iterations": max_iterations, "converged": False,` | (dict 이어짐) `converged=False`로 알려 줘요 |
| 271 | `"history": history}` | (dict 이어짐) |
| 274 | `def _fix_sign(vector):` | 고유벡터 부호를 맞추는 내부 도우미예요(이름 앞 `_`) |
| 279 | `largest_index = np.argmax(np.abs(vector))` | 절댓값이 가장 큰 성분의 위치예요 |
| 280 | `if vector[largest_index] < 0:` | 그 성분이 음수면 |
| 281 | `return -vector` | 부호를 뒤집어요. v와 −v는 같은 고유벡터라 괜찮아요 |
| 282 | `return vector` | 이미 양수면 그대로예요 |
| 285 | `def compare_with_numpy_eig(matrix, power_result):` | [검증 전용] 비교 함수예요 |
| 296 | `eigenvalues, eigenvectors = np.linalg.eig(matrix)` | 이 파일에서 **유일한** eig 호출이에요. 고유벡터는 열 단위로 나와요 |
| 298 | `dominant_index = np.argmax(np.abs(eigenvalues))` | 절댓값이 가장 큰 고유값의 위치예요. Power Iteration이 찾는 대상과 맞춰요 |
| 299 | `eig_value = np.real(eigenvalues[dominant_index])` | 실수 부분만 꺼내요(대칭 행렬은 원래 실수) |
| 300 | `eig_vector = _fix_sign(np.real(eigenvectors[:, dominant_index]))` | 해당 **열**을 꺼내고 부호를 맞춰요 |
| 301 | `error_percent = (abs(power_result["eigenvalue"] - eig_value)` | 고유값 상대 오차(%) 계산을 시작해요 |
| 302 | `/ abs(eig_value) * 100)` | (위 줄에 이어짐) A는 3.40e-06% |
| 303 | `vector_mismatch = 1 - abs(power_result["eigenvector"] @ eig_vector)` | 두 단위 벡터의 내적은 cos(사잇각). 같은 방향이면 1이라 불일치 0. A는 3.51e-08 |
| 304 | `return {"eig_eigenvalue": eig_value, "eig_eigenvector": eig_vector,` | 결과 dict예요 |
| 305 | `"eigenvalue_error_percent": error_percent,` | (dict 이어짐) |
| 306 | `"vector_mismatch": vector_mismatch,` | (dict 이어짐) |
| 307 | `"passed": error_percent <= EIGEN_TOLERANCE_PERCENT}` | (dict 이어짐) 5% 이내면 True |

**확인 질문 C2** — 262줄의 멈춤 기준을 고유값이 아니라 벡터 변화(`np.linalg.norm(새 벡터 − 이전 벡터) < 1e-6`)로 바꾸면 반복 횟수는 늘까요, 줄까요?

<details>
<summary><b>▶ 정답 보기</b></summary>

**늘어나요.** 대칭 행렬에서 레일리 몫(고유값 추정)의 오차는 벡터 오차의 **제곱** 크기라서 훨씬 빨리 작아져요. 그래서 고유값 기준으로 12회에 멈췄을 때 벡터는 아직 넷째 자리에서 차이가 났어요([0.8505, 0.526] vs [0.8507, 0.5257]). 벡터 기준이면 그 차이가 1e-6 아래로 내려갈 때까지 더 돌아요.

</details>

### Power Iteration 그림 (310~343줄)

왼쪽은 고유값 추정의 수렴, 오른쪽은 고유벡터가 방향을 유지하는 모습이에요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 310 | `def plot_power_iteration(matrix, power_result, save_path=None):` | 수렴 과정 그림 함수예요 |
| 319 | `fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5))` | 1×2 그림, 축 두 개를 이름으로 받아요 |
| 320 | `left.plot(power_result["history"], marker="o", markersize=3)` | 반복마다 고유값 추정을 점선 그래프로 그려요 |
| 321 | `left.set_xlabel("반복 횟수")` | x축 이름이에요 |
| 322 | `left.set_ylabel("고유값 추정 λ (레일리 몫)")` | y축 이름이에요 |
| 323 | `left.set_title(f"Power Iteration 수렴 ({power_result['iterations']}회)")` | 제목에 반복 수(12회)를 넣어요 |
| 324 | `left.grid(alpha=0.3)` | 눈금선이에요 |
| 326 | `circle = make_unit_circle()` | 오른쪽 그림용 단위 원이에요 |
| 327 | `right.plot(*circle, color="tab:blue", label="단위 원")` | 파란 원이에요 |
| 328 | `right.plot(*apply_transform(matrix, circle), color="tab:red",` | A를 적용한 타원을 빨간색으로 그려요 |
| 329 | `label="A를 적용한 결과")` | (인자 이어짐) 범례 |
| 330 | `vector = power_result["eigenvector"]` | 찾은 고유벡터예요 |
| 331 | `eigenvalue = power_result["eigenvalue"]` | 찾은 고유값이에요 |
| 332 | `right.annotate("", xy=vector, xytext=(0, 0),` | 원점에서 v까지 화살표 |
| 333 | `arrowprops={"arrowstyle": "->", "color": "tab:blue"})` | (인자 이어짐) 파란 화살표 |
| 334 | `right.annotate("", xy=eigenvalue * vector, xytext=(0, 0),` | 원점에서 λv(= Av)까지 화살표 |
| 335 | `arrowprops={"arrowstyle": "->", "color": "tab:red",` | (인자 이어짐) 빨간 화살표 |
| 336 | `"linestyle": "--"})` | (인자 이어짐) 점선. 두 화살표가 같은 직선 위에 놓여요 |
| 337 | `right.set_title(f"고유벡터 v는 방향 그대로, 길이만 λ={eigenvalue:.4f}배")` | 그림이 말하는 것을 제목으로 적어요 |
| 338 | `right.set_aspect("equal")` | 방향이 왜곡되지 않게 눈금을 맞춰요 |
| 339 | `right.grid(alpha=0.3)` | 눈금선이에요 |
| 340 | `right.legend(fontsize=8)` | 범례예요 |
| 341 | `fig.tight_layout()` | 간격 조정이에요 |
| 342 | `save_figure(fig, save_path)` | `power_iteration.png`로 저장돼요 |
| 343 | `return fig` | 그림을 돌려줘요 |

### 이미지 준비 (349~403줄)

컬러 사진을 흑백 정사각형 배열로 바꾸는 단계예요. 읽기만 Matplotlib이고 변환은 모두 NumPy예요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 349 | `def to_grayscale(rgb_image):` | 흑백 변환 함수예요 |
| 361 | `return rgb_image[..., :3].astype(float) @ GRAY_WEIGHTS` | `[..., :3]`은 마지막 축의 RGB만(투명도 채널 제외), `astype(float)`로 정수 overflow를 막아요. `(600, 512, 3) @ (3,) → (600, 512)` |
| 364 | `def center_crop_square(image):` | 가운데 정사각형을 잘라 내는 함수예요 |
| 366 | `height, width = image.shape[:2]` | 앞 두 축 크기예요. 600, 512 |
| 367 | `side = min(height, width)` | 짧은 변 512예요 |
| 368 | `top = (height - side) // 2` | 위쪽에서 버릴 줄 수 (600 − 512) // 2 = 44 |
| 369 | `left = (width - side) // 2` | 왼쪽에서 버릴 칸 수 0 |
| 370 | `return image[top:top + side, left:left + side]` | 44~555행, 0~511열을 잘라 `(512, 512)` |
| 373 | `def downsample_by_block_mean(image, factor):` | 블록 평균으로 줄이는 함수예요 |
| 379 | `height, width = image.shape` | 512, 512 |
| 380 | `blocks = image.reshape(height // factor, factor,` | `(512, 512)` → `(256, 2, 256, 2)`로 모양만 바꿔요. 값 순서는 그대로예요 |
| 381 | `width // factor, factor)` | (인자 이어짐) |
| 382 | `return blocks.mean(axis=(1, 3))` | 축 1과 3(블록 안 2×2)을 평균 내 없애요 → `(256, 256)` |
| 385 | `def load_grayscale_square(image_path, size):` | 위 세 단계를 묶은 함수예요 |
| 395 | `image = plt.imread(image_path)   # 읽기만 Matplotlib, 변환은 NumPy` | JPG면 0~255 정수 `(600, 512, 3)` |
| 396 | `if image.ndim == 3:` | 컬러(3차원)면 |
| 397 | `image = to_grayscale(image)` | 흑백으로 바꿔요 |
| 398 | `if image.max() <= 1.0:            # PNG는 0~1 실수로 읽힌다` | PNG처럼 0~1로 읽힌 경우를 확인해요 |
| 399 | `image = image * PIXEL_MAX` | 0~255로 맞춰요 |
| 400 | `square = center_crop_square(image)` | `(512, 512)` |
| 401 | `factor = square.shape[0] // size` | 512 // 256 = 2 |
| 402 | `return downsample_by_block_mean(square[:size * factor,` | 나누어떨어지도록 앞쪽 512줄만 써서 줄여요 |
| 403 | `:size * factor], factor)` | (인자 이어짐) → `(256, 256)` |

### SVD 압축·복원·통계 (406~457줄)

이 미션의 압축 핵심이에요. 분해는 `np.linalg.svd`, k개 선택·복원·저장량·오차 계산은 직접 해요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 406 | `def svd_compress(image, k):` | 큰 특이값 k개만 남기는 함수예요 |
| 418 | `max_rank = min(image.shape)` | 가능한 최대 랭크 256이에요 |
| 419 | `if not 1 <= k <= max_rank:` | k가 범위 밖이면 |
| 420 | `raise ValueError(f"k는 1 이상 {max_rank} 이하여야 합니다: {k}")` | 오류로 알려요. 64×64에 k = 100을 주면 여기서 멈춰요 |
| 422 | `u, sigma, vt = np.linalg.svd(image, full_matrices=False)` | U `(256, 256)`, σ `(256,)` 큰 순서, Vt `(256, 256)`. `full_matrices=False`는 정사각형이 아닐 때 필요한 만큼만 계산해요 |
| 423 | `return u[:, :k], sigma[:k], vt[:k, :]` | 앞 k개만 잘라요. k = 50이면 `(256, 50)`, `(50,)`, `(50, 256)` |
| 426 | `def svd_reconstruct(u_k, sigma_k, vt_k):` | 세 조각으로 복원하는 함수예요 |
| 432 | `return (u_k * sigma_k) @ vt_k` | 브로드캐스팅 `(256, k) * (k,)`로 열마다 σ를 곱한 뒤 `@ (k, 256)` → `(256, 256)` |
| 435 | `def compression_stats(image, k):` | 저장량과 오차를 계산하는 함수예요 |
| 445 | `rows, cols = image.shape` | 256, 256 |
| 446 | `u_k, sigma_k, vt_k = svd_compress(image, k)` | 압축해요 |
| 447 | `restored = svd_reconstruct(u_k, sigma_k, vt_k)` | 복원해요 |
| 448 | `all_sigma = np.linalg.svd(image, compute_uv=False)` | 에너지 분모용 특이값 전체만 구해요(U, V 생략) |
| 449 | `stored_values = k * (rows + cols + 1)` | U_k, σ_k, Vt_k 숫자 개수. k = 10이면 5,130 |
| 450 | `return {` | 결과 dict 시작이에요 |
| 451 | `"k": k,` | (dict 이어짐) |
| 452 | `"stored_values": stored_values,` | (dict 이어짐) |
| 453 | `"original_values": rows * cols,` | (dict 이어짐) 65,536 |
| 454 | `"storage_ratio": stored_values / (rows * cols),` | (dict 이어짐) k = 10이면 0.078 |
| 455 | `"relative_error": (np.linalg.norm(image - restored)` | (dict 이어짐) 행렬에 `norm`을 쓰면 프로베니우스 노름이에요 |
| 456 | `/ np.linalg.norm(image)),` | (위 줄에 이어짐) 원본 크기로 나눈 상대 오차. k = 10이면 0.2378 |
| 457 | `"energy_kept": np.sum(sigma_k ** 2) / np.sum(all_sigma ** 2),` | (dict 이어짐) 특이값 제곱합 비율. k = 10이면 0.9435 |

**확인 질문 C3** — 432줄을 `u_k @ sigma_k @ vt_k`로 바꾸면 어떻게 될까요?

<details>
<summary><b>▶ 정답 보기</b></summary>

`(256, k) @ (k,)`는 행렬-벡터 곱이라 `(256,)`이 되고, 다시 `(256,) @ (k, 256)`은 k ≠ 256이면 **shape 오류**가 나요. 우연히 shape이 맞아도 '각 열에 σ를 곱한다'는 뜻이 아니라 다른 계산이 돼요. σ를 대각 행렬로 쓰려면 `u_k @ np.diag(sigma_k) @ vt_k`처럼 써야 하고, 432줄의 브로드캐스팅은 이것과 같은 결과를 대각 행렬 없이 만들어요.

</details>

### SVD 그림 (461~518줄)

원본과 k별 복원을 나란히, 그리고 특이값과 누적 에너지를 그려요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 461 | `def plot_svd_comparison(image, ks, save_path=None):` | 복원 비교 그림 함수예요 |
| 472 | `panel_count = len(ks) + 1` | 원본 1칸 + k 3개 = 4칸 |
| 473 | `fig, axes = plt.subplots(1, panel_count, figsize=(4 * panel_count, 4.4))` | 1행 4칸 그림이에요 |
| 474 | `axes[0].imshow(image, cmap="gray", vmin=0, vmax=PIXEL_MAX)` | 첫 칸에 원본. `vmin/vmax`를 고정해야 칸끼리 밝기 비교가 공정해요 |
| 475 | `axes[0].set_title(f"원본 {image.shape[0]}×{image.shape[1]}\n"` | 원본 크기를 제목에 써요 |
| 476 | `f"저장 숫자 {image.size:,}개")` | (위 줄에 이어짐) `:,`는 천 단위 쉼표. 65,536개 |
| 477 | `stats_list = []` | k별 통계를 모아요 |
| 478 | `for ax, k in zip(axes[1:], ks):` | 남은 3칸과 k 3개를 짝지어요 |
| 479 | `restored = svd_reconstruct(*svd_compress(image, k))` | 압축 결과 세 조각을 `*`로 풀어 바로 복원해요 |
| 480 | `stats = compression_stats(image, k)` | 저장량·오차를 구해요 |
| 481 | `stats_list.append(stats)` | 실행 기록용으로 모아요 |
| 483 | `ax.imshow(np.clip(restored, 0, PIXEL_MAX), cmap="gray",` | 복원값이 0~255를 조금 벗어날 수 있어 **표시할 때만** 잘라요 |
| 484 | `vmin=0, vmax=PIXEL_MAX)` | (인자 이어짐) 원본과 같은 밝기 범위 |
| 485 | `ax.set_title(f"k = {k}\n저장 {stats['storage_ratio']:.1%}, "` | `:.1%`는 비율을 퍼센트로 표시해요. "저장 7.8%" |
| 486 | `f"오차 {stats['relative_error']:.2%}")` | (위 줄에 이어짐) "오차 23.78%" |
| 487 | `for ax in axes:` | 모든 칸에 대해 |
| 488 | `ax.axis("off")` | 이미지라 눈금을 숨겨요 |
| 489 | `fig.tight_layout()` | 간격 조정이에요 |
| 491 | `fig.suptitle("SVD 저랭크 근사로 이미지 압축·복원", y=1.04)` | `tight_layout` 뒤에 위쪽으로 올려 소제목과 겹치지 않게 해요 |
| 492 | `save_figure(fig, save_path)` | `svd_compression.png`로 저장돼요 |
| 493 | `return fig, stats_list` | 그림과 통계를 돌려줘요 |
| 496 | `def plot_singular_values(image, ks, save_path=None):` | 특이값 그림 함수예요 |
| 498 | `sigma = np.linalg.svd(image, compute_uv=False)` | 특이값 256개만 구해요 |
| 499 | `cumulative_energy = np.cumsum(sigma ** 2) / np.sum(sigma ** 2)` | 앞에서부터 누적한 에너지 비율 `(256,)`. 마지막 값은 1 |
| 500 | `fig, (left, right) = plt.subplots(1, 2, figsize=(12, 4))` | 1×2 그림이에요 |
| 501 | `left.semilogy(np.arange(1, sigma.size + 1), sigma)` | 순번 1~256 대 특이값을 y 로그 눈금으로 그려요 |
| 502 | `use_plain_log_labels(left)` | 로그 눈금 글자가 깨지지 않게 해요 |
| 503 | `left.set_xlabel("특이값 순번")` | x축 이름 |
| 504 | `left.set_ylabel("특이값 σ (로그 눈금)")` | y축 이름 |
| 505 | `left.set_title("특이값은 앞쪽 몇 개가 압도적으로 크다")` | 제목 |
| 506 | `right.plot(np.arange(1, sigma.size + 1), cumulative_energy)` | 누적 에너지 곡선이에요 |
| 507 | `for k in ks:` | k = 10, 50, 100마다 |
| 508 | `right.axvline(k, linestyle=":", color="gray")` | 세로 점선을 그어요 |
| 509 | `right.annotate(f"k={k}: {cumulative_energy[k - 1]:.4f}",` | k번째 값(인덱스 k − 1)을 글자로 적어요 |
| 510 | `(k, cumulative_energy[k - 1]), fontsize=8)` | (인자 이어짐) 글자 위치 |
| 511 | `right.set_xlabel("남긴 특이값 개수 k")` | x축 이름 |
| 512 | `right.set_ylabel("누적 에너지 Σσ_k² / Σσ²")` | y축 이름 |
| 513 | `right.set_title("k에 따른 누적 에너지")` | 제목 |
| 514 | `for ax in (left, right):` | 두 축 모두 |
| 515 | `ax.grid(alpha=0.3)` | 눈금선 |
| 516 | `fig.tight_layout()` | 간격 조정 |
| 517 | `save_figure(fig, save_path)` | `svd_singular_values.png`로 저장돼요 |
| 518 | `return fig` | 그림을 돌려줘요 |

---

## 6. 줄별 해설: `src/calculus.py`

import 줄, 빈 줄, 주석만 있는 줄, 독스트링, 괄호만 있는 줄은 제외했어요. 번호는 실제 파일의 줄 번호예요.

### 상수와 미분 함수 (15~72줄)

중심차분 미분과 Gradient, 예제 함수 두 개예요. `numerical_gradient()`는 역전파 노트북에서도 재사용돼요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 15 | `DEFAULT_STEP = 1e-5          # 중심차분 간격 h` | 너무 크면 근사 오차, 너무 작으면 반올림 오차가 커지는 사이 값이에요 |
| 16 | `DERIVATIVE_TOLERANCE = 1e-4  # 원문 기준: 해석적 미분과의 오차 1e-4 이내` | 원문 합격선이에요 |
| 17 | `CONTOUR_GRID_POINTS = 201    # 등고선용 격자 한 축의 점 개수` | 등고선을 매끄럽게 그릴 격자 밀도예요 |
| 18 | `PLOT_HALF_WIDTH = 3.5        # 그래프 범위 [-3.5, 3.5]` | 반지름 3 원까지 보이게 하는 범위예요 |
| 19 | `ARROW_RADII = (1.0, 2.0, 3.0)    # 화살표를 놓을 등고선(원)의 반지름` | 화살표가 놓일 등고선 세 개예요. 높이 1, 4, 9 |
| 20 | `ARROWS_PER_CONTOUR = 12          # 등고선 하나에 놓을 화살표 수` | 30°마다 하나씩 |
| 23 | `def numerical_derivative(func, x, step=DEFAULT_STEP):` | 1변수 중심차분 함수예요 |
| 36 | `return (func(x + step) - func(x - step)) / (2 * step)` | [f(x+h) − f(x−h)] / 2h. x², x = 3이면 6.0000000000 |
| 39 | `def numerical_gradient(func, point, step=DEFAULT_STEP):` | 다변수 Gradient 함수예요 |
| 52 | `point = np.asarray(point, dtype=float)` | 리스트나 정수 배열이 와도 실수 배열로 바꿔요. 정수 배열에 1e-5를 더하면 잘려서 0이 되는 실수를 막아요 |
| 53 | `gradient = np.zeros_like(point)` | 같은 shape의 0 배열에 결과를 채워요 |
| 54 | `for index in range(point.size):` | 좌표 개수만큼 돌아요. `(2,)`면 2번, W1을 편 `(4,)`면 4번 |
| 56 | `forward = point.copy()` | 앞으로 움직일 복사본이에요 |
| 57 | `backward = point.copy()` | 뒤로 움직일 복사본이에요. 원본은 그대로예요 |
| 58 | `forward.flat[index] += step` | index 번째 좌표만 +h. `.flat`은 몇 차원이든 1차원 위치로 접근해요 |
| 59 | `backward.flat[index] -= step` | 같은 좌표만 −h |
| 60 | `gradient.flat[index] = (func(forward) - func(backward)) / (2 * step)` | 그 좌표의 편미분이에요 |
| 61 | `return gradient` | `(n,)` Gradient예요. (1, 2)에서 [2, 4] |
| 64 | `def square(x):` | f(x) = x² |
| 66 | `return x ** 2` | 제곱이에요 |
| 69 | `def paraboloid(point):` | f(x, y) = x² + y² |
| 71 | `x, y = point` | `(2,)` 배열이든 `(grid_x, grid_y)` 묶음이든 두 개로 풀어요 |
| 72 | `return x ** 2 + y ** 2` | 격자 두 장이 오면 원소별로 계산돼 `(201, 201)` 높이 판이 나와요 |

### 검사 함수 (75~133줄)

원문 미분 기준 검사, 간격 h 비교, 등고선과의 수직 검사예요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 75 | `def check_square_derivative(x=3.0, step=DEFAULT_STEP):` | 원문 검사 함수예요 |
| 81 | `numerical = numerical_derivative(square, x, step)` | 수치 미분이에요 |
| 82 | `analytic = 2 * x` | 해석적 미분 2x = 6 |
| 83 | `abs_error = abs(numerical - analytic)` | 절대 오차 3.93e-11 |
| 84 | `return {"x": x, "step": step, "numerical": numerical,` | 결과 dict예요 |
| 85 | `"analytic": analytic, "abs_error": abs_error,` | (dict 이어짐) |
| 86 | `"passed": abs_error <= DERIVATIVE_TOLERANCE}` | (dict 이어짐) 1e-4 이내면 True |
| 89 | `def compare_step_sizes(x=3.0, steps=(1e-1, 1e-3, 1e-5, 1e-8, 1e-12)):` | h별 오차 비교 함수예요 |
| 98 | `analytic = 2 * x` | 정답 6 |
| 99 | `rows = []` | 결과 목록이에요 |
| 100 | `for step in steps:` | h 다섯 개를 돌아요 |
| 101 | `central = numerical_derivative(square, x, step)` | 중심차분 |
| 102 | `forward = (square(x + step) - square(x)) / step` | 비교용 전방차분이에요 |
| 103 | `rows.append({"step": step,` | 한 행을 추가해요 |
| 104 | `"central_error": abs(central - analytic),` | (dict 이어짐) h = 1e-12에서 5.33e-04로 커져요(반올림 오차) |
| 105 | `"forward_error": abs(forward - analytic)})` | (dict 이어짐) 대체로 h와 같은 크기예요 |
| 106 | `return rows` | 목록을 돌려줘요 |
| 109 | `def contour_tangent_check(func, radii=ARROW_RADII,` | 수직 검사 함수예요 |
| 110 | `arrows_per_contour=ARROWS_PER_CONTOUR):` | (인자 이어짐) |
| 120 | `angles = np.linspace(0, 2 * np.pi, arrows_per_contour, endpoint=False)` | 0, 30°, …, 330°. `endpoint=False`로 0°와 360° 중복을 피해요 |
| 121 | `points, gradients, cosines = [], [], []` | 결과를 모을 리스트 세 개예요 |
| 122 | `for radius in radii:` | 원 3개 |
| 123 | `for angle in angles:` | × 각도 12개 = 36번 |
| 124 | `point = radius * np.array([np.cos(angle), np.sin(angle)])` | 등고선(원) 위의 점이에요 |
| 125 | `tangent = np.array([-np.sin(angle), np.cos(angle)])` | 원의 접선 방향이에요. 매개변수식을 미분한 값이라 Gradient와 독립이에요 |
| 126 | `gradient = numerical_gradient(func, point)` | 그 점의 수치 Gradient예요 |
| 127 | `cosine = (gradient @ tangent` | 내적을 |
| 128 | `/ (np.linalg.norm(gradient) * np.linalg.norm(tangent)))` | (위 줄에 이어짐) 두 길이로 나눈 cos(사잇각). 수직이면 0 |
| 129 | `points.append(point)` | 점 저장 |
| 130 | `gradients.append(gradient)` | Gradient 저장 |
| 131 | `cosines.append(cosine)` | cos 저장 |
| 132 | `return {"points": np.array(points), "gradients": np.array(gradients),` | 리스트를 `(36, 2)` 배열로 바꿔 돌려줘요 |
| 133 | `"max_abs_cosine": float(np.max(np.abs(cosines)))}` | (dict 이어짐) 36개 중 최악의 \|cos\| = 1.41e-11 |

### Gradient 그림 (136~182줄)

등고선 위에 Gradient 화살표를 그려 수직을 눈으로 확인하게 해요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 136 | `def plot_gradient_field(func, save_path=None, title="f(x, y) = x² + y²"):` | Gradient 그림 함수예요 |
| 150 | `axis_values = np.linspace(-PLOT_HALF_WIDTH, PLOT_HALF_WIDTH,` | −3.5~3.5 축을 |
| 151 | `CONTOUR_GRID_POINTS)` | (인자 이어짐) 201개로 나눠요 |
| 152 | `grid_x, grid_y = np.meshgrid(axis_values, axis_values)` | `(201, 201)` 좌표판 두 장 |
| 155 | `heights = func((grid_x, grid_y))` | 튜플로 넘기면 `paraboloid`의 `x, y = point`가 두 판으로 풀려 높이 판 `(201, 201)`이 한 번에 나와요 |
| 156 | `check = contour_tangent_check(func)` | 화살표 위치·방향과 수직 검사 결과예요 |
| 157 | `level_values = [func((radius, 0.0)) for radius in ARROW_RADII]` | 반지름 1, 2, 3 원의 높이 [1, 4, 9]예요 |
| 159 | `fig, ax = plt.subplots(figsize=(7, 7))` | 정사각형 그림이에요 |
| 160 | `background = ax.contour(grid_x, grid_y, heights, levels=15,` | 배경 등고선 15개를 그려요 |
| 161 | `cmap="viridis", alpha=0.5)` | (인자 이어짐) 색상표, 반투명 |
| 162 | `ax.clabel(background, fontsize=7)` | 등고선에 높이 숫자를 적어요 |
| 163 | `ax.contour(grid_x, grid_y, heights, levels=level_values,` | 화살표가 놓인 등고선 3개를 |
| 164 | `colors="black", linewidths=1.2)` | (인자 이어짐) 검은 굵은 선으로 강조해요 |
| 165 | `points = check["points"]` | `(36, 2)` 화살표 시작점 |
| 166 | `gradients = check["gradients"]` | `(36, 2)` Gradient |
| 168 | `unit = gradients / np.linalg.norm(gradients, axis=1, keepdims=True)` | 행마다 길이를 구해 `(36, 1)`로 두고 나눠 단위 벡터로 만들어요. 바깥 원일수록 Gradient가 길어서 방향만 비교하려고요 |
| 169 | `ax.quiver(points[:, 0], points[:, 1], unit[:, 0], unit[:, 1],` | 시작점 x, y와 방향 u, v로 화살표를 그려요 |
| 170 | `color="tab:red", angles="xy", scale_units="xy", scale=1.6,` | (인자 이어짐) 데이터 좌표 기준 방향·길이. 길이 1 / 1.6 ≈ 0.6 |
| 171 | `width=0.004, label="∇f 방향 (단위 벡터)")` | (인자 이어짐) 화살표 두께와 범례 |
| 172 | `ax.set_title(f"{title}의 등고선과 Gradient\n"` | 제목 첫 줄 |
| 173 | `f"검정 원 위 화살표: 접선과의 \|cos\| 최대 "` | (위 줄에 이어짐) |
| 174 | `f"{check['max_abs_cosine']:.1e} (0이면 수직)")` | (위 줄에 이어짐) 수치 근거를 제목에 넣어요 |
| 175 | `ax.set_xlabel("x")` | x축 이름 |
| 176 | `ax.set_ylabel("y")` | y축 이름 |
| 177 | `ax.set_aspect("equal")` | 직각이 직각으로 보이게 해요 |
| 178 | `ax.grid(alpha=0.3)` | 눈금선 |
| 179 | `ax.legend(loc="upper right")` | 범례 |
| 180 | `fig.tight_layout()` | 간격 조정 |
| 181 | `save_figure(fig, save_path)` | `gradient_field.png`로 저장돼요 |
| 182 | `return fig, check` | 그림과 검사 결과를 돌려줘요 |

**확인 질문 C4** — 168줄에서 단위 벡터로 바꾸지 않고 `gradients`를 그대로 그리면 그림이 어떻게 달라질까요?

<details>
<summary><b>▶ 정답 보기</b></summary>

∇f = (2x, 2y)라서 반지름 3 원의 화살표가 반지름 1 원보다 **3배 길어져요.** 바깥 화살표가 그림 밖으로 나가거나 겹쳐 방향 비교가 어려워져요. 길이(가파른 정도)까지 보여 주고 싶다면 그대로 그리는 것도 의미가 있지만, 이 그림의 목적은 '방향이 등고선에 수직'이라서 단위 벡터로 맞췄어요.

</details>

---

## 7. 줄별 해설: `src/optimizer.py`

import 줄, 빈 줄, 주석만 있는 줄, 독스트링, 괄호만 있는 줄은 제외했어요. 번호는 실제 파일의 줄 번호예요.

### 옵티마이저 클래스 (17~86줄)

두 클래스가 같은 `step()`·`reset()` 사용법을 가져서 서로 바꿔 끼울 수 있어요. 상태(속도)는 `Momentum`만 가져요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 17 | `DEFAULT_MOMENTUM_BETA = 0.9   # 원문 지정 beta=0.9` | 원문 지정값이에요 |
| 18 | `CONTOUR_GRID_POINTS = 301` | 경로 그림 배경 등고선의 격자 밀도예요 |
| 19 | `CONTOUR_LEVELS = 20` | 배경 등고선 개수예요 |
| 22 | `class VanillaGD:` | 기본 경사하강법 클래스예요 |
| 31 | `def __init__(self, learning_rate):` | 만들 때 학습률을 받아요 |
| 33 | `self.learning_rate = learning_rate` | 학습률을 객체에 저장해요 |
| 35 | `def step(self, params, grads):` | 한 번 갱신하는 메서드예요 |
| 45 | `return params - self.learning_rate * grads` | θ − η·g. 새 배열을 돌려주고 입력은 그대로예요. (5, 5), g = (10, 10), η = 0.1이면 (4, 4) |
| 47 | `def reset(self):` | 상태가 없어 독스트링만 있는 메서드예요. `Momentum`과 사용법을 맞추려고 둬요 |
| 51 | `class Momentum:` | 모멘텀 클래스예요 |
| 63 | `def __init__(self, learning_rate, beta=DEFAULT_MOMENTUM_BETA):` | 학습률과 β를 받아요 |
| 65 | `self.learning_rate = learning_rate` | 학습률 저장 |
| 66 | `self.beta = beta` | β 저장 |
| 67 | `self.velocity = None` | 속도는 아직 없어요. 파라미터 shape을 알아야 만들 수 있어서 첫 step까지 미뤄요 |
| 69 | `def step(self, params, grads):` | 한 번 갱신하는 메서드예요 |
| 79 | `if self.velocity is None:` | 첫 호출이면 |
| 80 | `self.velocity = np.zeros_like(params, dtype=float)` | params와 같은 shape의 0 속도를 만들어요 |
| 81 | `self.velocity = self.beta * self.velocity - self.learning_rate * grads` | v ← βv − ηg. 객체 상태가 바뀌어요. 첫 번째는 −0.1 × (10, 10) = (−1, −1) |
| 82 | `return params + self.velocity` | θ + v. (5, 5) + (−1, −1) = (4, 4). 두 번째부터 관성이 붙어요 |
| 84 | `def reset(self):` | 속도를 지우는 메서드예요 |
| 86 | `self.velocity = None` | 다음 step에서 0부터 다시 시작해요 |

### 테스트 함수와 경로 실행 (89~152줄)

원형·타원형 함수와 해석적 Gradient, 경로 기록 함수, 거리 계산 함수예요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 89 | `def quadratic(point):` | 원형 그릇 함수예요 |
| 91 | `x, y = point` | 두 좌표로 풀어요 |
| 92 | `return x ** 2 + y ** 2` | x² + y² |
| 95 | `def quadratic_grad(point):` | 그 Gradient예요 |
| 97 | `x, y = point` | 두 좌표로 풀어요 |
| 98 | `return np.array([2 * x, 2 * y])` | (2x, 2y). 실험은 빠른 해석식을 쓰고, 수치 미분은 calculus 모듈에서 따로 검증했어요 |
| 101 | `def elliptic(point):` | 타원형 골짜기 함수예요 |
| 103 | `x, y = point` | 두 좌표로 풀어요 |
| 104 | `return x ** 2 + 10 * y ** 2` | y 방향이 10배 가팔라요 |
| 107 | `def elliptic_grad(point):` | 그 Gradient예요 |
| 109 | `x, y = point` | 두 좌표로 풀어요 |
| 110 | `return np.array([2 * x, 20 * y])` | (2x, 20y). y 곡률 20이 GD 학습률 상한 0.1을 정해요 |
| 113 | `def run_optimizer(optimizer, grad_func, start, num_steps):` | 경로를 기록하는 함수예요 |
| 125 | `optimizer.reset()   # 이전 실험의 속도가 남아 있으면 결과가 달라진다` | 실험마다 상태를 초기화해 재현성을 지켜요 |
| 126 | `params = np.asarray(start, dtype=float)` | 튜플 (5.0, 5.0)을 `(2,)` 실수 배열로 |
| 127 | `path = [params]` | 0번째 점(시작점)을 넣어요 |
| 128 | `for _ in range(num_steps):` | 반복 번호는 쓰지 않아 `_`로 받아요 |
| 129 | `params = optimizer.step(params, grad_func(params))` | 현재 위치의 기울기로 한 걸음 가요 |
| 130 | `path.append(params)` | 새 위치를 기록해요. step이 새 배열을 주므로 이전 점과 섞이지 않아요 |
| 131 | `return np.array(path)` | `(num_steps + 1, 2)` 배열로 바꿔요. 100회면 `(101, 2)` |
| 134 | `def distances_to_origin(path):` | 원점까지 거리 함수예요 |
| 140 | `return np.linalg.norm(path, axis=1)` | `axis=1`이라 행(점)마다 √(x² + y²). `(101, 2)` → `(101,)` |
| 143 | `def first_step_within(path, radius):` | 반경 안에 처음 들어간 반복을 찾는 함수예요 |
| 149 | `inside = np.nonzero(distances_to_origin(path) <= radius)[0]` | 조건이 True인 위치들을 뽑아요. `[0]`은 1차원 결과 배열을 꺼내요 |
| 150 | `if inside.size == 0:` | 한 번도 안 들어갔으면 |
| 151 | `return None` | None을 돌려줘요. 발산·진동한 경우예요 |
| 152 | `return int(inside[0])` | 첫 위치를 일반 정수로. 원형 lr = 0.1 GD는 반경 0.1에 20회째 진입 |

**확인 질문 C5** — `run_optimizer(Momentum(0.1), quadratic_grad, (5, 5), 100)`의 결과 shape과 0행, 1행 값은 무엇일까요?

<details>
<summary><b>▶ 정답 보기</b></summary>

shape은 **`(101, 2)`**예요. 0행은 시작점 **[5, 5]**, 1행은 첫 속도 v = 0.9·0 − 0.1·(10, 10) = (−1, −1)을 더한 **[4, 4]**예요. 첫 걸음은 Vanilla GD와 같고, 두 번째부터 관성이 붙어 달라져요.

</details>

### 경로 그림 (155~231줄)

배경 등고선, 점선 경로, 원점 거리의 로그 그래프를 그려요. 축을 받으면 그 축에 그리고, 안 받으면 새 그림을 만들어 저장해요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 155 | `def _draw_contour(ax, func, half_width_x, half_width_y):` | 배경 등고선 내부 도우미예요 |
| 157 | `xs = np.linspace(-half_width_x, half_width_x, CONTOUR_GRID_POINTS)` | x축 301개 |
| 158 | `ys = np.linspace(-half_width_y, half_width_y, CONTOUR_GRID_POINTS)` | y축 301개 |
| 159 | `grid_x, grid_y = np.meshgrid(xs, ys)` | `(301, 301)` 좌표판 두 장 |
| 160 | `heights = func((grid_x, grid_y))` | 높이 판을 한 번에 계산해요 |
| 161 | `ax.contour(grid_x, grid_y, heights, levels=CONTOUR_LEVELS,` | 등고선 20개를 |
| 162 | `cmap="viridis", alpha=0.45)` | (인자 이어짐) 옅게 그려요 |
| 165 | `def plot_paths(func, paths, title, ax=None, half_width=6.0,` | 경로 그림 함수예요 |
| 166 | `half_width_y=None, save_path=None):` | (인자 이어짐) |
| 181 | `created = ax is None` | 축을 새로 만드는 경우인지 기억해요. 저장 여부를 정할 때 써요 |
| 182 | `if created:` | 새로 만들어야 하면 |
| 183 | `fig, ax = plt.subplots(figsize=(7, 6))` | 그림과 축을 만들어요 |
| 184 | `if half_width_y is None:` | y 범위를 안 받았으면 |
| 185 | `half_width_y = half_width` | x와 같게 해요 |
| 186 | `_draw_contour(ax, func, half_width, half_width_y)` | 배경 등고선 |
| 187 | `for name, path in paths.items():` | 경로마다 |
| 188 | `ax.plot(path[:, 0], path[:, 1], linestyle="--", marker="o",` | x열과 y열로 **점선**을 그려요(원문 요구) |
| 189 | `markersize=2.5, linewidth=1.2, label=name)` | (인자 이어짐) 점마다 작은 원 표시 |
| 190 | `ax.scatter([0], [0], marker="*", s=150, color="gold",` | 최솟값 (0, 0)에 별 |
| 191 | `edgecolor="black", zorder=5, label="최솟값 (0, 0)")` | (인자 이어짐) `zorder=5`로 선 위에 보이게 해요 |
| 192 | `ax.set_xlim(-half_width, half_width)` | x 범위 |
| 193 | `ax.set_ylim(-half_width_y, half_width_y)` | y 범위 |
| 195 | `ax.set_aspect("equal")` | 원형 등고선이 원으로 보이게 해요 |
| 196 | `ax.set_title(title)` | 제목 |
| 197 | `ax.set_xlabel("x")` | x축 이름 |
| 198 | `ax.set_ylabel("y")` | y축 이름 |
| 199 | `ax.grid(alpha=0.3)` | 눈금선 |
| 200 | `ax.legend(fontsize=8, loc="upper left")` | 범례 |
| 201 | `if created:` | 직접 만든 그림이면 |
| 202 | `fig.tight_layout()` | 간격 조정하고 |
| 203 | `save_figure(fig, save_path)` | 저장해요. 축을 받은 경우는 호출한 쪽이 저장해요 |
| 204 | `return ax` | 축을 돌려줘요 |
| 207 | `def plot_distance_curves(paths, title, ax=None, save_path=None):` | 거리 그래프 함수예요 |
| 215 | `created = ax is None` | 위와 같은 방식 |
| 216 | `if created:` | 새로 만들어야 하면 |
| 217 | `fig, ax = plt.subplots(figsize=(7, 5))` | 그림 생성 |
| 218 | `for name, path in paths.items():` | 경로마다 |
| 219 | `distances = distances_to_origin(path)` | `(T,)` 거리 |
| 221 | `ax.semilogy(np.maximum(distances, 1e-16), label=name)` | y 로그 눈금. lr = 0.5처럼 정확히 0이 되면 log 0이 안 되므로 1e-16으로 바꿔 그려요 |
| 222 | `use_plain_log_labels(ax)` | 로그 눈금 글자 깨짐 방지 |
| 223 | `ax.set_xlabel("반복 횟수")` | x축 이름 |
| 224 | `ax.set_ylabel("원점까지 거리 (로그 눈금)")` | y축 이름 |
| 225 | `ax.set_title(title)` | 제목 |
| 226 | `ax.grid(alpha=0.3, which="both")` | 큰·작은 눈금 모두 선 |
| 227 | `ax.legend(fontsize=8)` | 범례 |
| 228 | `if created:` | 직접 만든 그림이면 |
| 229 | `fig.tight_layout()` | 간격 조정 |
| 230 | `save_figure(fig, save_path)` | 저장 |
| 231 | `return ax` | 축을 돌려줘요 |

---

## 8. 줄별 해설: `src/plot_utils.py`

그림 공통 설정 세 가지를 한곳에 모은 보조 모듈이에요. 계산은 하지 않아요. import 줄, 빈 줄, 주석만 있는 줄, 독스트링은 제외했어요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 14 | `KOREAN_FONT_CANDIDATES = ["Malgun Gothic", "AppleGothic", "NanumGothic",` | 운영체제별 한글 글꼴 후보예요(윈도우, 맥, 리눅스) |
| 15 | `"Noto Sans CJK KR"]` | (목록 이어짐) |
| 16 | `SAVE_DPI = 120   # PNG 해상도. 문서에 넣기 충분하면서 파일이 크지 않은 값` | 저장 해상도예요 |
| 19 | `def use_korean_font():` | 한글 글꼴 설정 함수예요 |
| 25 | `installed = {font.name for font in font_manager.fontManager.ttflist}` | 설치된 글꼴 이름을 집합으로 모아요 |
| 26 | `chosen = None` | 아직 고른 글꼴이 없어요 |
| 27 | `for font_name in KOREAN_FONT_CANDIDATES:` | 후보를 순서대로 |
| 28 | `if font_name in installed:` | 설치돼 있으면 |
| 29 | `chosen = font_name` | 고르고 |
| 30 | `break` | 더 찾지 않아요. 이 PC에서는 Malgun Gothic |
| 31 | `if chosen is not None:` | 찾았으면 |
| 32 | `plt.rcParams["font.family"] = chosen` | Matplotlib 전역 기본 글꼴로 정해요 |
| 34 | `plt.rcParams["axes.unicode_minus"] = False` | 눈금의 마이너스를 일반 하이픈으로 그려 네모 깨짐을 막아요 |
| 35 | `return chosen` | 고른 이름을 돌려줘요 |
| 38 | `def use_plain_log_labels(ax, axis="y"):` | 로그 눈금 글자 함수예요 |
| 44 | `formatter = FuncFormatter(lambda value, _: f"{value:.0e}")` | 눈금 값을 "1e-05" 같은 일반 글자로 바꾸는 규칙이에요. 기본 수식 글자(10⁻⁵)의 마이너스가 한글 글꼴에 없어서예요 |
| 45 | `target = ax.yaxis if axis == "y" else ax.xaxis` | 어느 축에 적용할지 골라요 |
| 46 | `target.set_major_formatter(formatter)` | 큰 눈금 글자에 규칙을 적용해요 |
| 49 | `def save_figure(fig, save_path):` | PNG 저장 함수예요 |
| 59 | `if save_path is None:` | 경로가 없으면 |
| 60 | `return None` | 저장하지 않고 끝내요(노트북에서 화면에만 보일 때) |
| 61 | `path = Path(save_path)` | 문자열도 Path 객체로 |
| 63 | `path.parent.mkdir(parents=True, exist_ok=True)` | `outputs/`가 없으면 만들어요. 이미 있어도 오류가 나지 않아요 |
| 64 | `fig.savefig(path, dpi=SAVE_DPI, bbox_inches="tight")` | 여백을 줄여 저장해요 |
| 65 | `return path` | 저장 경로를 돌려줘요 |

---

## 9. 줄별 해설: `scripts/run_all.py`

모든 실험 조건과 실행 순서, 기록 형식을 담은 실행 스크립트예요. import 줄(`matplotlib.use` 사이에 끼어 있는 import 포함), 빈 줄, 주석만 있는 줄, 독스트링, 괄호만 있는 줄은 제외했어요.

### 경로와 실험 조건 (24~74줄)

원문 기능 요구 사항의 수치를 상수로 모았어요. 조건을 바꿔 다시 실험할 때 여기만 고치면 돼요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 24 | `matplotlib.use("Agg")   # 창을 띄우지 않고 파일로만 그린다` | pyplot을 import하기 전에 화면 없는 그리기 방식으로 정해요 |
| 29 | `PROJECT_ROOT = Path(__file__).resolve().parent.parent` | 이 파일(scripts/run_all.py)의 두 단계 위 = A2-1 폴더 |
| 30 | `sys.path.insert(0, str(PROJECT_ROOT))   # src 패키지를 찾게 한다` | `from src import ...`가 되도록 A2-1을 검색 경로 맨 앞에 넣어요 |
| 35 | `OUTPUT_DIR = PROJECT_ROOT / "outputs"` | 그림·기록 폴더 |
| 36 | `DATA_DIR = PROJECT_ROOT / "data"` | 흑백 사진 저장 폴더 |
| 37 | `LOG_PATH = OUTPUT_DIR / "run_log.txt"` | 실행 기록 파일 |
| 38 | `NOTEBOOKS = [PROJECT_ROOT / "notebooks" / "backprop_derivation.ipynb",` | 실행할 노트북 목록 |
| 39 | `PROJECT_ROOT / "notebooks" / "probability_loss.ipynb"]` | (목록 이어짐) |
| 40 | `PACKAGES = ["numpy", "matplotlib", "seaborn", "nbconvert", "ipykernel"]` | 버전을 기록할 패키지 |
| 41 | `NOTEBOOK_TIMEOUT_SECONDS = 600` | 셀 하나가 10분을 넘으면 실패로 봐요 |
| 42 | `RANDOM_SEED = 42                   # 원문 지정 시드` | 원문 지정 시드 |
| 45 | `ROTATION_DEGREES = 45` | 회전 각도 |
| 46 | `SCALE = (2, 0.5)` | 원문 지정 S(2, 0.5) |
| 47 | `SHEAR_K = 0.8` | 전단 계수(원문은 k를 정하지 않아 기울기가 잘 보이는 값으로 골랐어요) |
| 50 | `EXTRA_AREA_MATRICES = {` | det ≠ 1 검사용 행렬 dict |
| 51 | `"일반 행렬 [[1.5, 0.5], [0.25, 1]]": np.array(` | det = 1.375 |
| 52 | `[[1.5, 0.5], [0.25, 1.0]]),` | (인자 이어짐) |
| 53 | `"뒤집기+늘이기 [[1, 0], [0, -1.5]]": np.array(` | det = −1.5, 위아래 뒤집힘 |
| 54 | `[[1.0, 0.0], [0.0, -1.5]]),` | (인자 이어짐) |
| 56 | `EIGEN_MATRICES = {` | Power Iteration 시험 행렬 |
| 57 | `"A (원문 예시, 대칭)": np.array([[4.0, 1.0], [1.0, 3.0]]),` | 원문 결과 예시의 행렬 |
| 58 | `"B (3×3 대칭, 직접 고름)": np.array(` | 2×2가 아닌 경우도 확인 |
| 59 | `[[6.0, 2.0, 1.0], [2.0, 3.0, 1.0], [1.0, 1.0, 1.0]]),` | (인자 이어짐) |
| 61 | `SAMPLE_IMAGE = "grace_hopper.jpg"  # Matplotlib 내장 공개 사진(미 해군 촬영)` | 공개 이미지 |
| 62 | `IMAGE_SIZE = 256                   # k=100이 의미를 갖도록 짧은 변 ≥ 100` | 원문 권장(64)과 다른 이유는 개념 편 3-5절 |
| 63 | `SVD_KS = [10, 50, 100]` | 원문 지정 k |
| 64 | `START_POINT = (5.0, 5.0)` | 결과 예시의 시작점 |
| 65 | `BASE_LEARNING_RATE = 0.1` | 원문 지정 lr |
| 66 | `BASE_STEPS = 100` | 원문 지정 100회 |
| 67 | `ORIGIN_RADIUS = 0.1                # 원문 기준: 원점 반경 0.1 이내` | 합격선 |
| 68 | `DIVERGENCE_LEARNING_RATES = [0.1, 0.5, 0.9, 1.0, 1.05]` | 수렴·한 번에·진동 수렴·영원한 진동·발산을 모두 보여 주는 값들 |
| 69 | `DIVERGENCE_STEPS = 20` | 발산 실험은 20회면 충분해요 |
| 70 | `ELLIPTIC_LEARNING_RATES = [0.01, 0.05, 0.1]` | 작은·예시·한계 학습률 |
| 71 | `SWEEP_LEARNING_RATES = [0.005, 0.01, 0.02, 0.03, 0.05, 0.07, 0.09, 0.095,` | 스윕할 학습률 13개 |
| 72 | `0.1, 0.12, 0.15, 0.18, 0.19]` | (목록 이어짐) Momentum 안정 한계 0.19까지 |
| 73 | `SWEEP_MAX_STEPS = 1000` | 스윕 최대 반복 |
| 74 | `SWEEP_RADIUS = 1e-3                # 수렴 판정 반경(학습률 비교용)` | 비교용 도달 반경 |

### 선형대수 실험 (77~133줄)

변환·면적, Power Iteration, SVD를 차례로 실행하고 기록해요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 77 | `def run_linear_algebra(log):` | 선형대수 단계 함수예요. `log` 리스트에 줄을 덧붙여요 |
| 79 | `log.append("[1] 선형대수")` | 절 제목 |
| 80 | `_, results = linear_algebra.plot_all_transformations(` | 원문 세 변환 그림을 그리고 결과를 받아요 |
| 81 | `np.radians(ROTATION_DEGREES), SCALE, SHEAR_K,` | (인자 이어짐) 45°를 라디안으로 |
| 82 | `save_path=OUTPUT_DIR / "linear_transformations.png")` | (인자 이어짐) |
| 83 | `fig, axes = plt.subplots(1, len(EXTRA_AREA_MATRICES), figsize=(10, 5))` | 추가 행렬 2칸 그림 |
| 84 | `for ax, (name, matrix) in zip(axes, EXTRA_AREA_MATRICES.items()):` | 칸과 행렬을 짝지어요 |
| 85 | `_, check = linear_algebra.plot_transformation(matrix, name, ax=ax)` | 그리고 검사해요 |
| 86 | `results[name] = (matrix, check)` | 같은 결과 dict에 합쳐 한 번에 기록해요 |
| 87 | `fig.tight_layout()` | 간격 조정 |
| 88 | `save_figure(fig, OUTPUT_DIR / "determinant_area.png")` | 저장 |
| 89 | `for name, (matrix, check) in results.items():` | 다섯 행렬 결과를 |
| 90 | `log.append(f"  {name}: 행렬 {np.round(matrix, 4).tolist()}")` | 행렬 값을 기록하고 |
| 91 | `log.append(f"    det = {check['det']:.6f}, 면적 전 "` | det와 넓이를 |
| 92 | `f"{check['area_before']:.6f} → 후 "` | (위 줄에 이어짐) |
| 93 | `f"{check['area_after']:.6f}, 면적비 = "` | (위 줄에 이어짐) |
| 94 | `f"{check['area_ratio']:.6f}, 오차 = "` | (위 줄에 이어짐) |
| 95 | `f"{check['error_percent']:.2e}% → "` | (위 줄에 이어짐) 오차를 지수 표기로 |
| 96 | `f"{'통과' if check['passed'] else '실패'} (1% 이내)")` | (위 줄에 이어짐) 판정 |
| 98 | `for name, matrix in EIGEN_MATRICES.items():` | 고유값 시험 행렬마다 |
| 99 | `power = linear_algebra.power_iteration(matrix)` | 직접 구해요 |
| 100 | `compare = linear_algebra.compare_with_numpy_eig(matrix, power)` | 검증해요 |
| 101 | `log.append(f"  Power Iteration {name}: 수렴 {power['iterations']}회"` | 반복 수를 |
| 102 | `f" (tol=1e-6), λ = {power['eigenvalue']:.6f}, "` | (위 줄에 이어짐) 고유값을 |
| 103 | `f"v = {np.round(power['eigenvector'], 4).tolist()}")` | (위 줄에 이어짐) 고유벡터를 기록해요 |
| 104 | `log.append(f"    np.linalg.eig(검증용): λ = "` | 검증값을 |
| 105 | `f"{compare['eig_eigenvalue']:.6f}, v = "` | (위 줄에 이어짐) |
| 106 | `f"{np.round(compare['eig_eigenvector'], 4).tolist()}")` | (위 줄에 이어짐) |
| 107 | `log.append(f"    고유값 오차 = "` | 오차와 판정을 |
| 108 | `f"{compare['eigenvalue_error_percent']:.2e}%, "` | (위 줄에 이어짐) |
| 109 | `f"벡터 불일치(1−\|cos\|) = "` | (위 줄에 이어짐) |
| 110 | `f"{compare['vector_mismatch']:.2e} → "` | (위 줄에 이어짐) |
| 111 | `f"{'통과' if compare['passed'] else '실패'} (5% 이내)")` | (위 줄에 이어짐) |
| 112 | `first_matrix = EIGEN_MATRICES["A (원문 예시, 대칭)"]` | 그림은 2×2 행렬 A로만 그려요(오른쪽 그림이 2D라서) |
| 113 | `linear_algebra.plot_power_iteration(` | 수렴 그림을 |
| 114 | `first_matrix, linear_algebra.power_iteration(first_matrix),` | (인자 이어짐) 한 번 더 계산한 결과로 |
| 115 | `save_path=OUTPUT_DIR / "power_iteration.png")` | (인자 이어짐) 저장해요 |
| 117 | `image_path = cbook.get_sample_data(SAMPLE_IMAGE, asfileobj=False)` | 내장 사진의 파일 경로(파일 객체 말고 경로)를 받아요 |
| 118 | `image = linear_algebra.load_grayscale_square(image_path, IMAGE_SIZE)` | `(256, 256)` 흑백 |
| 119 | `DATA_DIR.mkdir(exist_ok=True)` | data 폴더 준비 |
| 120 | `plt.imsave(DATA_DIR / "grace_hopper_gray_256.png", image,` | 실험에 쓴 흑백 사진을 남겨요 |
| 121 | `cmap="gray", vmin=0, vmax=255)` | (인자 이어짐) |
| 122 | `log.append(f"  SVD 이미지: {SAMPLE_IMAGE} → 흑백 {image.shape}, "` | 이미지 정보 기록 |
| 123 | `f"밝기 범위 {image.min():.1f}~{image.max():.1f}")` | (위 줄에 이어짐) 4.6~255.0 |
| 124 | `_, stats_list = linear_algebra.plot_svd_comparison(` | 복원 비교 그림과 통계 |
| 125 | `image, SVD_KS, save_path=OUTPUT_DIR / "svd_compression.png")` | (인자 이어짐) |
| 126 | `linear_algebra.plot_singular_values(` | 특이값 그림 |
| 127 | `image, SVD_KS, save_path=OUTPUT_DIR / "svd_singular_values.png")` | (인자 이어짐) |
| 128 | `for stats in stats_list:` | k마다 |
| 129 | `log.append(f"    k={stats['k']:>3}: 저장 숫자 "` | `:>3`은 3칸 오른쪽 정렬 |
| 130 | `f"{stats['stored_values']:,}/{stats['original_values']:,}"` | (위 줄에 이어짐) 5,130/65,536 |
| 131 | `f" ({stats['storage_ratio']:.1%}), 상대 오차 "` | (위 줄에 이어짐) |
| 132 | `f"{stats['relative_error']:.4f}, 에너지 보존 "` | (위 줄에 이어짐) |
| 133 | `f"{stats['energy_kept']:.4f}")` | (위 줄에 이어짐) |

### 미적분 실험 (136~152줄)

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 136 | `def run_calculus(log):` | 미적분 단계 함수예요 |
| 138 | `log.append("[2] 미적분")` | 절 제목 |
| 139 | `check = calculus.check_square_derivative()` | x², x = 3 검사 |
| 140 | `log.append(f"  f(x)=x², x=3, h={check['step']}: 수치 미분 = "` | 결과를 |
| 141 | `f"{check['numerical']:.10f}, 해석적 = {check['analytic']}, "` | (위 줄에 이어짐) 소수 10자리로 |
| 142 | `f"오차 = {check['abs_error']:.2e} → "` | (위 줄에 이어짐) |
| 143 | `f"{'통과' if check['passed'] else '실패'} (1e-4 이내)")` | (위 줄에 이어짐) |
| 144 | `for row in calculus.compare_step_sizes():` | h 다섯 개 비교 |
| 145 | `log.append(f"    h={row['step']:.0e}: 중심차분 오차 "` | 행마다 기록 |
| 146 | `f"{row['central_error']:.2e}, 전방차분 오차 "` | (위 줄에 이어짐) |
| 147 | `f"{row['forward_error']:.2e}")` | (위 줄에 이어짐) |
| 148 | `_, field = calculus.plot_gradient_field(` | Gradient 그림과 검사 |
| 149 | `calculus.paraboloid, save_path=OUTPUT_DIR / "gradient_field.png")` | (인자 이어짐) |
| 150 | `log.append(f"  Gradient 화살표 {len(field['points'])}개: 접선과의 "` | 36개 |
| 151 | `f"\|cos(사잇각)\| 최대 = {field['max_abs_cosine']:.2e} "` | (위 줄에 이어짐) 1.41e-11 |
| 152 | `f"(0이면 수직)")` | (위 줄에 이어짐) |

### 원형 함수 최적화 실험 (155~210줄)

원문 조건(lr = 0.1, 100회)의 GD·Momentum 비교와 학습률별 발산 실험이에요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 155 | `def run_quadratic_experiments(log):` | 원형 함수 실험 함수예요 |
| 157 | `log.append("[3] 최적화: f(x,y)=x²+y²")` | 절 제목 |
| 158 | `paths = {` | 이름: 경로 dict |
| 159 | `f"Vanilla GD (lr={BASE_LEARNING_RATE})": optimizer.run_optimizer(` | GD 경로를 |
| 160 | `optimizer.VanillaGD(BASE_LEARNING_RATE), optimizer.quadratic_grad,` | (인자 이어짐) |
| 161 | `START_POINT, BASE_STEPS),` | (인자 이어짐) (5, 5)에서 100회 → `(101, 2)` |
| 162 | `f"Momentum (lr={BASE_LEARNING_RATE}, β=0.9)":` | Momentum 경로 이름 |
| 163 | `optimizer.run_optimizer(` | (dict 이어짐) |
| 164 | `optimizer.Momentum(BASE_LEARNING_RATE),` | (인자 이어짐) 같은 학습률 |
| 165 | `optimizer.quadratic_grad, START_POINT, BASE_STEPS),` | (인자 이어짐) 같은 시작점·횟수로 공정하게 비교 |
| 167 | `for name, path in paths.items():` | 두 경로마다 |
| 168 | `distance = optimizer.distances_to_origin(path)[-1]` | 마지막 점의 원점 거리 |
| 169 | `log.append(f"  {name}: {BASE_STEPS}회 후 "` | 결과 기록 |
| 170 | `f"({path[-1][0]:.3e}, {path[-1][1]:.3e}), "` | (위 줄에 이어짐) 마지막 좌표 |
| 171 | `f"원점 거리 {distance:.3e} → "` | (위 줄에 이어짐) |
| 172 | `f"{'반경 0.1 이내' if distance <= ORIGIN_RADIUS else '밖'}"` | (위 줄에 이어짐) 원문 판정 |
| 173 | `f", 반경 0.1 첫 진입 "` | (위 줄에 이어짐) |
| 174 | `f"{optimizer.first_step_within(path, ORIGIN_RADIUS)}회")` | (위 줄에 이어짐) GD 20회, Momentum 10회 |
| 175 | `fig, (left, right) = plt.subplots(1, 2, figsize=(14, 6))` | 경로 + 거리 두 칸 |
| 176 | `optimizer.plot_paths(optimizer.quadratic, paths,` | 등고선 위 점선 경로를 겹쳐 그려요(원문 요구) |
| 177 | `"x²+y², 시작점 (5, 5), 100회", ax=left)` | (인자 이어짐) |
| 178 | `optimizer.plot_distance_curves(paths, "원점까지 거리", ax=right)` | 거리 로그 그래프 |
| 179 | `fig.tight_layout()` | 간격 조정 |
| 180 | `save_figure(fig, OUTPUT_DIR / "gd_vs_momentum_quadratic.png")` | 저장 |
| 182 | `divergence_paths = {}` | 학습률별 경로 dict |
| 183 | `for learning_rate in DIVERGENCE_LEARNING_RATES:` | lr 다섯 개 |
| 184 | `path = optimizer.run_optimizer(` | GD 경로를 |
| 185 | `optimizer.VanillaGD(learning_rate), optimizer.quadratic_grad,` | (인자 이어짐) |
| 186 | `START_POINT, DIVERGENCE_STEPS)` | (인자 이어짐) 20회 → `(21, 2)` |
| 187 | `divergence_paths[f"lr={learning_rate} (배율 "` | 이름에 배율을 넣어 |
| 188 | `f"{1 - 2 * learning_rate:+.1f})"] = path` | (위 줄에 이어짐) 그래프에서 바로 읽게 해요. `:+`는 부호 표시 |
| 189 | `distances = optimizer.distances_to_origin(path)` | 거리 `(21,)` |
| 190 | `log.append(f"  Vanilla GD lr={learning_rate}: 갱신 배율 "` | 기록 |
| 191 | `f"1−2·lr = {1 - 2 * learning_rate:+.2f}, "` | (위 줄에 이어짐) |
| 192 | `f"{DIVERGENCE_STEPS}회 후 원점 거리 {distances[-1]:.3e}"` | (위 줄에 이어짐) lr = 1.05는 47.57 |
| 193 | `f" (시작 {distances[0]:.3f})")` | (위 줄에 이어짐) 시작 7.071 |
| 194 | `fig, (left, right) = plt.subplots(1, 2, figsize=(14, 6))` | 두 칸 그림 |
| 197 | `for name, path in divergence_paths.items():` | 시작 (5, 5)라 x, y가 같아 2D 경로가 대각선에 겹치므로, 대신 x 좌표만 그려요 |
| 198 | `left.plot(path[:, 0], linestyle="--", marker="o", markersize=3,` | 반복 번호 대 x 좌표 |
| 199 | `label=name)` | (인자 이어짐) |
| 200 | `left.axhline(0, color="black", linewidth=0.8)` | 0 기준선. 부호가 바뀌는 진동이 잘 보여요 |
| 201 | `left.set_ylim(-30, 30)` | 발산 선이 그림을 덮지 않게 범위를 제한해요 |
| 202 | `left.set_xlabel("반복 횟수")` | x축 이름 |
| 203 | `left.set_ylabel("x 좌표 (y도 같은 값)")` | y축 이름 |
| 204 | `left.set_title("학습률별 Vanilla GD의 x 좌표 (20회, 시작 5)")` | 제목 |
| 205 | `left.grid(alpha=0.3)` | 눈금선 |
| 206 | `left.legend(fontsize=8)` | 범례 |
| 207 | `optimizer.plot_distance_curves(divergence_paths,` | 오른쪽: 거리 로그 그래프 |
| 208 | `"학습률별 원점까지 거리", ax=right)` | (인자 이어짐) |
| 209 | `fig.tight_layout()` | 간격 조정 |
| 210 | `save_figure(fig, OUTPUT_DIR / "gd_learning_rate_divergence.png")` | 저장 |

### 타원형 함수 최적화 실험 (213~275줄)

학습률 세 개의 경로 비교와 학습률 13개 스윕이에요.

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 213 | `def run_elliptic_experiments(log):` | 타원형 실험 함수예요 |
| 215 | `log.append("[4] 최적화: f(x,y)=x²+10y²")` | 절 제목 |
| 216 | `fig, axes = plt.subplots(1, len(ELLIPTIC_LEARNING_RATES),` | lr 3개 = 3칸 |
| 217 | `figsize=(6 * len(ELLIPTIC_LEARNING_RATES), 5))` | (인자 이어짐) |
| 218 | `for ax, learning_rate in zip(axes, ELLIPTIC_LEARNING_RATES):` | 칸과 lr을 짝지어요 |
| 219 | `paths = {` | 두 옵티마이저 경로 |
| 220 | `"Vanilla GD": optimizer.run_optimizer(` | GD |
| 221 | `optimizer.VanillaGD(learning_rate),` | (인자 이어짐) |
| 222 | `optimizer.elliptic_grad, START_POINT, BASE_STEPS),` | (인자 이어짐) |
| 223 | `"Momentum (β=0.9)": optimizer.run_optimizer(` | Momentum |
| 224 | `optimizer.Momentum(learning_rate),` | (인자 이어짐) |
| 225 | `optimizer.elliptic_grad, START_POINT, BASE_STEPS),` | (인자 이어짐) 같은 조건 |
| 227 | `for name, path in paths.items():` | 경로마다 |
| 228 | `log.append(f"  lr={learning_rate} {name}: {BASE_STEPS}회 후 "` | 기록 |
| 229 | `f"({path[-1][0]:.3e}, {path[-1][1]:.3e}), 원점 거리"` | (위 줄에 이어짐) |
| 230 | `f" {optimizer.distances_to_origin(path)[-1]:.3e}")` | (위 줄에 이어짐) |
| 231 | `optimizer.plot_paths(optimizer.elliptic, paths,` | 그 칸에 두 경로를 겹쳐요(원문 요구) |
| 232 | `f"x²+10y², lr={learning_rate}, 100회", ax=ax,` | (인자 이어짐) |
| 233 | `half_width=6, half_width_y=6)` | (인자 이어짐) |
| 234 | `fig.tight_layout()` | 간격 조정 |
| 235 | `save_figure(fig, OUTPUT_DIR / "gd_vs_momentum_elliptic.png")` | 저장 |
| 237 | `log.append(f"  학습률 스윕: 원점 반경 {SWEEP_RADIUS} 첫 진입 반복 "` | 스윕 설명 기록 |
| 238 | `f"(최대 {SWEEP_MAX_STEPS}회, None=도달 못 함)")` | (위 줄에 이어짐) |
| 239 | `sweep = {"Vanilla GD": [], "Momentum (β=0.9)": []}` | 결과 모음 |
| 241 | `with np.errstate(over="ignore", invalid="ignore"):` | 발산하면 overflow 경고가 나는 게 정상이라 이 블록에서만 꺼요 |
| 242 | `for learning_rate in SWEEP_LEARNING_RATES:` | lr 13개 |
| 243 | `gd_path = optimizer.run_optimizer(` | GD 1000회 |
| 244 | `optimizer.VanillaGD(learning_rate), optimizer.elliptic_grad,` | (인자 이어짐) |
| 245 | `START_POINT, SWEEP_MAX_STEPS)` | (인자 이어짐) `(1001, 2)` |
| 246 | `momentum_path = optimizer.run_optimizer(` | Momentum 1000회 |
| 247 | `optimizer.Momentum(learning_rate), optimizer.elliptic_grad,` | (인자 이어짐) |
| 248 | `START_POINT, SWEEP_MAX_STEPS)` | (인자 이어짐) |
| 249 | `gd_steps = optimizer.first_step_within(gd_path, SWEEP_RADIUS)` | 반경 1e-3 첫 진입. 발산이면 None |
| 250 | `momentum_steps = optimizer.first_step_within(momentum_path,` | Momentum도 |
| 251 | `SWEEP_RADIUS)` | (인자 이어짐) |
| 252 | `sweep["Vanilla GD"].append(gd_steps)` | 저장 |
| 253 | `sweep["Momentum (β=0.9)"].append(momentum_steps)` | 저장 |
| 254 | `log.append(f"    lr={learning_rate:<6}: GD {gd_steps}, "` | `:<6`은 6칸 왼쪽 정렬 |
| 255 | `f"Momentum {momentum_steps}")` | (위 줄에 이어짐) |
| 257 | `fig, ax = plt.subplots(figsize=(8, 5))` | 스윕 그래프 |
| 258 | `for name, steps in sweep.items():` | 옵티마이저마다 |
| 260 | `reached = [s if s is not None else np.nan for s in steps]` | 도달한 경우만 값, 아니면 nan(선이 끊겨 그려져요) |
| 261 | `failed = [SWEEP_MAX_STEPS if s is None else np.nan for s in steps]` | 못 한 경우만 위쪽 끝(1000)에 |
| 262 | `line = ax.plot(SWEEP_LEARNING_RATES, reached, marker="o",` | 도달 반복 수 선 |
| 263 | `label=name)[0]` | (인자 이어짐) `plot`이 돌려준 선 목록의 첫 번째, 색을 다시 쓰려고요 |
| 264 | `ax.scatter(SWEEP_LEARNING_RATES, failed, marker="x", s=80,` | 실패를 X로 |
| 265 | `color=line.get_color())` | (인자 이어짐) 같은 색 |
| 266 | `ax.axvline(0.1, linestyle=":", color="gray")` | GD 안정 한계선 |
| 267 | `ax.annotate("GD 안정 한계 lr < 0.1\n(y축 배율 1-20·lr)", (0.1, 600),` | 설명 글자 |
| 268 | `fontsize=8)` | (인자 이어짐) |
| 269 | `ax.set_xlabel("학습률 lr")` | x축 이름 |
| 270 | `ax.set_ylabel(f"반경 {SWEEP_RADIUS} 도달 반복 수 (X: 못 함)")` | y축 이름 |
| 271 | `ax.set_title("x²+10y²: 학습률에 따른 수렴 속도")` | 제목 |
| 272 | `ax.grid(alpha=0.3)` | 눈금선 |
| 273 | `ax.legend()` | 범례 |
| 274 | `fig.tight_layout()` | 간격 조정 |
| 275 | `save_figure(fig, OUTPUT_DIR / "elliptic_learning_rate_sweep.png")` | 저장 |

### 노트북 실행과 main (278~337줄)

| 원본 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 278 | `def run_notebooks(log):` | 노트북 실행 단계 함수예요 |
| 280 | `log.append("[5] 노트북 전체 실행 (nbconvert --execute --inplace)")` | 절 제목 |
| 281 | `for notebook_path in NOTEBOOKS:` | 노트북 두 개 |
| 282 | `command = [sys.executable, "-m", "nbconvert", "--to", "notebook",` | 지금 쓰는 Python(가상환경)으로 nbconvert를 실행할 명령이에요 |
| 283 | `"--execute", "--inplace",` | (목록 이어짐) 실행하고 같은 파일에 결과 저장 |
| 284 | `f"--ExecutePreprocessor.timeout={NOTEBOOK_TIMEOUT_SECONDS}",` | (목록 이어짐) 셀 시간 제한 |
| 285 | `notebook_path.name]` | (목록 이어짐) 파일 이름만. 실행 위치를 notebooks/로 줄 거라서요 |
| 286 | `result = subprocess.run(command, cwd=notebook_path.parent,` | notebooks/ 폴더에서 실행해요. 노트북의 `Path.cwd().parent`가 A2-1이 되도록요 |
| 287 | `capture_output=True, text=True,` | (인자 이어짐) 출력을 문자열로 받아요 |
| 288 | `encoding="utf-8", errors="replace")` | (인자 이어짐) 한글이 깨지지 않게 |
| 289 | `notebook = json.loads(notebook_path.read_text(encoding="utf-8"))` | 실행된 노트북 JSON을 읽어요 |
| 290 | `code_cells = [cell for cell in notebook["cells"]` | 코드 셀만 골라요 |
| 291 | `if cell["cell_type"] == "code"]` | (위 줄에 이어짐) 역전파 7개, 확률 6개 |
| 292 | `error_count = sum(` | 오류 출력 개수를 세요 |
| 293 | `1 for cell in code_cells for output in cell["outputs"]` | (인자 이어짐) 모든 셀의 모든 출력 중 |
| 294 | `if output["output_type"] == "error"` | (인자 이어짐) 오류 출력이거나 |
| 295 | `or output.get("name") == "stderr")` | (인자 이어짐) 경고(stderr) 출력이면 1씩. 0건이었어요 |
| 296 | `log.append(f"  {notebook_path.name}: 반환 코드 {result.returncode},"` | 기록 |
| 297 | `f" 코드 셀 {len(code_cells)}개, 오류·stderr {error_count}건")` | (위 줄에 이어짐) |
| 298 | `if result.returncode != 0:` | nbconvert가 실패했으면 |
| 299 | `log.append("    " + result.stderr.strip().replace("\n", "\n    "))` | 오류 내용을 들여 써서 기록해요 |
| 300 | `for cell in code_cells:` | 셀마다 |
| 301 | `for output in cell["outputs"]:` | 출력마다 |
| 302 | `if output.get("name") != "stdout":` | 일반 출력이 아니면 |
| 303 | `continue` | 건너뛰어요(그림 등) |
| 304 | `for line in "".join(output["text"]).splitlines():` | 출력 글을 줄로 나눠 |
| 305 | `if line.startswith("[검증]"):` | 검증 줄만 |
| 306 | `log.append(f"    {line}")` | 실행 기록에 옮겨요 |
| 309 | `def main():` | 전체 실행 함수예요 |
| 311 | `np.random.seed(RANDOM_SEED)` | 원문 지정 시드. Power Iteration 시작 벡터가 여기에 의존해요 |
| 312 | `use_korean_font()` | 한글 글꼴 |
| 313 | `OUTPUT_DIR.mkdir(exist_ok=True)` | outputs 폴더 |
| 314 | `started = time.time()` | 시작 시각(초) |
| 315 | `log = ["A2-1 실행 기록", "=" * 40,` | 기록 머리글 |
| 316 | `f"실행 시각  : {datetime.now().astimezone():%Y-%m-%d %H:%M:%S %z}",` | (목록 이어짐) 시간대 포함 시각 |
| 317 | `f"환경       : Python {platform.python_version()}, "` | (목록 이어짐) Python 버전 |
| 318 | `f"{platform.system()} {platform.release()}",` | (위 줄에 이어짐) OS |
| 319 | `"라이브러리 : " + ", ".join(` | (목록 이어짐) 패키지 버전을 |
| 320 | `f"{name} {version(name)}" for name in PACKAGES),` | (인자 이어짐) 쉼표로 이어요 |
| 321 | `f"시드       : np.random.seed({RANDOM_SEED})", ""]` | (목록 이어짐) 시드와 빈 줄 |
| 322 | `for step in (run_linear_algebra, run_calculus,` | 단계 함수 다섯 개를 차례로 |
| 323 | `run_quadratic_experiments, run_elliptic_experiments,` | (목록 이어짐) |
| 324 | `run_notebooks):` | (목록 이어짐) |
| 325 | `step(log)` | 각 단계가 log에 줄을 덧붙여요 |
| 326 | `plt.close("all")   # 그림을 계속 쌓아 두면 메모리를 차지한다` | 단계가 끝나면 열린 그림을 닫아요 |
| 327 | `log.append("")` | 단계 사이 빈 줄 |
| 328 | `pngs = sorted(path.name for path in OUTPUT_DIR.glob("*.png"))` | 저장된 PNG 이름 목록(14개) |
| 329 | `log.append(f"outputs/ PNG {len(pngs)}개: " + ", ".join(pngs))` | 기록 |
| 330 | `log.append(f"소요 시간: {time.time() - started:.1f}초")` | 약 14초 |
| 331 | `text = "\n".join(log) + "\n"` | 줄을 합쳐 한 글로 |
| 332 | `LOG_PATH.write_text(text, encoding="utf-8")` | `outputs/run_log.txt`에 저장(덮어쓰기) |
| 333 | `print(text)` | 화면에도 보여 줘요 |
| 336 | `if __name__ == "__main__":` | 직접 실행할 때만 |
| 337 | `main()` | 전체를 실행해요. import할 때는 실행되지 않아요 |

---

## 10. 줄별 해설: `notebooks/backprop_derivation.ipynb`

위치는 `셀 N`(마크다운 셀을 포함한 전체 셀 기준 1부터)과 셀 ID, 셀 내부 원본 줄 번호(1부터)예요. 실행 번호 `In [n]`과는 달라요. import 줄과 주석 줄, 독스트링은 제외했어요. 마크다운 셀(1, 3~6, 10, 12, 14, 16)은 수식 유도와 손계산 표라서 내용은 [개념 편 4-1절](basic_knowledge.md#4-1-역전파-손계산-6개-기울기를-shape과-함께-구하기-가장-중요한-부분)에서 설명했어요.

### 셀 2 · `bp-setup` · 준비

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 9 | `PROJECT_ROOT = Path.cwd().parent` | 노트북은 notebooks/에서 실행되므로 한 단계 위가 A2-1이에요 |
| 10 | `sys.path.insert(0, str(PROJECT_ROOT))` | `src` 패키지를 import할 수 있게 해요 |
| 15 | `np.random.seed(42)            # 원문 지정 시드` | 시드 고정. 이 노트북은 난수를 쓰지 않지만 원문 규칙대로 둬요 |
| 16 | `use_korean_font()` | 한글 글꼴 |
| 17 | `OUTPUT_DIR = PROJECT_ROOT / "outputs"` | 그림 저장 폴더 |
| 18 | `print("프로젝트 루트:", PROJECT_ROOT.name, "\| NumPy", np.__version__)` | 실행 위치가 맞는지 확인용. "A2-1 \| NumPy 2.5.5" |

### 셀 7 · `bp-functions` · 순전파·역전파 함수

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `def sigmoid(z):` | Sigmoid 함수예요 |
| 3 | `return 1 / (1 + np.exp(-z))` | 배열이면 원소마다 계산돼요. σ(0.1) = 0.524979 |
| 6 | `def bce_loss(y_pred, y_true):` | BCE 손실 함수예요 |
| 8 | `return -(y_true * np.log(y_pred) + (1 - y_true) * np.log(1 - y_pred))` | y = 1이면 둘째 항이 0이라 −log ŷ만 남아요 |
| 11 | `def forward(x, w1, b1, w2, b2, y_true):` | 순전파 함수예요 |
| 16 | `z1 = w1 @ x + b1          # (2,2) @ (2,) + (2,) → (2,)` | W1의 행이 은닉 뉴런이라 행렬 곱 결과 [0.1, 0.3] |
| 17 | `a1 = sigmoid(z1)          # (2,)` | [0.524979, 0.574443] |
| 18 | `z2 = w2 @ a1 + b2         # (2,) @ (2,) → 스칼라` | 1차원끼리의 `@`는 내적이라 스칼라 0.607155 |
| 19 | `y_pred = sigmoid(z2)      # 스칼라` | 0.647292 |
| 20 | `loss = bce_loss(y_pred, y_true)` | 0.434958 |
| 21 | `return {"x": x, "z1": z1, "a1": a1, "z2": z2, "y_pred": y_pred,` | 역전파에 다시 쓸 중간값을 모두 담아요(cache) |
| 22 | `"loss": loss}` | (dict 이어짐) |
| 25 | `def backward(cache, w2, y_true):` | 역전파 함수예요 |
| 27 | `y_pred, a1, x = cache["y_pred"], cache["a1"], cache["x"]` | 순전파에서 기억해 둔 값을 꺼내요 |
| 28 | `grads = {}` | 기울기를 이름으로 담을 dict |
| 30 | `grads["dL/dy_pred"] = -y_true / y_pred + (1 - y_true) / (1 - y_pred)` | ① −1/0.647292 = −1.5449 |
| 32 | `grads["dL/dz2"] = grads["dL/dy_pred"] * y_pred * (1 - y_pred)` | ② 연쇄 법칙 그대로. 결과 −0.3527 = ŷ − y |
| 34 | `grads["dL/dW2"] = grads["dL/dz2"] * a1` | ③ 스칼라 × `(2,)` = [−0.1852, −0.2026] |
| 35 | `grads["dL/db2"] = grads["dL/dz2"]` | ∂z2/∂b2 = 1이라 그대로예요 |
| 37 | `grads["dL/da1"] = grads["dL/dz2"] * w2` | ④ [−0.1764, −0.2116] |
| 39 | `grads["dL/dz1"] = grads["dL/da1"] * a1 * (1 - a1)` | ⑤ `*`는 원소별 곱. [−0.0440, −0.0517] |
| 40 | `grads["dL/db1"] = grads["dL/dz1"]` | ∂z1/∂b1 = 1(원소별) |
| 42 | `grads["dL/dW1"] = np.outer(grads["dL/dz1"], x)` | ⑥ 바깥곱 `(2,) ⊗ (2,)` → `(2, 2)`. (i, j) 칸 = ∂L/∂z1ᵢ × xⱼ |
| 43 | `return grads` | 기울기 8개 dict |
| 46 | `def describe(name, value):` | 이름·shape·값을 한 줄로 보여 주는 함수예요 |
| 48 | `array = np.asarray(value)` | 스칼라도 0차원 배열로 바꿔 shape을 볼 수 있게 해요 |
| 49 | `shape = "scalar" if array.ndim == 0 else str(array.shape)` | 0차원이면 'scalar', 아니면 "(2,)" 같은 글자 |
| 51 | `print(f"{name:<11} {shape:<7} = {(np.round(array, 4) + 0.0).tolist()}")` | 4자리 반올림. `+ 0.0`은 −0.0(음의 0)을 0.0으로 바꿔 보기 좋게 해요 |

**확인 질문 C6** — 42줄을 `grads["dL/dz1"] * x`로 바꾸면 shape과 값은 어떻게 될까요?

<details>
<summary><b>▶ 정답 보기</b></summary>

`(2,) * (2,)`는 원소별 곱이라 shape **`(2,)`**의 [−0.0440 × 1, −0.0517 × 0] = [−0.0440, 0]이 돼요. W1은 `(2, 2)`인데 기울기가 `(2,)`라 **shape이 맞지 않고**, (i, j) 칸마다 ∂L/∂z1ᵢ × xⱼ가 필요하다는 의미도 잃어요. "기울기는 그 값과 shape이 같다"는 규칙으로 바로 잡아낼 수 있어요.

</details>

### 셀 8 · `bp-forward-run` · 순전파 실행

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `X = np.array([1.0, 0.0])` | 원문 고정 입력 `(2,)` |
| 2 | `W1 = np.array([[0.1, 0.2],` | 원문 W1 `(2, 2)` 첫 행 |
| 3 | `[0.3, 0.4]])` | (목록 이어짐) 둘째 행 |
| 4 | `B1 = np.array([0.0, 0.0])` | b1 `(2,)` |
| 5 | `W2 = np.array([0.5, 0.6])` | W2 `(2,)` |
| 6 | `B2 = 0.0` | b2 스칼라 |
| 7 | `Y_TRUE = 1.0      # 원문에 값이 비어 있어 결과 예시와 같은 1로 가정` | 정답 가정 |
| 9 | `cache = forward(X, W1, B1, W2, B2, Y_TRUE)` | 순전파 실행 |
| 10 | `print("순전파 (y_true = 1)")` | 제목 출력 |
| 11 | `for name in ["x", "z1", "a1", "z2", "y_pred", "loss"]:` | 원문이 요구한 중간값을 순서대로 |
| 12 | `describe(name, cache[name])` | shape과 함께 출력해요 |

### 셀 9 · `bp-backward-run` · 역전파 실행

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `grads = backward(cache, W2, Y_TRUE)` | 셀 8의 cache로 역전파 |
| 2 | `print("역전파 (y_true = 1, BCE)")` | 제목 출력 |
| 3 | `for name, value in grads.items():` | 기울기 8개를 |
| 4 | `describe(name, value)` | shape과 함께 출력해요 |

### 셀 11 · `bp-compare` · 손계산과 NumPy 비교

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `HAND_CALCULATION = {      # 3·4절 손계산 표의 값(소수 4자리)` | 손계산 결과를 그대로 옮겨 적은 dict예요 |
| 2 | `"z1": [0.1000, 0.3000],` | (dict 이어짐) |
| 3 | `"a1": [0.5250, 0.5744],` | (dict 이어짐) |
| 4 | `"z2": 0.6072,` | (dict 이어짐) |
| 5 | `"y_pred": 0.6473,` | (dict 이어짐) |
| 6 | `"loss": 0.4350,` | (dict 이어짐) |
| 7 | `"dL/dy_pred": -1.5449,` | (dict 이어짐) |
| 8 | `"dL/dz2": -0.3527,` | (dict 이어짐) 체크포인트 |
| 9 | `"dL/dW2": [-0.1852, -0.2026],` | (dict 이어짐) |
| 10 | `"dL/da1": [-0.1764, -0.2116],` | (dict 이어짐) |
| 11 | `"dL/dz1": [-0.0440, -0.0517],` | (dict 이어짐) 체크포인트. 원문 예시의 −0.0513이 아니에요 |
| 12 | `"dL/dW1": [[-0.0440, 0.0000], [-0.0517, 0.0000]],` | (dict 이어짐) |
| 14 | `computed = {**cache, **grads}` | 순전파·역전파 결과 dict 두 개를 하나로 합쳐요 |
| 15 | `all_match = True` | 하나라도 다르면 False로 바꿀 깃발 |
| 16 | `for name, hand_value in HAND_CALCULATION.items():` | 11개 항목마다 |
| 17 | `numpy_value = np.asarray(computed[name])` | NumPy 값 |
| 18 | `rounded = np.round(numpy_value, 4) + 0.0` | 4자리 반올림(음의 0 제거) |
| 19 | `match = np.array_equal(rounded, np.asarray(hand_value))` | shape과 모든 값이 같으면 True |
| 20 | `gap = np.max(np.abs(numpy_value - np.asarray(hand_value)))` | 반올림 전 실제 차이. 최대 4.6e-05로 반올림 한계 5e-05 안이에요 |
| 21 | `all_match = all_match and match` | 깃발 갱신 |
| 22 | `print(f"{name:<11} 손계산 {hand_value} \| NumPy {rounded.tolist()} \| "` | 비교 결과 한 줄 |
| 23 | `f"차이 최대 {gap:.1e} \| {'일치' if match else '불일치'}")` | (위 줄에 이어짐) |
| 24 | `print(f"[검증] 손계산 {len(HAND_CALCULATION)}개 항목 vs NumPy 소수 4자리: "` | 실행 기록에 옮겨질 검증 줄 |
| 25 | `f"{'모두 일치' if all_match else '불일치 있음'}")` | (위 줄에 이어짐) "모두 일치" |

### 셀 13 · `bp-gradcheck` · 수치 미분으로 한 번 더 확인

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `def loss_given_w1(w1_flat):` | W1만 바꿔 손실을 내는 함수예요 |
| 3 | `return forward(X, w1_flat.reshape(2, 2), B1, W2, B2, Y_TRUE)["loss"]` | `(4,)`로 편 W1을 `(2, 2)`로 되돌려 순전파 |
| 6 | `def loss_given_w2(w2):` | W2만 바꿔 손실을 내는 함수예요 |
| 8 | `return forward(X, W1, B1, w2, B2, Y_TRUE)["loss"]` | 나머지는 고정 |
| 11 | `def relative_error(analytic, numeric):` | 상대 오차 함수예요 |
| 13 | `denominator = np.linalg.norm(analytic) + np.linalg.norm(numeric)` | 두 크기의 합을 분모로 |
| 14 | `if denominator == 0:` | 둘 다 0이면 |
| 15 | `return 0.0` | 0으로 나누지 않고 0을 돌려줘요 |
| 16 | `return np.linalg.norm(analytic - numeric) / denominator` | 차이의 크기 ÷ 분모 |
| 19 | `numeric_w1 = numerical_gradient(loss_given_w1, W1.ravel()).reshape(2, 2)` | `src/calculus.py`의 중심차분으로 4칸 각각 미분 → `(2, 2)` |
| 20 | `numeric_w2 = numerical_gradient(loss_given_w2, W2)` | W2 두 칸 미분 |
| 21 | `for name, analytic, numeric in [("dL/dW1", grads["dL/dW1"], numeric_w1),` | 두 비교를 차례로 |
| 22 | `("dL/dW2", grads["dL/dW2"], numeric_w2)]:` | (목록 이어짐) |
| 23 | `print(f"{name}: 역전파 {np.round(analytic, 6).tolist()}")` | 역전파 값 6자리 |
| 24 | `print(f"{'':7} 수치    {np.round(numeric, 6).tolist()}")` | 수치 값 6자리. `{'':7}`은 7칸 공백 |
| 25 | `print(f"[검증] {name} 역전파 vs 중심차분 상대 오차 = "` | 검증 줄 |
| 26 | `f"{relative_error(analytic, numeric):.2e}")` | (위 줄에 이어짐) W1 8.49e-11, W2 5.95e-12 |

### 셀 15 · `bp-y0` · 정답이 0인 경우

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `cache_zero = forward(X, W1, B1, W2, B2, 0.0)` | 같은 가중치로 y = 0 순전파 |
| 2 | `grads_zero = backward(cache_zero, W2, 0.0)` | 역전파 |
| 3 | `print(f"y_true = 0 → 손실 {cache_zero['loss']:.4f} "` | 손실 1.0421 |
| 4 | `f"(y_true = 1일 때 {cache['loss']:.4f})")` | (위 줄에 이어짐) 0.4350과 비교 |
| 5 | `for name in ["dL/dy_pred", "dL/dz2", "dL/dW2", "dL/da1", "dL/dz1",` | 원문 6개 기울기 |
| 6 | `"dL/dW1"]:` | (목록 이어짐) |
| 7 | `describe(name, grads_zero[name])` | 모두 양수로 바뀌어요. ∂L/∂z2 = +0.6473 |

---

## 11. 줄별 해설: `notebooks/probability_loss.ipynb`

위치는 `셀 N`(마크다운 셀을 포함한 전체 셀 기준 1부터)과 셀 ID, 셀 내부 원본 줄 번호(1부터)예요. 실행 번호 `In [n]`과는 달라요. import 줄과 주석 줄, 독스트링은 제외했어요. 마크다운 셀(1, 3, 5, 7, 9, 11, 13)의 MLE 유도는 [개념 편 4-3절](basic_knowledge.md#4-3-손실-함수는-왜-그-모양일까-msecross-entropy와-mle)에서 설명했어요.

### 셀 2 · `pl-setup` · 준비

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 9 | `PROJECT_ROOT = Path.cwd().parent` | A2-1 폴더 |
| 10 | `sys.path.insert(0, str(PROJECT_ROOT))` | `src` import 준비 |
| 14 | `np.random.seed(42)            # 원문 지정 시드` | 아래 소프트맥스 난수, 회귀 잡음, 동전이 이 시드를 따라요 |
| 15 | `use_korean_font()` | 한글 글꼴 |
| 16 | `OUTPUT_DIR = PROJECT_ROOT / "outputs"` | 그림 폴더 |
| 17 | `print("프로젝트 루트:", PROJECT_ROOT.name, "\| NumPy", np.__version__)` | 실행 위치 확인 |

### 셀 4 · `pl-normal` · 정규분포 PDF

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `def normal_pdf(x, mean, variance):` | 정규 PDF 함수예요. 둘째 모수는 **분산** |
| 3 | `coefficient = 1 / np.sqrt(2 * np.pi * variance)` | 1/√(2πσ²). N(0, 1)이면 0.3989 |
| 4 | `return coefficient * np.exp(-(x - mean) ** 2 / (2 * variance))` | 종 모양 부분. x가 배열이면 원소마다 |
| 7 | `NORMAL_PARAMS = [(0.0, 1.0), (2.0, 0.5)]   # (평균, 분산)` | 원문 두 분포 |
| 8 | `xs = np.linspace(-4, 6, 2001)` | x축 2001개 점 |
| 9 | `step = xs[1] - xs[0]` | 점 간격 0.005 |
| 11 | `fig, ax = plt.subplots(figsize=(8, 4.5))` | 한 그림에 두 곡선(원문 요구) |
| 12 | `for mean, variance in NORMAL_PARAMS:` | 두 분포마다 |
| 13 | `density = normal_pdf(xs, mean, variance)` | `(2001,)` 밀도 |
| 15 | `area = np.sum((density[1:] + density[:-1]) / 2) * step` | 이웃한 두 높이의 평균 × 간격 = 사다리꼴 넓이의 합 ≈ 적분 |
| 16 | `ax.plot(xs, density, label=f"N({mean:g}, σ²={variance:g}), "` | 곡선과 범례(σ² 표시) |
| 17 | `f"σ={np.sqrt(variance):.4f}")` | (위 줄에 이어짐) σ도 함께 표시. 0.7071 |
| 18 | `ax.axvline(mean, linestyle=":", color="gray")` | 평균 위치 세로선 |
| 19 | `print(f"N({mean:g}, {variance:g}): 최댓값 {density.max():.4f} "` | 최댓값 출력 |
| 20 | `f"(x={xs[np.argmax(density)]:.2f}), 곡선 아래 넓이 {area:.6f}")` | (위 줄에 이어짐) 0.999968, 1.000000 |
| 21 | `ax.set_xlabel("x")` | x축 이름 |
| 22 | `ax.set_ylabel("확률밀도 p(x)")` | y축 이름 |
| 23 | `ax.set_title("정규분포 PDF 비교: 분산이 작을수록 좁고 높다")` | 제목 |
| 24 | `ax.grid(alpha=0.3)` | 눈금선 |
| 25 | `ax.legend()` | 범례 |
| 26 | `save_figure(fig, OUTPUT_DIR / "normal_pdf.png")` | 저장 |
| 27 | `plt.show()` | 노트북에 표시 |

### 셀 6 · `pl-bernoulli` · 베르누이 PMF

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `def bernoulli_pmf(y, p):` | 베르누이 PMF 함수예요 |
| 3 | `return p ** y * (1 - p) ** (1 - y)` | y = 1이면 p, y = 0이면 1 − p. 배열도 원소별로 계산돼요 |
| 6 | `BERNOULLI_PS = [0.3, 0.7]` | 원문 두 분포 |
| 7 | `outcomes = np.array([0, 1])` | 가능한 결과 두 개 |
| 8 | `bar_width = 0.35` | 막대 폭 |
| 10 | `fig, ax = plt.subplots(figsize=(7, 4.5))` | 한 그림에 두 분포(원문 요구) |
| 11 | `for offset, p in zip([-bar_width / 2, bar_width / 2], BERNOULLI_PS):` | 두 분포의 막대를 좌우로 조금씩 비켜 놓아요 |
| 12 | `probabilities = bernoulli_pmf(outcomes, p)` | [P(0), P(1)] |
| 13 | `bars = ax.bar(outcomes + offset, probabilities, width=bar_width,` | 막대그래프 |
| 14 | `label=f"B({p})")` | (인자 이어짐) 범례 |
| 15 | `ax.bar_label(bars, fmt="%.1f")` | 막대 위에 확률 값 |
| 16 | `print(f"B({p}): P(0)={probabilities[0]:.1f}, P(1)={probabilities[1]:.1f}"` | 확률 출력 |
| 17 | `f", 합 {probabilities.sum():.1f}")` | (위 줄에 이어짐) 합 1.0 |
| 18 | `ax.set_xticks(outcomes, ["y = 0", "y = 1"])` | x 눈금 글자 |
| 19 | `ax.set_ylabel("확률 P(y)")` | y축 이름 |
| 20 | `ax.set_ylim(0, 1)` | 확률 범위 |
| 21 | `ax.set_title("베르누이 PMF 비교: B(0.3)과 B(0.7)은 서로 거울상")` | 제목 |
| 22 | `ax.legend()` | 범례 |
| 23 | `save_figure(fig, OUTPUT_DIR / "bernoulli_pmf.png")` | 저장 |
| 24 | `plt.show()` | 표시 |

### 셀 8 · `pl-softmax` · 소프트맥스

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `SOFTMAX_TOLERANCE = 1e-6        # 원문 기준: \|합 − 1\| ≤ 1e-6` | 원문 합격선 |
| 4 | `def softmax(scores):` | 소프트맥스 함수예요 |
| 13 | `shifted = scores - np.max(scores)` | 최댓값을 빼서 가장 큰 값이 0이 되게 해요. overflow 방지 |
| 14 | `exponentials = np.exp(shifted)` | 모두 0 초과 1 이하 |
| 15 | `return exponentials / np.sum(exponentials)` | 합으로 나눠 합 1 |
| 18 | `test_vectors = {` | 시험 벡터 다섯 개 |
| 19 | `"작은 점수 [2, 1, 0.1]": np.array([2.0, 1.0, 0.1]),` | 일반적인 경우 |
| 20 | `"같은 점수 [5, 5, 5, 5]": np.array([5.0, 5.0, 5.0, 5.0]),` | 모두 같으면 균등 0.25 |
| 21 | `"큰 점수 [1000, 1001, 1002]": np.array([1000.0, 1001.0, 1002.0]),` | overflow 시험 |
| 22 | `"음수 [-3, -1, -2]": np.array([-3.0, -1.0, -2.0]),` | 음수도 확률이 되는지 |
| 23 | `"난수 10개 (seed 42)": np.random.randn(10) * 5,` | 무작위 벡터 |
| 25 | `worst_gap = 0.0` | 최악 오차 기록 |
| 26 | `for name, scores in test_vectors.items():` | 벡터마다 |
| 27 | `probabilities = softmax(scores)` | 확률 벡터 |
| 28 | `gap = abs(probabilities.sum() - 1.0)` | 합과 1의 차이 |
| 29 | `worst_gap = max(worst_gap, gap)` | 최댓값 갱신 |
| 30 | `print(f"{name:<26} → {np.round(probabilities, 4).tolist()}")` | 결과 출력 |
| 31 | `print(f"{'':26}   합 = {probabilities.sum():.12f}, \|합−1\| = {gap:.1e}")` | 합을 12자리로 |
| 32 | `print(f"[검증] softmax 5개 벡터의 \|합−1\| 최댓값 = {worst_gap:.1e} "` | 검증 줄 |
| 33 | `f"→ {'통과' if worst_gap <= SOFTMAX_TOLERANCE else '실패'} (1e-6 이내)")` | (위 줄에 이어짐) 1.1e-16 → 통과 |
| 35 | `with np.errstate(over="ignore", invalid="ignore"):` | 일부러 실패를 보여 주는 계산이라 경고만 꺼요 |
| 36 | `naive = np.exp(test_vectors["큰 점수 [1000, 1001, 1002]"])` | e¹⁰⁰⁰ → inf |
| 37 | `naive = naive / naive.sum()` | inf / inf = nan |
| 38 | `print("최댓값을 빼지 않은 계산:", naive.tolist(), "← overflow로 nan")` | [nan, nan, nan] |

### 셀 10 · `pl-mse` · MSE = 정규분포 MLE 수치 확인

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `NOISE_STD = 0.5` | 잡음 표준편차 σ |
| 2 | `SAMPLE_COUNT = 50` | 데이터 50개 |
| 3 | `x_data = np.linspace(-2, 2, SAMPLE_COUNT)` | 입력 `(50,)` |
| 4 | `y_data = 2.0 * x_data + 1.0 + np.random.randn(SAMPLE_COUNT) * NOISE_STD` | y = 2x + 1 + 정규 잡음. MSE의 가정 그대로 만든 설명용 데이터예요 |
| 6 | `candidate_slopes = np.linspace(0.0, 4.0, 4001)    # 간격 0.001` | 기울기 후보 `(4001,)` |
| 8 | `predictions = candidate_slopes[:, None] * x_data + 1.0` | `(4001, 1) * (50,)` → `(4001, 50)`. 행 = 후보, 열 = 데이터 |
| 9 | `residuals = y_data - predictions` | `(50,)`가 각 행에 브로드캐스팅되어 `(4001, 50)` 오차 |
| 10 | `mse = np.mean(residuals ** 2, axis=1)                          # (4001,)` | `axis=1`(데이터 축)을 평균 내 후보마다 MSE 하나 |
| 11 | `gaussian_nll = -np.sum(np.log(normal_pdf(y_data, predictions,` | 셀 4의 PDF로 각 데이터의 확률을 구해 로그 합에 −를 붙여요 |
| 12 | `NOISE_STD ** 2)), axis=1)` | (인자 이어짐) 분산 0.25, 후보마다 NLL `(4001,)` |
| 14 | `best_by_mse = candidate_slopes[np.argmin(mse)]` | MSE 최소 기울기 2.099 |
| 15 | `best_by_nll = candidate_slopes[np.argmin(gaussian_nll)]` | NLL 최소 기울기 2.099 |
| 16 | `constant = SAMPLE_COUNT * np.log(np.sqrt(2 * np.pi * NOISE_STD ** 2))` | 유도식의 상수항 n·log√(2πσ²) |
| 17 | `relation_gap = np.max(np.abs(` | 관계식 NLL = n/(2σ²)·MSE + 상수와의 |
| 18 | `gaussian_nll - (SAMPLE_COUNT / (2 * NOISE_STD ** 2) * mse + constant)))` | (위 줄에 이어짐) 최대 차이 2.3e-13 |
| 19 | `print(f"MSE가 최소인 기울기 w = {best_by_mse:.3f}, "` | 출력 |
| 20 | `f"정규분포 NLL이 최소인 w = {best_by_nll:.3f}")` | (위 줄에 이어짐) |
| 21 | `print(f"NLL = n/(2σ²)·MSE + 상수 관계식과의 최대 차이 = {relation_gap:.1e}")` | 유도식 자체의 수치 확인 |
| 22 | `print(f"[검증] MSE 최소 위치 = 정규분포 NLL 최소 위치: "` | 검증 줄 |
| 23 | `f"{'같음' if best_by_mse == best_by_nll else '다름'} (w={best_by_mse:.3f})")` | (위 줄에 이어짐) |
| 25 | `fig, ax_mse = plt.subplots(figsize=(8, 4.5))` | 그림 |
| 26 | `ax_nll = ax_mse.twinx()` | 같은 x축에 오른쪽 y축을 하나 더 만들어요. 두 값의 크기가 달라서요 |
| 27 | `ax_mse.plot(candidate_slopes, mse, color="tab:blue", label="MSE (왼쪽 축)")` | MSE 곡선 |
| 28 | `ax_nll.plot(candidate_slopes, gaussian_nll, color="tab:red", linestyle="--",` | NLL 곡선(점선) |
| 29 | `label="정규분포 NLL (오른쪽 축)")` | (인자 이어짐) |
| 30 | `ax_mse.axvline(best_by_mse, color="gray", linestyle=":")` | 최소 위치 |
| 31 | `ax_mse.set_xlabel("기울기 후보 w (절편 1 고정)")` | x축 이름 |
| 32 | `ax_mse.set_ylabel("MSE")` | 왼쪽 축 이름 |
| 33 | `ax_nll.set_ylabel("음의 로그우도")` | 오른쪽 축 이름 |
| 34 | `ax_mse.set_title(f"두 곡선의 최소 위치가 같다: w = {best_by_mse:.3f}")` | 제목 |
| 35 | `lines = ax_mse.get_lines()[:1] + ax_nll.get_lines()` | 두 축의 선을 모아 범례 하나로 만들려고요(첫 축의 세로선 제외) |
| 36 | `ax_mse.legend(lines, [line.get_label() for line in lines], loc="upper center")` | 범례 |
| 37 | `save_figure(fig, OUTPUT_DIR / "mse_vs_gaussian_nll.png")` | 저장 |
| 38 | `plt.show()` | 표시 |

### 셀 12 · `pl-ce` · Cross-Entropy = 베르누이/카테고리 MLE 수치 확인

| 셀 내부 줄 | 해당 코드 | 쉬운 설명 |
| --- | --- | --- |
| 1 | `def binary_cross_entropy(y_true, y_pred):` | 평균 BCE 함수예요 |
| 3 | `return -np.mean(y_true * np.log(y_pred)` | 샘플별 y log ŷ에 |
| 4 | `+ (1 - y_true) * np.log(1 - y_pred))` | (위 줄에 이어짐) (1 − y) log(1 − ŷ)를 더해 평균 내고 − |
| 7 | `def categorical_cross_entropy(one_hot, probabilities):` | 다중 분류 CE 함수예요 |
| 9 | `return -np.mean(np.sum(one_hot * np.log(probabilities), axis=1))` | `(n, K)`에서 클래스 축(axis=1)을 더하면 정답 클래스 항만 남아요. 샘플 평균에 − |
| 13 | `labels = np.array([1, 0, 1, 1, 0])` | (1) 정답 5개 |
| 14 | `predicted = np.array([0.9, 0.2, 0.7, 0.6, 0.1])` | 예측 확률 5개 |
| 15 | `likelihood = np.prod(bernoulli_pmf(labels, predicted))` | 셀 6의 PMF로 샘플별 확률을 곱한 우도 0.272160 |
| 16 | `bce_sum = binary_cross_entropy(labels, predicted) * labels.size` | 평균 BCE × n = BCE 합 |
| 17 | `print(f"우도(곱) = {likelihood:.6f}, −log(우도) = {-np.log(likelihood):.6f}, "` | 출력 |
| 18 | `f"BCE × n = {bce_sum:.6f}")` | (위 줄에 이어짐) 둘 다 1.301365 |
| 19 | `print(f"[검증] BCE 합 = 베르누이 음의 로그우도: 차이 "` | 검증 줄 |
| 20 | `f"{abs(bce_sum + np.log(likelihood)):.1e}")` | (위 줄에 이어짐) 2.2e-16 |
| 23 | `coin = (np.random.rand(30) < 0.7).astype(float)` | (2) 앞면 확률 0.7 동전 30번. True/False를 1.0/0.0으로 |
| 24 | `candidate_ps = np.linspace(0.01, 0.99, 981)            # 간격 0.001` | 후보 p. 0과 1은 log 0이 되어 제외해요 |
| 26 | `bce_by_p = -np.mean(coin * np.log(candidate_ps[:, None])` | `(30,)`과 `(981, 1)`이 브로드캐스팅되어 `(981, 30)` |
| 27 | `+ (1 - coin) * np.log(1 - candidate_ps[:, None]),` | (위 줄에 이어짐) |
| 28 | `axis=1)` | (인자 이어짐) 동전 축을 평균 → 후보마다 BCE `(981,)` |
| 29 | `best_p = candidate_ps[np.argmin(bce_by_p)]` | BCE 최소 p 0.767 |
| 30 | `print(f"동전 30번 중 앞면 {int(coin.sum())}번 → 표본 비율 {coin.mean():.3f}, "` | 앞면 23번, 비율 0.767 |
| 31 | `f"BCE 최소 p = {best_p:.3f}")` | (위 줄에 이어짐) |
| 32 | `print(f"[검증] BCE 최소 위치 = 베르누이 MLE(표본 비율): 차이 "` | 검증 줄 |
| 33 | `f"{abs(best_p - coin.mean()):.3f} (후보 간격 0.001)")` | (위 줄에 이어짐) 0.000 |
| 36 | `scores = np.array([[2.0, 1.0, 0.1],` | (3) 샘플 2개 × 클래스 3개 점수 |
| 37 | `[0.5, 2.5, 0.3]])` | (목록 이어짐) |
| 38 | `probabilities = np.array([softmax(row) for row in scores])   # (2, 3)` | 행마다 소프트맥스(셀 8의 함수는 1차원용이라 행별로 불러요) |
| 39 | `one_hot = np.array([[1, 0, 0],` | 첫 샘플 정답 0번 |
| 40 | `[0, 0, 1]])                               # 정답 0번, 2번` | 둘째 샘플 정답 2번 |
| 41 | `correct = probabilities[np.arange(2), one_hot.argmax(axis=1)]` | 행 [0, 1], 열 [0, 2]를 짝지어 정답 확률 두 개를 뽑아요(팬시 인덱싱) |
| 42 | `print("소프트맥스 확률:", np.round(probabilities, 4).tolist())` | 출력 |
| 43 | `print(f"정답 클래스 확률 {np.round(correct, 4).tolist()} → "` | [0.659, 0.0889] |
| 44 | `f"−log 평균 {np.mean(-np.log(correct)):.6f}, "` | (위 줄에 이어짐) 1.418540 |
| 45 | `f"CE {categorical_cross_entropy(one_hot, probabilities):.6f}")` | (위 줄에 이어짐) 1.418540, 같아요 |
| 47 | `fig, ax = plt.subplots(figsize=(8, 4.5))` | 그림 |
| 48 | `ax.plot(candidate_ps, bce_by_p)` | 후보 p 대 평균 BCE |
| 49 | `ax.axvline(coin.mean(), color="tab:red", linestyle=":",` | 표본 비율 세로선 |
| 50 | `label=f"표본 비율 {coin.mean():.3f}")` | (인자 이어짐) |
| 51 | `ax.set_xlabel("베르누이 모수 후보 p")` | x축 이름 |
| 52 | `ax.set_ylabel("평균 BCE (= 평균 음의 로그우도)")` | y축 이름 |
| 53 | `ax.set_title("동전 30번: BCE가 가장 작은 p = 앞면 비율(MLE)")` | 제목 |
| 54 | `ax.grid(alpha=0.3)` | 눈금선 |
| 55 | `ax.legend()` | 범례 |
| 56 | `save_figure(fig, OUTPUT_DIR / "bernoulli_bce_mle.png")` | 저장 |
| 57 | `plt.show()` | 표시 |

**확인 질문 C7** — 셀 10의 8줄에서 `candidate_slopes[:, None]` 대신 `candidate_slopes`를 그대로 쓰면 어떻게 될까요?

<details>
<summary><b>▶ 정답 보기</b></summary>

`(4001,) * (50,)`은 마지막 축 길이가 4001과 50으로 달라 **브로드캐스팅 오류(ValueError)**가 나요. `[:, None]`으로 `(4001, 1)`을 만들어야 '후보 4001개 × 데이터 50개' 표가 돼요. 만약 우연히 길이가 같았다면 오류 없이 원소끼리만 곱해져 **엉뚱한 결과**가 나와서 더 위험해요.

</details>

---

## 12. 실행과 확인 범위

### 다시 실행하는 법

A2-1 폴더에서 PowerShell로 실행해요.

```powershell
python -m venv .venv
```

```powershell
.venv\Scripts\python -m pip install -r requirements.txt
```

```powershell
.venv\Scripts\python scripts\run_all.py
```

`outputs/`의 PNG 14개와 `outputs/run_log.txt`가 다시 만들어지고, 두 노트북의 출력도 새로 저장돼요(약 14초).

### 원문 요구사항 확인 결과

모두 2026-11-28에 위 명령으로 **실제 실행**해 확인했어요(Python 3.15.2, NumPy 2.5.5, Matplotlib 3.11.2, Windows 10).

| 요구사항 | 구현 위치 | 실제 결과 | 판정 |
| --- | --- | --- | --- |
| 회전 R(θ) 전후를 한 Figure에 겹쳐 출력 | `plot_all_transformations()` | `linear_transformations.png` | 충족 |
| 스케일링 S(2, 0.5) 타원 출력 | 같음 | 가로 2배·세로 0.5배 타원 | 충족 |
| 전단 Sh(k) 기울어진 도형 출력 | 같음 (k = 0.8) | 기울어진 타원 | 충족 |
| det와 면적비 오차 1% 이내 | `check_area_ratio()` | 최대 4.84e-14% (det ≠ 1 행렬 포함) | 충족 |
| Power Iteration 최대 고유값 | `power_iteration()` | λ = 4.618034 (12회) | 충족 |
| eig와 비교 오차 5% 이내 | `compare_with_numpy_eig()` | 3.40e-06%, 3×3은 9.27e-07% | 충족 |
| SVD k = 10, 50, 100 복원을 한 Figure에 | `plot_svd_comparison()` | `svd_compression.png` (256×256, 아래 차이 참고) | 충족 |
| x², x = 3 수치 미분 오차 1e-4 이내 | `check_square_derivative()` | 오차 3.93e-11 | 충족 |
| x² + y² 등고선 + 여러 점 Gradient 화살표 + 수직 확인 | `plot_gradient_field()` | 36개 화살표, \|cos\| 최대 1.41e-11 | 충족 |
| 2층 신경망 순전파·역전파 수식 유도 | 역전파 노트북 셀 3·4 | 6개 도함수 단계별 유도 | 충족 |
| 고정 예제 손계산 + shape + 중간값 | 노트북 셀 5·6 | z1, a1, z2, y_pred와 6개 기울기 | 충족 (y_true = 1 가정) |
| NumPy와 소수 4자리 일치 | 노트북 셀 11 | 11개 항목 모두 일치 | 충족 |
| Vanilla GD, lr = 0.1, 100회 후 반경 0.1 이내 | `VanillaGD`, `run_optimizer()` | 거리 1.44e-09 | 충족 |
| 수렴 경로를 등고선 위 점선으로 | `plot_paths()` | `gd_vs_momentum_quadratic.png` | 충족 |
| lr = 0.5 이상에서 발산을 그래프로 확인 | `gd_learning_rate_divergence.png` | lr = 0.5는 1회 만에 수렴, lr = 1.05에서 발산 | 충족 (원문 문장 정정, 아래 참고) |
| Momentum(β = 0.9) 구현, GD와 경로 비교·겹쳐 출력 | `Momentum`, `plot_paths()` | 원형·타원형 그림 | 충족 |
| x² + 10y²에서 Momentum의 이점 확인 | `gd_vs_momentum_elliptic.png`, `elliptic_learning_rate_sweep.png` | 작은 lr·큰 lr에서 이점, lr = 0.05에서는 GD가 빠름 | 충족 (결과를 있는 그대로 기록) |
| N(0, 1), N(2, 0.5) PDF 한 Figure | 확률 노트북 셀 4 | `normal_pdf.png` | 충족 (0.5 = 분산으로 해석) |
| B(0.3), B(0.7) PMF 막대 한 Figure | 셀 6 | `bernoulli_pmf.png` | 충족 |
| 소프트맥스 합 오차 1e-6 이내 | 셀 8 | 1.1e-16 | 충족 |
| MSE = 정규분포 MLE 유도 | 셀 9·10 | 유도 + 수치 확인(w = 2.099) | 충족 |
| CE = 베르누이/카테고리 MLE 유도 | 셀 11·12 | 유도 + 수치 확인 | 충족 |
| PyTorch·TF·JAX·scikit-learn 미사용, eig는 검증만 | 전체 | 검색으로 확인. eig는 `linear_algebra.py` 296줄 한 곳 | 충족 |
| 모든 클래스·함수에 Docstring, 수식 명시 | `src/`, 노트북 | 확인 | 충족 |
| `requirements.txt`에 라이브러리와 버전 | `requirements.txt` | 확인한 버전 함께 기록 | 충족 |
| `np.random.seed(42)`, `outputs/`에 PNG | `main()`, 노트북 셀 2 | PNG 14개 | 충족 |
| 노트북 새 커널 전체 실행 | `run_notebooks()` | 반환 코드 0, 오류·stderr 0건 | 충족 |
| README.md (개요, 실행 방법, 주요 결과 요약) | [README.md](../README.md) | 빠른 시작, 사용법, 주요 결과 표, 원문과 다르게 처리한 점 | 충족 |

### 원문과 다르게 처리한 점

| 원문 | 이 저장소 | 이유 |
| --- | --- | --- |
| `y_true =` (값 비어 있음) | 1로 가정, 0인 경우도 계산 | 원문 결과 예시가 y_true = 1로 계산함 |
| 64×64 이하 이미지 권장 | 256×256 | 64×64는 k = 100이 불가능하고, 128×128은 k = 100에서 압축이 안 됨 |
| "lr = 0.5 이상에서 발산" | lr = 0.5·0.9·1.0·1.05를 모두 실험 | x² + y²에서 발산은 lr > 1부터 일어남 |
| 결과 예시 ∂L/∂z1 = [−0.0440, −0.0513] | [−0.0440, −0.0517] | 계산 오류. NumPy·수치 미분 모두 −0.0517 |
| 결과 예시 "GD (0.08, 0.08), Momentum (0.02, 0.02)" | GD 1.02e-09, Momentum −1.43e-02 | 실제 계산값(5 × 0.8¹⁰⁰ ≈ 1e-09) |
| N(2, 0.5) | 분산 0.5 (σ ≈ 0.7071) | N(μ, σ²) 표준 표기. 범례에 σ²와 σ를 함께 적음 |

### 확인하지 못한 것

- 원문이 허용한 Seaborn은 쓰지 않았어요(필요 없어서). 사용 여부는 평가 대상이 아니에요.
- GitHub 저장소에는 올렸지만, 코디세이에 URL을 제출하는 일은 학습자가 직접 해야 해요.
- 그림은 PNG 파일을 직접 열어 깨짐·겹침을 확인했지만, Jupyter 화면에서 노트북을 열어 보는 확인은 하지 않았어요(nbconvert 실행으로 출력은 저장돼 있어요).
