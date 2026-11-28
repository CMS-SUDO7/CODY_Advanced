# A2-1 AI 학습의 수학: 선형대수·미적분·역전파·최적화·확률을 NumPy로 직접 계산하기

신경망 학습에 쓰이는 수학을 자동 미분 라이브러리 없이 NumPy로 직접 계산하고 Matplotlib으로 그린 프로젝트입니다. 다룬 내용은 행렬 변환과 행렬식, Power Iteration, SVD 이미지 압축, 중심차분 미분, 2층 신경망 역전파 손계산, 경사하강법과 Momentum, 손실 함수와 최대우도추정(MLE)입니다.

## 빠른 시작

Windows PowerShell 기준이며 명령은 `A2-1` 폴더에서 실행합니다. Python 3.8 이상이 필요합니다(3.15.2에서 확인). 실험 데이터는 코드가 직접 만들고, 이미지는 Matplotlib에 들어 있는 공개 사진을 쓰므로 따로 내려받을 것이 없습니다.

1. 가상환경을 만들고 라이브러리를 설치합니다.

```powershell
python -m venv .venv
```

```powershell
.venv\Scripts\python -m pip install -r requirements.txt
```

2. 모든 실험과 두 노트북을 처음부터 끝까지 실행합니다(약 14초).

```powershell
.venv\Scripts\python scripts\run_all.py
```

성공하면 `outputs/`에 PNG 14개와 [outputs/run_log.txt](outputs/run_log.txt)가 생기고, 두 노트북에 실행 결과가 저장됩니다. 실행 기록의 모든 판정 줄에 `통과`, `모두 일치`, `같음`이 찍히고 노트북 두 개 모두 `반환 코드 0, 오류·stderr 0건`이면 정상입니다. 노트북은 `.venv\Scripts\jupyter notebook`으로 열어 `Run All`로 실행해도 됩니다.

## 사용법

모듈은 노트북이나 Python에서 바로 가져다 쓸 수 있습니다. `A2-1` 폴더에서 실행합니다.

```python
import numpy as np
from src import linear_algebra, calculus, optimizer

np.random.seed(42)
result = linear_algebra.power_iteration(np.array([[4.0, 1.0], [1.0, 3.0]]))
print(result["eigenvalue"], result["iterations"])

print(calculus.numerical_derivative(calculus.square, 3.0))

path = optimizer.run_optimizer(optimizer.Momentum(0.1, beta=0.9),
                               optimizer.quadratic_grad, (5.0, 5.0), 100)
print(path.shape, path[-1])
```

```text
4.618033831620646 12
6.000000000039306
(101, 2) [-0.01425706 -0.01425706]
```

실험 조건(회전 각도, 학습률 목록, SVD의 k 등)은 [scripts/run_all.py](scripts/run_all.py) 위쪽 상수에 모여 있어서 값을 바꿔 다시 실행하면 그림과 기록이 새로 만들어집니다.

## 파일 구성

| 경로 | 역할 |
| --- | --- |
| [src/linear_algebra.py](src/linear_algebra.py) | 회전·스케일링·전단 시각화, 행렬식과 면적비 검사, Power Iteration, SVD 압축·복원 |
| [src/calculus.py](src/calculus.py) | 중심차분 수치 미분·Gradient, 등고선 위 Gradient 화살표 |
| [src/optimizer.py](src/optimizer.py) | `VanillaGD`, `Momentum` 클래스, 수렴 경로 실행·시각화 |
| [src/plot_utils.py](src/plot_utils.py) | 한글 글꼴, 로그 눈금 글자, PNG 저장 |
| [notebooks/backprop_derivation.ipynb](notebooks/backprop_derivation.ipynb) | 2층 신경망 순전파·역전파 유도, 고정 예제 손계산, NumPy·수치 미분 검증 |
| [notebooks/probability_loss.ipynb](notebooks/probability_loss.ipynb) | 정규·베르누이 분포, 소프트맥스, MSE·Cross-Entropy와 MLE 유도·검증 |
| [scripts/run_all.py](scripts/run_all.py) | 전체 실험·노트북 실행과 실행 기록 저장 |
| `outputs/` | 그림 14개와 실행 기록 |

## 주요 결과

모든 수치는 `scripts/run_all.py`로 실제 실행한 결과입니다(시드 42).

