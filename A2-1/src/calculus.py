"""미적분 모듈: 중심차분 수치 미분과 Gradient 시각화.

수식 기호
    중심차분:   f'(x) ≈ [f(x + h) − f(x − h)] / (2h)       오차 O(h²)
    편미분:     ∂f/∂x_i ≈ [f(p + h·e_i) − f(p − h·e_i)] / (2h)
    Gradient:   ∇f(p) = (∂f/∂x, ∂f/∂y)
    f(x, y) = x² + y² 이면 ∇f = (2x, 2y)
"""

import matplotlib.pyplot as plt
import numpy as np

from src.plot_utils import save_figure

DEFAULT_STEP = 1e-5          # 중심차분 간격 h
DERIVATIVE_TOLERANCE = 1e-4  # 원문 기준: 해석적 미분과의 오차 1e-4 이내
CONTOUR_GRID_POINTS = 201    # 등고선용 격자 한 축의 점 개수
PLOT_HALF_WIDTH = 3.5        # 그래프 범위 [-3.5, 3.5]
ARROW_RADII = (1.0, 2.0, 3.0)    # 화살표를 놓을 등고선(원)의 반지름
ARROWS_PER_CONTOUR = 12          # 등고선 하나에 놓을 화살표 수


def numerical_derivative(func, x, step=DEFAULT_STEP):
    """1변수 함수의 미분을 중심차분으로 근사한다.

    f'(x) ≈ [f(x + h) − f(x − h)] / (2h)

    Args:
        func (callable): 실수 하나를 받아 실수를 돌려주는 함수.
        x (float): 미분할 위치.
        step (float): 간격 h.

    Returns:
        float: 근사 미분값.
    """
    return (func(x + step) - func(x - step)) / (2 * step)


def numerical_gradient(func, point, step=DEFAULT_STEP):
    """다변수 함수의 Gradient를 중심차분으로 근사한다.

    좌표 하나씩만 ±h 움직이고 나머지는 고정해 편미분을 구한다.

    Args:
        func (callable): shape (n,) 배열을 받아 실수를 돌려주는 함수.
        point (array-like): shape (n,) 위치.
        step (float): 간격 h.

    Returns:
        np.ndarray: shape (n,) Gradient 근사. 입력 point는 바꾸지 않는다.
    """
    point = np.asarray(point, dtype=float)
    gradient = np.zeros_like(point)
    for index in range(point.size):
        # 원본을 건드리지 않도록 복사본 두 개를 만들어 한 좌표만 움직인다.
        forward = point.copy()
        backward = point.copy()
        forward.flat[index] += step
        backward.flat[index] -= step
        gradient.flat[index] = (func(forward) - func(backward)) / (2 * step)
    return gradient


def square(x):
    """f(x) = x². 원문의 1변수 예제 함수."""
    return x ** 2


def paraboloid(point):
    """f(x, y) = x² + y². 원문의 2변수 예제 함수(밥그릇 모양)."""
    x, y = point
    return x ** 2 + y ** 2


def check_square_derivative(x=3.0, step=DEFAULT_STEP):
    """f(x)=x²의 x=3 수치 미분을 해석적 미분 2x=6과 비교한다.

    Returns:
        dict: numerical, analytic, abs_error, passed(1e-4 이내).
    """
    numerical = numerical_derivative(square, x, step)
    analytic = 2 * x
    abs_error = abs(numerical - analytic)
    return {"x": x, "step": step, "numerical": numerical,
            "analytic": analytic, "abs_error": abs_error,
            "passed": abs_error <= DERIVATIVE_TOLERANCE}


def compare_step_sizes(x=3.0, steps=(1e-1, 1e-3, 1e-5, 1e-8, 1e-12)):
    """간격 h에 따라 중심차분·전방차분의 오차가 어떻게 바뀌는지 비교한다.

    전방차분: [f(x + h) − f(x)] / h  (오차 O(h))
    h가 너무 크면 근사 오차, 너무 작으면 부동소수점 반올림 오차가 커진다.

    Returns:
        list[dict]: h마다 central_error, forward_error.
    """
    analytic = 2 * x
    rows = []
    for step in steps:
        central = numerical_derivative(square, x, step)
        forward = (square(x + step) - square(x)) / step
        rows.append({"step": step,
                     "central_error": abs(central - analytic),
                     "forward_error": abs(forward - analytic)})
    return rows


