"""선형대수 모듈: 행렬 변환 시각화, Power Iteration, SVD 이미지 압축.

수식 기호
    점 묶음 P: shape (2, N). 열 하나가 점 하나 (x, y)다.
    선형 변환: P' = A @ P            (A: (2, 2))
    면적 변화율: area(P') / area(P) = |det(A)|
    고유값 정의: A v = λ v
    SVD: X = U Σ V^T,  k-랭크 근사 X_k = U[:, :k] Σ[:k] V^T[:k, :]

np.linalg.eig는 compare_with_numpy_eig()의 검증에서만 쓰고
고유값 계산(power_iteration)에는 쓰지 않는다.
"""

import matplotlib.pyplot as plt
import numpy as np

from src.plot_utils import save_figure, use_plain_log_labels

UNIT_CIRCLE_POINTS = 100        # 원문 지정: np.linspace(0, 2π, 100)
GRID_HALF_WIDTH = 1.0           # 격자 점의 범위 [-1, 1]
GRID_POINTS_PER_AXIS = 9        # 격자 한 축의 점 개수
AREA_TOLERANCE_PERCENT = 1.0    # 원문 기준: 면적비와 det 오차 1% 이내
EIGEN_TOLERANCE_PERCENT = 5.0   # 원문 기준: eig와 비교 오차 5% 이내
POWER_MAX_ITERATIONS = 1000
POWER_TOLERANCE = 1e-6          # 고유값 변화가 이보다 작으면 수렴으로 본다
GRAY_WEIGHTS = np.array([0.299, 0.587, 0.114])  # ITU-R BT.601 밝기 가중치
PIXEL_MAX = 255.0


# ---------------------------------------------------------------------
# 1. 행렬 변환
# ---------------------------------------------------------------------
def make_unit_circle(num_points=UNIT_CIRCLE_POINTS):
    """단위 원 위의 점을 만든다.

    x = cos θ, y = sin θ,  θ ∈ [0, 2π]

    Args:
        num_points (int): 점 개수.

    Returns:
        np.ndarray: shape (2, num_points). 0행이 x, 1행이 y.
    """
    theta = np.linspace(0, 2 * np.pi, num_points)
    return np.vstack([np.cos(theta), np.sin(theta)])


def make_grid_points(half_width=GRID_HALF_WIDTH,
                     points_per_axis=GRID_POINTS_PER_AXIS):
    """np.meshgrid로 정사각형 격자 점 집합을 만든다.

    Returns:
        np.ndarray: shape (2, points_per_axis²).
    """
    axis_values = np.linspace(-half_width, half_width, points_per_axis)
    grid_x, grid_y = np.meshgrid(axis_values, axis_values)
    # (9, 9) 두 장을 한 줄로 펴서 (2, 81)로 쌓는다.
    return np.vstack([grid_x.ravel(), grid_y.ravel()])


def rotation_matrix(theta):
    """회전 행렬 R(θ) = [[cos θ, -sin θ], [sin θ, cos θ]]를 만든다.

    Args:
        theta (float): 반시계 방향 회전 각도(라디안).

    Returns:
        np.ndarray: shape (2, 2).
    """
    return np.array([[np.cos(theta), -np.sin(theta)],
                     [np.sin(theta), np.cos(theta)]])


def scaling_matrix(scale_x, scale_y):
    """스케일링 행렬 S(sx, sy) = [[sx, 0], [0, sy]]를 만든다.

    Returns:
        np.ndarray: shape (2, 2).
    """
    return np.array([[scale_x, 0.0],
                     [0.0, scale_y]])


def shear_matrix(k):
    """가로 방향 전단 행렬 Sh(k) = [[1, k], [0, 1]]을 만든다.

    (x, y) → (x + k·y, y). y가 클수록 옆으로 더 밀린다.

    Returns:
        np.ndarray: shape (2, 2).
    """
    return np.array([[1.0, k],
                     [0.0, 1.0]])


def apply_transform(matrix, points):
    """점 묶음에 선형 변환을 적용한다: P' = A @ P.

    Args:
        matrix (np.ndarray): shape (2, 2).
        points (np.ndarray): shape (2, N).

    Returns:
        np.ndarray: shape (2, N). 입력 배열은 바꾸지 않는다.
    """
    return matrix @ points


def determinant_2x2(matrix):
    """2×2 행렬식 det(A) = a·d − b·c를 계산한다."""
    (a, b), (c, d) = matrix
    return a * d - b * c


