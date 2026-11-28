"""최적화 모듈: Vanilla GD, Momentum 옵티마이저와 수렴 경로 시각화.

수식 기호 (θ: 파라미터, g = ∇f(θ), η: 학습률, β: 모멘텀 계수)
    Vanilla GD:  θ ← θ − η·g
    Momentum:    v ← β·v − η·g,   θ ← θ + v     (v의 시작값은 0)

테스트 함수
    원형:   f(x, y) = x² + y²       ∇f = (2x, 2y)
    타원형: f(x, y) = x² + 10y²     ∇f = (2x, 20y)
"""

import matplotlib.pyplot as plt
import numpy as np

from src.plot_utils import save_figure, use_plain_log_labels

DEFAULT_MOMENTUM_BETA = 0.9   # 원문 지정 beta=0.9
CONTOUR_GRID_POINTS = 301
CONTOUR_LEVELS = 20


class VanillaGD:
    """기본 경사하강법. 기울기의 반대 방향으로 η만큼 이동한다.

    θ_{t+1} = θ_t − η · ∇f(θ_t)

    Attributes:
        learning_rate (float): 학습률 η.
    """

    def __init__(self, learning_rate):
        """학습률을 저장한다. 상태(기억)가 없으므로 그것뿐이다."""
        self.learning_rate = learning_rate

    def step(self, params, grads):
        """한 번 갱신한 새 파라미터를 돌려준다.

        Args:
            params (np.ndarray): shape (n,) 현재 파라미터.
            grads (np.ndarray): shape (n,) 현재 위치의 기울기.

        Returns:
            np.ndarray: shape (n,) 새 파라미터. 입력 배열은 바꾸지 않는다.
        """
        return params - self.learning_rate * grads

    def reset(self):
        """상태가 없으므로 아무것도 하지 않는다(Momentum과 같은 사용법)."""


class Momentum:
    """모멘텀 경사하강법. 지난 이동 방향(속도 v)을 기억해 관성을 준다.

    v_{t+1} = β · v_t − η · ∇f(θ_t)
    θ_{t+1} = θ_t + v_{t+1}

    Attributes:
        learning_rate (float): 학습률 η.
        beta (float): 이전 속도를 얼마나 남길지(0이면 Vanilla GD와 같다).
        velocity (np.ndarray | None): 현재 속도 v. 첫 step에서 0으로 만든다.
    """

    def __init__(self, learning_rate, beta=DEFAULT_MOMENTUM_BETA):
        """학습률·모멘텀 계수를 저장하고 속도를 비워 둔다."""
        self.learning_rate = learning_rate
        self.beta = beta
        self.velocity = None

    def step(self, params, grads):
        """속도를 갱신하고(내부 상태 변경) 새 파라미터를 돌려준다.

        Args:
            params (np.ndarray): shape (n,) 현재 파라미터.
            grads (np.ndarray): shape (n,) 현재 위치의 기울기.

        Returns:
            np.ndarray: shape (n,) 새 파라미터. self.velocity가 바뀐다.
        """
        if self.velocity is None:
            self.velocity = np.zeros_like(params, dtype=float)
        self.velocity = self.beta * self.velocity - self.learning_rate * grads
        return params + self.velocity

    def reset(self):
        """속도를 지운다. 새 시작점에서 다시 실험할 때 부른다."""
        self.velocity = None


def quadratic(point):
    """원형 그릇 f(x, y) = x² + y²."""
    x, y = point
    return x ** 2 + y ** 2


def quadratic_grad(point):
    """원형 그릇의 해석적 Gradient (2x, 2y)."""
    x, y = point
    return np.array([2 * x, 2 * y])


def elliptic(point):
    """타원형 골짜기 f(x, y) = x² + 10y² (y 방향이 10배 가파르다)."""
    x, y = point
    return x ** 2 + 10 * y ** 2


def elliptic_grad(point):
    """타원형 골짜기의 해석적 Gradient (2x, 20y)."""
    x, y = point
    return np.array([2 * x, 20 * y])


