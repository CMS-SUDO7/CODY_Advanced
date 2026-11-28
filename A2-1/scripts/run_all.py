"""A2-1 전체 실험을 실행하고 그림과 실행 기록을 남긴다.

실행 방법 (A2-1 폴더에서)
    .venv\\Scripts\\python scripts\\run_all.py

하는 일
    1. src/ 세 모듈의 실험(선형대수·미적분·최적화)을 돌려
       outputs/*.png를 만들고 검증 수치를 모은다.
    2. 두 노트북을 nbconvert로 새 커널에서 처음부터 끝까지 실행해
       출력과 그림을 노트북에 저장한다.
    3. 모든 검증 결과를 outputs/run_log.txt에 기록한다.
"""

import json
import platform
import subprocess
import sys
import time
from datetime import datetime
from importlib.metadata import version
from pathlib import Path

import matplotlib
matplotlib.use("Agg")   # 창을 띄우지 않고 파일로만 그린다
import matplotlib.cbook as cbook  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))   # src 패키지를 찾게 한다

from src import calculus, linear_algebra, optimizer  # noqa: E402
from src.plot_utils import save_figure, use_korean_font  # noqa: E402

OUTPUT_DIR = PROJECT_ROOT / "outputs"
DATA_DIR = PROJECT_ROOT / "data"
LOG_PATH = OUTPUT_DIR / "run_log.txt"
NOTEBOOKS = [PROJECT_ROOT / "notebooks" / "backprop_derivation.ipynb",
             PROJECT_ROOT / "notebooks" / "probability_loss.ipynb"]
PACKAGES = ["numpy", "matplotlib", "seaborn", "nbconvert", "ipykernel"]
NOTEBOOK_TIMEOUT_SECONDS = 600
RANDOM_SEED = 42                   # 원문 지정 시드

# 실험 조건 (원문 기능 요구 사항)
ROTATION_DEGREES = 45
SCALE = (2, 0.5)
SHEAR_K = 0.8
# 원문 세 변환은 모두 det = 1이라 면적이 그대로다. det ≠ 1인 경우와
# 음수(뒤집힘)인 경우도 면적비 = |det|인지 확인하려고 두 개를 더한다.
EXTRA_AREA_MATRICES = {
    "일반 행렬 [[1.5, 0.5], [0.25, 1]]": np.array(
        [[1.5, 0.5], [0.25, 1.0]]),
    "뒤집기+늘이기 [[1, 0], [0, -1.5]]": np.array(
        [[1.0, 0.0], [0.0, -1.5]]),
}
EIGEN_MATRICES = {
    "A (원문 예시, 대칭)": np.array([[4.0, 1.0], [1.0, 3.0]]),
    "B (3×3 대칭, 직접 고름)": np.array(
        [[6.0, 2.0, 1.0], [2.0, 3.0, 1.0], [1.0, 1.0, 1.0]]),
}
SAMPLE_IMAGE = "grace_hopper.jpg"  # Matplotlib 내장 공개 사진(미 해군 촬영)
IMAGE_SIZE = 256                   # k=100이 의미를 갖도록 짧은 변 ≥ 100
SVD_KS = [10, 50, 100]
START_POINT = (5.0, 5.0)
BASE_LEARNING_RATE = 0.1
BASE_STEPS = 100
ORIGIN_RADIUS = 0.1                # 원문 기준: 원점 반경 0.1 이내
DIVERGENCE_LEARNING_RATES = [0.1, 0.5, 0.9, 1.0, 1.05]
DIVERGENCE_STEPS = 20
ELLIPTIC_LEARNING_RATES = [0.01, 0.05, 0.1]
SWEEP_LEARNING_RATES = [0.005, 0.01, 0.02, 0.03, 0.05, 0.07, 0.09, 0.095,
                        0.1, 0.12, 0.15, 0.18, 0.19]
SWEEP_MAX_STEPS = 1000
SWEEP_RADIUS = 1e-3                # 수렴 판정 반경(학습률 비교용)