def polygon_area(points):
    """신발끈 공식(Shoelace)으로 닫힌 다각형의 면적을 구한다.

    area = ½ |Σ (x_i · y_{i+1} − x_{i+1} · y_i)|

    Args:
        points (np.ndarray): shape (2, N). 꼭짓점이 둘레 순서로 놓여 있다.

    Returns:
        float: 면적(0 이상).
    """
    x, y = points
    # np.roll(x, -1)은 x_{i+1}. 마지막 점 다음은 첫 점으로 이어진다.
    cross_sum = np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)
    return abs(cross_sum) / 2


def check_area_ratio(matrix, points):
    """변환 전후 면적비와 |det(A)|를 비교한다.

    Returns:
        dict: det, area_before, area_after, area_ratio,
        error_percent(|면적비 − |det|| / |det| × 100), passed(1% 이내).
    """
    det = determinant_2x2(matrix)
    area_before = polygon_area(points)
    area_after = polygon_area(apply_transform(matrix, points))
    area_ratio = area_after / area_before
    # 면적은 음수가 없으므로 방향(뒤집힘)을 뜻하는 det의 부호는 뺀다.
    error_percent = abs(area_ratio - abs(det)) / abs(det) * 100
    return {"det": det, "area_before": area_before,
            "area_after": area_after, "area_ratio": area_ratio,
            "error_percent": error_percent,
            "passed": error_percent <= AREA_TOLERANCE_PERCENT}


def plot_transformation(matrix, title, ax=None, show_grid=True):
    """단위 원(과 격자)의 변환 전후를 한 축에 겹쳐 그린다.

    Args:
        matrix (np.ndarray): shape (2, 2) 변환 행렬.
        title (str): 그래프 제목.
        ax (matplotlib.axes.Axes | None): 그릴 축. None이면 새로 만든다.
        show_grid (bool): 격자 점의 이동도 함께 그릴지 여부.

    Returns:
        tuple: (ax, check_area_ratio() 결과 dict).
    """
    if ax is None:
        _, ax = plt.subplots(figsize=(5, 5))
    circle = make_unit_circle()
    moved_circle = apply_transform(matrix, circle)
    area_check = check_area_ratio(matrix, circle)

    if show_grid:
        grid = make_grid_points()
        moved_grid = apply_transform(matrix, grid)
        ax.scatter(*grid, s=6, color="tab:blue", alpha=0.35)
        ax.scatter(*moved_grid, s=6, color="tab:red", alpha=0.35)
    # 회전처럼 모양이 같은 경우에도 둘 다 보이도록 굵은 실선/점선으로 그린다.
    ax.plot(*circle, color="tab:blue", linewidth=3, alpha=0.5,
            label="변환 전: 단위 원")
    ax.plot(*moved_circle, color="tab:red", linestyle="--",
            label="변환 후")
    # 시작점 (1, 0)이 어디로 갔는지 표시해 회전을 눈으로 확인한다.
    ax.plot(*circle[:, 0], "o", color="tab:blue", markersize=8)
    ax.plot(*moved_circle[:, 0], "o", color="tab:red", markersize=8)
    # 기저 벡터 e1=(1,0), e2=(0,1)이 어디로 가는지 = 행렬의 각 열
    for column, style in [(0, "-"), (1, "--")]:
        ax.annotate("", xy=matrix[:, column], xytext=(0, 0),
                    arrowprops={"arrowstyle": "->", "color": "black",
                                "linestyle": style})
    ax.set_title(f"{title}\ndet = {area_check['det']:.4f}, "
                 f"면적비 = {area_check['area_ratio']:.4f}")
    ax.set_aspect("equal")   # 가로세로 눈금을 같게 해야 원이 원으로 보인다
    ax.grid(alpha=0.3)
    ax.legend(loc="best", fontsize=8)
    return ax, area_check


def plot_all_transformations(theta, scale, shear_k, save_path=None):
    """회전·스케일링·전단 결과를 1×3 Figure로 그리고 저장한다.

    Args:
        theta (float): 회전 각도(라디안).
        scale (tuple): (sx, sy).
        shear_k (float): 전단 계수 k.
        save_path (str | Path | None): PNG 저장 경로.

    Returns:
        tuple: (fig, {변환 이름: (행렬, 면적 검사 dict)}).
    """
    transforms = {
        f"회전 R({np.degrees(theta):.0f}°)": rotation_matrix(theta),
        f"스케일링 S({scale[0]}, {scale[1]})": scaling_matrix(*scale),
        f"전단 Sh({shear_k})": shear_matrix(shear_k),
    }
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    results = {}
    for ax, (name, matrix) in zip(axes, transforms.items()):
        _, area_check = plot_transformation(matrix, name, ax=ax)
        results[name] = (matrix, area_check)
    fig.suptitle("단위 원에 행렬 변환 적용 (파랑: 전, 빨강: 후, "
                 "화살표: 기저 벡터가 옮겨 간 곳)")
    fig.tight_layout()
    save_figure(fig, save_path)
    return fig, results