def contour_tangent_check(func, radii=ARROW_RADII,
                          arrows_per_contour=ARROWS_PER_CONTOUR):
    """원 모양 등고선 위의 점에서 Gradient와 접선이 수직인지 계산한다.

    f = x² + y²의 등고선은 원이고, 각도 θ인 점의 접선 방향은
    (−sin θ, cos θ)다. 두 벡터가 수직이면 cos(사잇각) = 0이다.
    접선은 원의 매개변수식에서 따로 구하므로 Gradient 계산과 독립이다.

    Returns:
        dict: points (N, 2), gradients (N, 2), max_abs_cosine.
    """
    angles = np.linspace(0, 2 * np.pi, arrows_per_contour, endpoint=False)
    points, gradients, cosines = [], [], []
    for radius in radii:
        for angle in angles:
            point = radius * np.array([np.cos(angle), np.sin(angle)])
            tangent = np.array([-np.sin(angle), np.cos(angle)])
            gradient = numerical_gradient(func, point)
            cosine = (gradient @ tangent
                      / (np.linalg.norm(gradient) * np.linalg.norm(tangent)))
            points.append(point)
            gradients.append(gradient)
            cosines.append(cosine)
    return {"points": np.array(points), "gradients": np.array(gradients),
            "max_abs_cosine": float(np.max(np.abs(cosines)))}


def plot_gradient_field(func, save_path=None, title="f(x, y) = x² + y²"):
    """등고선 위에 Gradient 화살표를 그린다.

    화살표는 등고선(원) 위의 점에 놓고, 방향은 수치 Gradient다.
    set_aspect("equal")로 두 축 눈금을 같게 해야 직각이 직각으로 보인다.

    Args:
        func (callable): (x, y)를 받는 2변수 함수.
        save_path (str | Path | None): PNG 저장 경로.
        title (str): 그래프 제목에 쓸 함수 식.

    Returns:
        tuple: (fig, contour_tangent_check() 결과 dict).
    """
    axis_values = np.linspace(-PLOT_HALF_WIDTH, PLOT_HALF_WIDTH,
                              CONTOUR_GRID_POINTS)
    grid_x, grid_y = np.meshgrid(axis_values, axis_values)
    # func는 (x, y) 묶음을 받으므로 격자 배열 두 장을 그대로 넘겨
    # 한 번에 (201, 201) 높이 값을 얻는다(브로드캐스팅).
    heights = func((grid_x, grid_y))
    check = contour_tangent_check(func)
    level_values = [func((radius, 0.0)) for radius in ARROW_RADII]

    fig, ax = plt.subplots(figsize=(7, 7))
    background = ax.contour(grid_x, grid_y, heights, levels=15,
                            cmap="viridis", alpha=0.5)
    ax.clabel(background, fontsize=7)
    ax.contour(grid_x, grid_y, heights, levels=level_values,
               colors="black", linewidths=1.2)
    points = check["points"]
    gradients = check["gradients"]
    # 길이를 맞춘 단위 벡터로 그려야 방향 비교가 쉽다.
    unit = gradients / np.linalg.norm(gradients, axis=1, keepdims=True)
    ax.quiver(points[:, 0], points[:, 1], unit[:, 0], unit[:, 1],
              color="tab:red", angles="xy", scale_units="xy", scale=1.6,
              width=0.004, label="∇f 방향 (단위 벡터)")
    ax.set_title(f"{title}의 등고선과 Gradient\n"
                 f"검정 원 위 화살표: 접선과의 |cos| 최대 "
                 f"{check['max_abs_cosine']:.1e} (0이면 수직)")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_aspect("equal")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper right")
    fig.tight_layout()
    save_figure(fig, save_path)
    return fig, check