def run_linear_algebra(log):
    """행렬 변환·Power Iteration·SVD 실험을 실행하고 기록한다."""
    log.append("[1] 선형대수")
    _, results = linear_algebra.plot_all_transformations(
        np.radians(ROTATION_DEGREES), SCALE, SHEAR_K,
        save_path=OUTPUT_DIR / "linear_transformations.png")
    fig, axes = plt.subplots(1, len(EXTRA_AREA_MATRICES), figsize=(10, 5))
    for ax, (name, matrix) in zip(axes, EXTRA_AREA_MATRICES.items()):
        _, check = linear_algebra.plot_transformation(matrix, name, ax=ax)
        results[name] = (matrix, check)
    fig.tight_layout()
    save_figure(fig, OUTPUT_DIR / "determinant_area.png")
    for name, (matrix, check) in results.items():
        log.append(f"  {name}: 행렬 {np.round(matrix, 4).tolist()}")
        log.append(f"    det = {check['det']:.6f}, 면적 전 "
                   f"{check['area_before']:.6f} → 후 "
                   f"{check['area_after']:.6f}, 면적비 = "
                   f"{check['area_ratio']:.6f}, 오차 = "
                   f"{check['error_percent']:.2e}% → "
                   f"{'통과' if check['passed'] else '실패'} (1% 이내)")

    for name, matrix in EIGEN_MATRICES.items():
        power = linear_algebra.power_iteration(matrix)
        compare = linear_algebra.compare_with_numpy_eig(matrix, power)
        log.append(f"  Power Iteration {name}: 수렴 {power['iterations']}회"
                   f" (tol=1e-6), λ = {power['eigenvalue']:.6f}, "
                   f"v = {np.round(power['eigenvector'], 4).tolist()}")
        log.append(f"    np.linalg.eig(검증용): λ = "
                   f"{compare['eig_eigenvalue']:.6f}, v = "
                   f"{np.round(compare['eig_eigenvector'], 4).tolist()}")
        log.append(f"    고유값 오차 = "
                   f"{compare['eigenvalue_error_percent']:.2e}%, "
                   f"벡터 불일치(1−|cos|) = "
                   f"{compare['vector_mismatch']:.2e} → "
                   f"{'통과' if compare['passed'] else '실패'} (5% 이내)")
    first_matrix = EIGEN_MATRICES["A (원문 예시, 대칭)"]
    linear_algebra.plot_power_iteration(
        first_matrix, linear_algebra.power_iteration(first_matrix),
        save_path=OUTPUT_DIR / "power_iteration.png")

    image_path = cbook.get_sample_data(SAMPLE_IMAGE, asfileobj=False)
    image = linear_algebra.load_grayscale_square(image_path, IMAGE_SIZE)
    DATA_DIR.mkdir(exist_ok=True)
    plt.imsave(DATA_DIR / "grace_hopper_gray_256.png", image,
               cmap="gray", vmin=0, vmax=255)
    log.append(f"  SVD 이미지: {SAMPLE_IMAGE} → 흑백 {image.shape}, "
               f"밝기 범위 {image.min():.1f}~{image.max():.1f}")
    _, stats_list = linear_algebra.plot_svd_comparison(
        image, SVD_KS, save_path=OUTPUT_DIR / "svd_compression.png")
    linear_algebra.plot_singular_values(
        image, SVD_KS, save_path=OUTPUT_DIR / "svd_singular_values.png")
    for stats in stats_list:
        log.append(f"    k={stats['k']:>3}: 저장 숫자 "
                   f"{stats['stored_values']:,}/{stats['original_values']:,}"
                   f" ({stats['storage_ratio']:.1%}), 상대 오차 "
                   f"{stats['relative_error']:.4f}, 에너지 보존 "
                   f"{stats['energy_kept']:.4f}")


def run_calculus(log):
    """수치 미분 검사와 Gradient 시각화를 실행하고 기록한다."""
    log.append("[2] 미적분")
    check = calculus.check_square_derivative()
    log.append(f"  f(x)=x², x=3, h={check['step']}: 수치 미분 = "
               f"{check['numerical']:.10f}, 해석적 = {check['analytic']}, "
               f"오차 = {check['abs_error']:.2e} → "
               f"{'통과' if check['passed'] else '실패'} (1e-4 이내)")
    for row in calculus.compare_step_sizes():
        log.append(f"    h={row['step']:.0e}: 중심차분 오차 "
                   f"{row['central_error']:.2e}, 전방차분 오차 "
                   f"{row['forward_error']:.2e}")
    _, field = calculus.plot_gradient_field(
        calculus.paraboloid, save_path=OUTPUT_DIR / "gradient_field.png")
    log.append(f"  Gradient 화살표 {len(field['points'])}개: 접선과의 "
               f"|cos(사잇각)| 최대 = {field['max_abs_cosine']:.2e} "
               f"(0이면 수직)")