# ---------------------------------------------------------------------
# 2. 고유값: Power Iteration
# ---------------------------------------------------------------------
def power_iteration(matrix, initial_vector=None,
                    max_iterations=POWER_MAX_ITERATIONS,
                    tolerance=POWER_TOLERANCE):
    """Power Iteration으로 절댓값이 가장 큰 고유값과 고유벡터를 구한다.

    반복식:  b_{t+1} = A b_t / ||A b_t||
    고유값 추정(레일리 몫): λ_t = b_t^T A b_t   (||b_t|| = 1)

    전제: 절댓값이 가장 큰 고유값이 하나뿐이고(|λ1| > |λ2|),
    시작 벡터가 그 고유벡터 방향 성분을 조금이라도 가져야 한다.
    수렴 속도는 |λ2 / λ1|에 따라 정해진다.

    Args:
        matrix (np.ndarray): shape (n, n) 정사각 행렬.
        initial_vector (np.ndarray | None): shape (n,) 시작 벡터.
            None이면 np.random.rand로 만든다(시드는 호출 쪽에서 고정).
        max_iterations (int): 최대 반복 횟수.
        tolerance (float): 연속한 고유값 추정의 차이가 이보다 작으면 멈춘다.

    Returns:
        dict: eigenvalue(float), eigenvector(shape (n,), 길이 1),
        iterations(int), converged(bool), history(고유값 추정 list).
    """
    size = matrix.shape[0]
    if initial_vector is None:
        initial_vector = np.random.rand(size)
    vector = initial_vector / np.linalg.norm(initial_vector)
    eigenvalue = vector @ matrix @ vector
    history = [eigenvalue]

    for iteration in range(1, max_iterations + 1):
        next_vector = matrix @ vector
        vector = next_vector / np.linalg.norm(next_vector)
        new_eigenvalue = vector @ matrix @ vector
        history.append(new_eigenvalue)
        if abs(new_eigenvalue - eigenvalue) < tolerance:
            return {"eigenvalue": new_eigenvalue,
                    "eigenvector": _fix_sign(vector),
                    "iterations": iteration, "converged": True,
                    "history": history}
        eigenvalue = new_eigenvalue

    return {"eigenvalue": eigenvalue, "eigenvector": _fix_sign(vector),
            "iterations": max_iterations, "converged": False,
            "history": history}


def _fix_sign(vector):
    """고유벡터의 부호를 정한다: 절댓값이 가장 큰 성분이 양수가 되게.

    v와 −v는 같은 고유벡터이므로 비교할 때 부호를 맞춰 둔다.
    """
    largest_index = np.argmax(np.abs(vector))
    if vector[largest_index] < 0:
        return -vector
    return vector


def compare_with_numpy_eig(matrix, power_result):
    """[검증 전용] Power Iteration 결과를 np.linalg.eig와 비교한다.

    오차 정의
        고유값: |λ_power − λ_eig| / |λ_eig| × 100 (%)
        고유벡터: 1 − |v_power · v_eig| (같은 방향이면 0)

    Returns:
        dict: eig_eigenvalue, eig_eigenvector, eigenvalue_error_percent,
        vector_mismatch, passed(5% 이내).
    """
    eigenvalues, eigenvectors = np.linalg.eig(matrix)
    # Power Iteration이 찾는 것은 '절댓값'이 가장 큰 고유값이다.
    dominant_index = np.argmax(np.abs(eigenvalues))
    eig_value = np.real(eigenvalues[dominant_index])
    eig_vector = _fix_sign(np.real(eigenvectors[:, dominant_index]))
    error_percent = (abs(power_result["eigenvalue"] - eig_value)
                     / abs(eig_value) * 100)
    vector_mismatch = 1 - abs(power_result["eigenvector"] @ eig_vector)
    return {"eig_eigenvalue": eig_value, "eig_eigenvector": eig_vector,
            "eigenvalue_error_percent": error_percent,
            "vector_mismatch": vector_mismatch,
            "passed": error_percent <= EIGEN_TOLERANCE_PERCENT}