def run_optimizer(optimizer, grad_func, start, num_steps):
    """옵티마이저를 num_steps번 돌려 지나간 경로를 기록한다.

    Args:
        optimizer (VanillaGD | Momentum): step(params, grads)를 가진 객체.
        grad_func (callable): 위치를 받아 기울기를 돌려주는 함수.
        start (array-like): shape (2,) 시작점.
        num_steps (int): 반복 횟수.

    Returns:
        np.ndarray: shape (num_steps + 1, 2). 0행이 시작점, 마지막 행이 끝점.
    """
    optimizer.reset()   # 이전 실험의 속도가 남아 있으면 결과가 달라진다
    params = np.asarray(start, dtype=float)
    path = [params]
    for _ in range(num_steps):
        params = optimizer.step(params, grad_func(params))
        path.append(params)
    return np.array(path)


def distances_to_origin(path):
    """경로의 각 점이 최솟값 (0, 0)에서 얼마나 떨어졌는지 계산한다.

    Returns:
        np.ndarray: shape (num_steps + 1,).
    """
    return np.linalg.norm(path, axis=1)


def first_step_within(path, radius):
    """원점 반경 radius 안에 처음 들어간 반복 번호를 찾는다.

    Returns:
        int | None: 반복 번호(시작점이 0). 끝까지 못 들어가면 None.
    """
    inside = np.nonzero(distances_to_origin(path) <= radius)[0]
    if inside.size == 0:
        return None
    return int(inside[0])


def _draw_contour(ax, func, half_width_x, half_width_y):
    """경로 그림의 배경 등고선을 그린다(내부 도우미)."""
    xs = np.linspace(-half_width_x, half_width_x, CONTOUR_GRID_POINTS)
    ys = np.linspace(-half_width_y, half_width_y, CONTOUR_GRID_POINTS)
    grid_x, grid_y = np.meshgrid(xs, ys)
    heights = func((grid_x, grid_y))
    ax.contour(grid_x, grid_y, heights, levels=CONTOUR_LEVELS,
               cmap="viridis", alpha=0.45)


def plot_paths(func, paths, title, ax=None, half_width=6.0,
               half_width_y=None, save_path=None):
    """여러 옵티마이저의 수렴 경로를 등고선 위에 점선으로 겹쳐 그린다.

    Args:
        func (callable): 배경 등고선을 그릴 함수.
        paths (dict[str, np.ndarray]): {이름: shape (T, 2) 경로}.
        title (str): 그래프 제목.
        ax (matplotlib.axes.Axes | None): 그릴 축. None이면 새로 만든다.
        half_width (float): x축 범위 [-half_width, half_width].
        half_width_y (float | None): y축 범위. None이면 half_width와 같다.
        save_path (str | Path | None): ax를 새로 만든 경우의 저장 경로.

    Returns:
        matplotlib.axes.Axes
    """
    created = ax is None
    if created:
        fig, ax = plt.subplots(figsize=(7, 6))
    if half_width_y is None:
        half_width_y = half_width
    _draw_contour(ax, func, half_width, half_width_y)
    for name, path in paths.items():
        ax.plot(path[:, 0], path[:, 1], linestyle="--", marker="o",
                markersize=2.5, linewidth=1.2, label=name)
    ax.scatter([0], [0], marker="*", s=150, color="gold",
               edgecolor="black", zorder=5, label="최솟값 (0, 0)")
    ax.set_xlim(-half_width, half_width)
    ax.set_ylim(-half_width_y, half_width_y)
    # 두 축 눈금을 같게 해야 원형 등고선이 원으로, 타원이 실제 비율로 보인다.
    ax.set_aspect("equal")
    ax.set_title(title)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, loc="upper left")
    if created:
        fig.tight_layout()
        save_figure(fig, save_path)
    return ax


def plot_distance_curves(paths, title, ax=None, save_path=None):
    """반복 횟수에 따른 원점까지 거리를 로그 눈금으로 그린다.

    수렴하면 내려가고, 발산하면 위로 치솟고, 진동하면 수평이다.

    Returns:
        matplotlib.axes.Axes
    """
    created = ax is None
    if created:
        fig, ax = plt.subplots(figsize=(7, 5))
    for name, path in paths.items():
        distances = distances_to_origin(path)
        # 정확히 0에 도달하면 로그 눈금에 그릴 수 없어 아주 작은 값으로 바꾼다.
        ax.semilogy(np.maximum(distances, 1e-16), label=name)
    use_plain_log_labels(ax)
    ax.set_xlabel("반복 횟수")
    ax.set_ylabel("원점까지 거리 (로그 눈금)")
    ax.set_title(title)
    ax.grid(alpha=0.3, which="both")
    ax.legend(fontsize=8)
    if created:
        fig.tight_layout()
        save_figure(fig, save_path)
    return ax