| 주제 | 원문 기준 | 결과 | 그림 |
| --- | --- | --- | --- |
| 행렬 변환과 면적 | 면적비와 det 오차 1% 이내 | R(45°)·S(2, 0.5)·Sh(0.8)에 det ≠ 1인 행렬 2개까지 모두 오차 1e-13% 수준 | [linear_transformations.png](outputs/linear_transformations.png), [determinant_area.png](outputs/determinant_area.png) |
| Power Iteration | `np.linalg.eig`와 오차 5% 이내 | λ = 4.618034 (12회), 오차 3.40e-06% | [power_iteration.png](outputs/power_iteration.png) |
| SVD 압축 (256×256) | k = 10, 50, 100 비교 | 저장량 7.8% / 39.1% / 78.3%, 상대 오차 0.2378 / 0.0794 / 0.0348 | [svd_compression.png](outputs/svd_compression.png) |
| 수치 미분 | x², x = 3에서 오차 1e-4 이내 | 6.0000000000, 오차 3.93e-11 | — |
| Gradient | 등고선에 수직 | 화살표 36개, 접선과의 \|cos\| 최대 1.41e-11 | [gradient_field.png](outputs/gradient_field.png) |
| 역전파 손계산 | NumPy와 소수 4자리 일치 | 11개 항목 일치, 수치 미분과 상대 오차 8.49e-11 | 노트북 |
| 경사하강법 | lr = 0.1, 100회 후 원점 반경 0.1 이내 | 원점 거리 1.44e-09 | [gd_vs_momentum_quadratic.png](outputs/gd_vs_momentum_quadratic.png) |
| 소프트맥스 | 합과 1의 차이 1e-6 이내 | 1.1e-16 | — |
| MSE·CE와 MLE | 수식 유도 | MSE와 정규분포 NLL의 최소 위치 동일(w = 2.099), BCE 합 = 베르누이 음의 로그우도 | [mse_vs_gaussian_nll.png](outputs/mse_vs_gaussian_nll.png) |

**학습률과 Momentum.** x² + y²에서 경사하강법은 매번 좌표에 (1 − 2·lr)을 곱하므로 0 < lr < 1에서만 수렴합니다. lr = 0.5는 한 번에 원점에 도착하고 lr = 1.05에서 20회 후 거리 47.57로 발산했습니다([gd_learning_rate_divergence.png](outputs/gd_learning_rate_divergence.png)). x² + 10y²에서 Momentum(β = 0.9)은 lr 0.005~0.18 전체에서 132~164회 만에 수렴했습니다. 같은 조건에서 GD는 lr = 0.09에서 44회로 가장 빨랐지만 lr ≥ 0.1에서는 수렴하지 못했습니다([elliptic_learning_rate_sweep.png](outputs/elliptic_learning_rate_sweep.png)). 즉 Momentum이 언제나 빠른 것은 아닙니다. 이점은 학습률 선택에 덜 민감하고, GD가 버티지 못하는 학습률에서도 수렴한다는 데 있습니다.

## 원문과 다르게 처리한 점

| 원문 | 처리 | 이유 |
| --- | --- | --- |
| 역전파 예제의 `y_true =` 값이 비어 있음 | 1로 가정하고 0인 경우도 계산 | 원문 결과 예시가 y_true = 1로 계산함 |
| 64×64 이하 이미지 권장 | 256×256 흑백 이미지 | 64×64는 k = 100이 불가능하고, 128×128은 k = 100에서 저장량이 원본보다 커짐 |
| "lr = 0.5 이상에서 발산" | lr = 0.5, 0.9, 1.0, 1.05를 모두 실험 | x² + y²에서 발산은 lr > 1부터 일어남 |
| 결과 예시 ∂L/∂z1 = [−0.0440, −0.0513] | [−0.0440, −0.0517] | 계산 오류. NumPy와 수치 미분 모두 −0.0517 |
| N(2, 0.5) | 평균 2, 분산 0.5 (σ ≈ 0.7071) | N(μ, σ²) 표기를 따르고 범례에 σ²와 σ를 함께 표시 |

보너스 과제(Adam, Newton Method, 정보 이론)는 구현하지 않았고, 개념만 개념 편 6장에 정리했습니다.

## 학습 자료

- [개념 편: 기초·핵심 지식](docs/basic_knowledge.md) — 개념 설명, 과제 목표 5개의 모범 답변, 확인 질문
- [코드 편: 코드 해설](docs/code_translation.md) — 처리 흐름, 줄별 해설, 원문 요구사항 충족표

## 개발 환경

Python 3.15.2, NumPy 2.5.5, Matplotlib 3.11.2, Windows 10에서 확인했습니다. 수학 계산은 모두 NumPy로 하고, `np.linalg.eig`는 Power Iteration 결과를 비교하는 검증 함수에서만 씁니다. PyTorch, TensorFlow, JAX, scikit-learn은 쓰지 않습니다.