def run_quadratic_experiments(log):
    """원형 함수에서 GD·Momentum 비교와 학습률별 발산 실험을 한다."""
    log.append("[3] 최적화: f(x,y)=x²+y²")
    paths = {
        f"Vanilla GD (lr={BASE_LEARNING_RATE})": optimizer.run_optimizer(
            optimizer.VanillaGD(BASE_LEARNING_RATE), optimizer.quadratic_grad,
            START_POINT, BASE_STEPS),
        f"Momentum (lr={BASE_LEARNING_RATE}, β=0.9)":
            optimizer.run_optimizer(
                optimizer.Momentum(BASE_LEARNING_RATE),
                optimizer.quadratic_grad, START_POINT, BASE_STEPS),
    }
    for name, path in paths.items():
        distance = optimizer.distances_to_origin(path)[-1]
        log.append(f"  {name}: {BASE_STEPS}회 후 "
                   f"({path[-1][0]:.3e}, {path[-1][1]:.3e}), "
                   f"원점 거리 {distance:.3e} → "
                   f"{'반경 0.1 이내' if distance <= ORIGIN_RADIUS else '밖'}"
                   f", 반경 0.1 첫 진입 "
                   f"{optimizer.first_step_within(path, ORIGIN_RADIUS)}회")
    fig, (left, right) = plt.subplots(1, 2, figsize=(14, 6))
    optimizer.plot_paths(optimizer.quadratic, paths,
                         "x²+y², 시작점 (5, 5), 100회", ax=left)
    optimizer.plot_distance_curves(paths, "원점까지 거리", ax=right)
    fig.tight_layout()
    save_figure(fig, OUTPUT_DIR / "gd_vs_momentum_quadratic.png")

    divergence_paths = {}
    for learning_rate in DIVERGENCE_LEARNING_RATES:
        path = optimizer.run_optimizer(
            optimizer.VanillaGD(learning_rate), optimizer.quadratic_grad,
            START_POINT, DIVERGENCE_STEPS)
        divergence_paths[f"lr={learning_rate} (배율 "
                         f"{1 - 2 * learning_rate:+.1f})"] = path
        distances = optimizer.distances_to_origin(path)
        log.append(f"  Vanilla GD lr={learning_rate}: 갱신 배율 "
                   f"1−2·lr = {1 - 2 * learning_rate:+.2f}, "
                   f"{DIVERGENCE_STEPS}회 후 원점 거리 {distances[-1]:.3e}"
                   f" (시작 {distances[0]:.3f})")
    fig, (left, right) = plt.subplots(1, 2, figsize=(14, 6))
    # 시작점 (5, 5)에서 x, y가 똑같이 움직여 2D 경로는 대각선에 겹친다.
    # 그래서 x 좌표만 반복마다 그려 부호가 바뀌는 진동을 보여 준다.
    for name, path in divergence_paths.items():
        left.plot(path[:, 0], linestyle="--", marker="o", markersize=3,
                  label=name)
    left.axhline(0, color="black", linewidth=0.8)
    left.set_ylim(-30, 30)
    left.set_xlabel("반복 횟수")
    left.set_ylabel("x 좌표 (y도 같은 값)")
    left.set_title("학습률별 Vanilla GD의 x 좌표 (20회, 시작 5)")
    left.grid(alpha=0.3)
    left.legend(fontsize=8)
    optimizer.plot_distance_curves(divergence_paths,
                                   "학습률별 원점까지 거리", ax=right)
    fig.tight_layout()
    save_figure(fig, OUTPUT_DIR / "gd_learning_rate_divergence.png")