def plot_power_iteration(matrix, power_result, save_path=None):
    """고유값 추정의 수렴 과정과 고유벡터 방향을 그린다.

    왼쪽: 반복마다 고유값 추정. 오른쪽: 단위 원과 변환된 원, 고유벡터.
    고유벡터 방향의 점은 변환 후에도 같은 직선 위에 남는다.

    Returns:
        matplotlib.figure.Figure
    """
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5))
    left.plot(power_result["history"], marker="o", markersize=3)
    left.set_xlabel("반복 횟수")
    left.set_ylabel("고유값 추정 λ (레일리 몫)")
    left.set_title(f"Power Iteration 수렴 ({power_result['iterations']}회)")
    left.grid(alpha=0.3)

    circle = make_unit_circle()
    right.plot(*circle, color="tab:blue", label="단위 원")
    right.plot(*apply_transform(matrix, circle), color="tab:red",
               label="A를 적용한 결과")
    vector = power_result["eigenvector"]
    eigenvalue = power_result["eigenvalue"]
    right.annotate("", xy=vector, xytext=(0, 0),
                   arrowprops={"arrowstyle": "->", "color": "tab:blue"})
    right.annotate("", xy=eigenvalue * vector, xytext=(0, 0),
                   arrowprops={"arrowstyle": "->", "color": "tab:red",
                               "linestyle": "--"})
    right.set_title(f"고유벡터 v는 방향 그대로, 길이만 λ={eigenvalue:.4f}배")
    right.set_aspect("equal")
    right.grid(alpha=0.3)
    right.legend(fontsize=8)
    fig.tight_layout()
    save_figure(fig, save_path)
    return fig


# ---------------------------------------------------------------------
# 3. SVD 이미지 압축
# ---------------------------------------------------------------------
def to_grayscale(rgb_image):
    """RGB 이미지를 밝기 가중합으로 흑백 이미지로 바꾼다.

    gray = 0.299·R + 0.587·G + 0.114·B

    Args:
        rgb_image (np.ndarray): shape (H, W, 3).

    Returns:
        np.ndarray: shape (H, W), float.
    """
    # (H, W, 3) @ (3,) → 마지막 축 3개를 가중합해서 (H, W)
    return rgb_image[..., :3].astype(float) @ GRAY_WEIGHTS


def center_crop_square(image):
    """가운데를 기준으로 짧은 변 길이의 정사각형을 잘라 낸다."""
    height, width = image.shape[:2]
    side = min(height, width)
    top = (height - side) // 2
    left = (width - side) // 2
    return image[top:top + side, left:left + side]