def run_elliptic_experiments(log):
    """타원형 함수에서 GD·Momentum을 학습률별로 비교한다."""
    log.append("[4] 최적화: f(x,y)=x²+10y²")
    fig, axes = plt.subplots(1, len(ELLIPTIC_LEARNING_RATES),
                             figsize=(6 * len(ELLIPTIC_LEARNING_RATES), 5))
    for ax, learning_rate in zip(axes, ELLIPTIC_LEARNING_RATES):
        paths = {
            "Vanilla GD": optimizer.run_optimizer(
                optimizer.VanillaGD(learning_rate),
                optimizer.elliptic_grad, START_POINT, BASE_STEPS),
            "Momentum (β=0.9)": optimizer.run_optimizer(
                optimizer.Momentum(learning_rate),
                optimizer.elliptic_grad, START_POINT, BASE_STEPS),
        }
        for name, path in paths.items():
            log.append(f"  lr={learning_rate} {name}: {BASE_STEPS}회 후 "
                       f"({path[-1][0]:.3e}, {path[-1][1]:.3e}), 원점 거리"
                       f" {optimizer.distances_to_origin(path)[-1]:.3e}")
        optimizer.plot_paths(optimizer.elliptic, paths,
                             f"x²+10y², lr={learning_rate}, 100회", ax=ax,
                             half_width=6, half_width_y=6)
    fig.tight_layout()
    save_figure(fig, OUTPUT_DIR / "gd_vs_momentum_elliptic.png")

    log.append(f"  학습률 스윕: 원점 반경 {SWEEP_RADIUS} 첫 진입 반복 "
               f"(최대 {SWEEP_MAX_STEPS}회, None=도달 못 함)")
    sweep = {"Vanilla GD": [], "Momentum (β=0.9)": []}
    # 발산하는 경우 overflow 경고가 나는 것이 정상이라 경고만 끈다.
    with np.errstate(over="ignore", invalid="ignore"):
        for learning_rate in SWEEP_LEARNING_RATES:
            gd_path = optimizer.run_optimizer(
                optimizer.VanillaGD(learning_rate), optimizer.elliptic_grad,
                START_POINT, SWEEP_MAX_STEPS)
            momentum_path = optimizer.run_optimizer(
                optimizer.Momentum(learning_rate), optimizer.elliptic_grad,
                START_POINT, SWEEP_MAX_STEPS)
            gd_steps = optimizer.first_step_within(gd_path, SWEEP_RADIUS)
            momentum_steps = optimizer.first_step_within(momentum_path,
                                                         SWEEP_RADIUS)
            sweep["Vanilla GD"].append(gd_steps)
            sweep["Momentum (β=0.9)"].append(momentum_steps)
            log.append(f"    lr={learning_rate:<6}: GD {gd_steps}, "
                       f"Momentum {momentum_steps}")

    fig, ax = plt.subplots(figsize=(8, 5))
    for name, steps in sweep.items():
        # 도달하지 못한 경우는 그래프 위쪽 끝(최대 반복)에 X로 표시한다.
        reached = [s if s is not None else np.nan for s in steps]
        failed = [SWEEP_MAX_STEPS if s is None else np.nan for s in steps]
        line = ax.plot(SWEEP_LEARNING_RATES, reached, marker="o",
                       label=name)[0]
        ax.scatter(SWEEP_LEARNING_RATES, failed, marker="x", s=80,
                   color=line.get_color())
    ax.axvline(0.1, linestyle=":", color="gray")
    ax.annotate("GD 안정 한계 lr < 0.1\n(y축 배율 1-20·lr)", (0.1, 600),
                fontsize=8)
    ax.set_xlabel("학습률 lr")
    ax.set_ylabel(f"반경 {SWEEP_RADIUS} 도달 반복 수 (X: 못 함)")
    ax.set_title("x²+10y²: 학습률에 따른 수렴 속도")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    save_figure(fig, OUTPUT_DIR / "elliptic_learning_rate_sweep.png")


def run_notebooks(log):
    """두 노트북을 새 커널에서 실행하고 셀 오류와 핵심 출력을 기록한다."""
    log.append("[5] 노트북 전체 실행 (nbconvert --execute --inplace)")
    for notebook_path in NOTEBOOKS:
        command = [sys.executable, "-m", "nbconvert", "--to", "notebook",
                   "--execute", "--inplace",
                   f"--ExecutePreprocessor.timeout={NOTEBOOK_TIMEOUT_SECONDS}",
                   notebook_path.name]
        result = subprocess.run(command, cwd=notebook_path.parent,
                                capture_output=True, text=True,
                                encoding="utf-8", errors="replace")
        notebook = json.loads(notebook_path.read_text(encoding="utf-8"))
        code_cells = [cell for cell in notebook["cells"]
                      if cell["cell_type"] == "code"]
        error_count = sum(
            1 for cell in code_cells for output in cell["outputs"]
            if output["output_type"] == "error"
            or output.get("name") == "stderr")
        log.append(f"  {notebook_path.name}: 반환 코드 {result.returncode},"
                   f" 코드 셀 {len(code_cells)}개, 오류·stderr {error_count}건")
        if result.returncode != 0:
            log.append("    " + result.stderr.strip().replace("\n", "\n    "))
        for cell in code_cells:
            for output in cell["outputs"]:
                if output.get("name") != "stdout":
                    continue
                for line in "".join(output["text"]).splitlines():
                    if line.startswith("[검증]"):
                        log.append(f"    {line}")


def main():
    """모든 실험을 순서대로 실행하고 실행 기록을 저장·출력한다."""
    np.random.seed(RANDOM_SEED)
    use_korean_font()
    OUTPUT_DIR.mkdir(exist_ok=True)
    started = time.time()
    log = ["A2-1 실행 기록", "=" * 40,
           f"실행 시각  : {datetime.now().astimezone():%Y-%m-%d %H:%M:%S %z}",
           f"환경       : Python {platform.python_version()}, "
           f"{platform.system()} {platform.release()}",
           "라이브러리 : " + ", ".join(
               f"{name} {version(name)}" for name in PACKAGES),
           f"시드       : np.random.seed({RANDOM_SEED})", ""]
    for step in (run_linear_algebra, run_calculus,
                 run_quadratic_experiments, run_elliptic_experiments,
                 run_notebooks):
        step(log)
        plt.close("all")   # 그림을 계속 쌓아 두면 메모리를 차지한다
        log.append("")
    pngs = sorted(path.name for path in OUTPUT_DIR.glob("*.png"))
    log.append(f"outputs/ PNG {len(pngs)}개: " + ", ".join(pngs))
    log.append(f"소요 시간: {time.time() - started:.1f}초")
    text = "\n".join(log) + "\n"
    LOG_PATH.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