def downsample_by_block_mean(image, factor):
    """factor×factor 블록의 평균으로 이미지를 줄인다.

    (H, W) → (H/factor, factor, W/factor, factor)로 나눈 뒤
    블록 축(1, 3)을 평균 내면 (H/factor, W/factor)가 된다.
    """
    height, width = image.shape
    blocks = image.reshape(height // factor, factor,
                           width // factor, factor)
    return blocks.mean(axis=(1, 3))


def load_grayscale_square(image_path, size):
    """이미지를 읽어 size×size 흑백 배열(0~255)로 만든다.

    Args:
        image_path (str | Path): JPG/PNG 경로.
        size (int): 결과 한 변의 길이. 정사각형 한 변의 약수여야 한다.

    Returns:
        np.ndarray: shape (size, size), float, 범위 0~255.
    """
    image = plt.imread(image_path)   # 읽기만 Matplotlib, 변환은 NumPy
    if image.ndim == 3:
        image = to_grayscale(image)
    if image.max() <= 1.0:            # PNG는 0~1 실수로 읽힌다
        image = image * PIXEL_MAX
    square = center_crop_square(image)
    factor = square.shape[0] // size
    return downsample_by_block_mean(square[:size * factor,
                                           :size * factor], factor)


def svd_compress(image, k):
    """SVD 후 큰 특이값 k개만 남긴다(압축).

    X = U Σ V^T  →  U_k: (m, k), σ_k: (k,), Vt_k: (k, n)

    Args:
        image (np.ndarray): shape (m, n) 흑백 이미지.
        k (int): 남길 특이값 개수. min(m, n)보다 클 수 없다.

    Returns:
        tuple: (U_k, sigma_k, Vt_k).
    """
    max_rank = min(image.shape)
    if not 1 <= k <= max_rank:
        raise ValueError(f"k는 1 이상 {max_rank} 이하여야 합니다: {k}")
    # full_matrices=False: U (m, r), Vt (r, n)만 계산(r = min(m, n))
    u, sigma, vt = np.linalg.svd(image, full_matrices=False)
    return u[:, :k], sigma[:k], vt[:k, :]


def svd_reconstruct(u_k, sigma_k, vt_k):
    """압축된 세 조각으로 이미지를 복원한다: X_k = U_k diag(σ_k) Vt_k.

    U_k * σ_k는 브로드캐스팅으로 U_k의 j번째 열에 σ_j를 곱한다.
    (m, k) * (k,) → (m, k),  그 뒤 (m, k) @ (k, n) → (m, n)
    """
    return (u_k * sigma_k) @ vt_k


def compression_stats(image, k):
    """k-랭크 압축의 저장량과 복원 오차를 계산한다.

    저장할 숫자 수: k·(m + n + 1)   (U_k, σ_k, Vt_k)
    상대 오차: ||X − X_k||_F / ||X||_F

    Returns:
        dict: k, stored_values, original_values, storage_ratio,
        relative_error, energy_kept(Σσ_k² / Σσ²).
    """
    rows, cols = image.shape
    u_k, sigma_k, vt_k = svd_compress(image, k)
    restored = svd_reconstruct(u_k, sigma_k, vt_k)
    all_sigma = np.linalg.svd(image, compute_uv=False)
    stored_values = k * (rows + cols + 1)
    return {
        "k": k,
        "stored_values": stored_values,
        "original_values": rows * cols,
        "storage_ratio": stored_values / (rows * cols),
        "relative_error": (np.linalg.norm(image - restored)
                           / np.linalg.norm(image)),
        "energy_kept": np.sum(sigma_k ** 2) / np.sum(all_sigma ** 2),
    }


def plot_svd_comparison(image, ks, save_path=None):
    """원본과 k별 복원 이미지를 한 Figure에 나란히 그린다.

    Args:
        image (np.ndarray): shape (m, n) 흑백 이미지(0~255).
        ks (list[int]): 비교할 k 값들(예: [10, 50, 100]).
        save_path (str | Path | None): PNG 저장 경로.

    Returns:
        tuple: (fig, k별 compression_stats() 결과 list).
    """
    panel_count = len(ks) + 1
    fig, axes = plt.subplots(1, panel_count, figsize=(4 * panel_count, 4.4))
    axes[0].imshow(image, cmap="gray", vmin=0, vmax=PIXEL_MAX)
    axes[0].set_title(f"원본 {image.shape[0]}×{image.shape[1]}\n"
                      f"저장 숫자 {image.size:,}개")
    stats_list = []
    for ax, k in zip(axes[1:], ks):
        restored = svd_reconstruct(*svd_compress(image, k))
        stats = compression_stats(image, k)
        stats_list.append(stats)
        # 복원값이 0~255 밖으로 조금 나갈 수 있어 표시할 때만 자른다.
        ax.imshow(np.clip(restored, 0, PIXEL_MAX), cmap="gray",
                  vmin=0, vmax=PIXEL_MAX)
        ax.set_title(f"k = {k}\n저장 {stats['storage_ratio']:.1%}, "
                     f"오차 {stats['relative_error']:.2%}")
    for ax in axes:
        ax.axis("off")
    fig.tight_layout()
    # tight_layout 뒤에 위쪽 여백을 따로 줘야 큰 제목이 소제목과 겹치지 않는다.
    fig.suptitle("SVD 저랭크 근사로 이미지 압축·복원", y=1.04)
    save_figure(fig, save_path)
    return fig, stats_list


def plot_singular_values(image, ks, save_path=None):
    """특이값 크기와 누적 에너지 비율을 그린다(k 선택 근거)."""
    sigma = np.linalg.svd(image, compute_uv=False)
    cumulative_energy = np.cumsum(sigma ** 2) / np.sum(sigma ** 2)
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 4))
    left.semilogy(np.arange(1, sigma.size + 1), sigma)
    use_plain_log_labels(left)
    left.set_xlabel("특이값 순번")
    left.set_ylabel("특이값 σ (로그 눈금)")
    left.set_title("특이값은 앞쪽 몇 개가 압도적으로 크다")
    right.plot(np.arange(1, sigma.size + 1), cumulative_energy)
    for k in ks:
        right.axvline(k, linestyle=":", color="gray")
        right.annotate(f"k={k}: {cumulative_energy[k - 1]:.4f}",
                       (k, cumulative_energy[k - 1]), fontsize=8)
    right.set_xlabel("남긴 특이값 개수 k")
    right.set_ylabel("누적 에너지 Σσ_k² / Σσ²")
    right.set_title("k에 따른 누적 에너지")
    for ax in (left, right):
        ax.grid(alpha=0.3)
    fig.tight_layout()
    save_figure(fig, save_path)
    return fig
