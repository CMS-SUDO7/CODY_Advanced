"""그래프 공통 설정: 한글 글꼴과 PNG 저장.

세 모듈(linear_algebra, calculus, optimizer)과 두 노트북이 같은
글꼴·저장 방식을 쓰도록 한곳에 모았다. 계산은 하지 않는다.
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import FuncFormatter

# 운영체제마다 설치된 한글 글꼴 이름이 달라서 후보를 차례로 찾는다.
KOREAN_FONT_CANDIDATES = ["Malgun Gothic", "AppleGothic", "NanumGothic",
                          "Noto Sans CJK KR"]
SAVE_DPI = 120   # PNG 해상도. 문서에 넣기 충분하면서 파일이 크지 않은 값


def use_korean_font():
    """설치된 한글 글꼴을 찾아 Matplotlib 기본 글꼴로 정한다.

    Returns:
        str | None: 적용한 글꼴 이름. 후보가 하나도 없으면 None.
    """
    installed = {font.name for font in font_manager.fontManager.ttflist}
    chosen = None
    for font_name in KOREAN_FONT_CANDIDATES:
        if font_name in installed:
            chosen = font_name
            break
    if chosen is not None:
        plt.rcParams["font.family"] = chosen
    # 한글 글꼴은 유니코드 마이너스(−)가 없어 네모로 깨지므로 끈다.
    plt.rcParams["axes.unicode_minus"] = False
    return chosen


def use_plain_log_labels(ax, axis="y"):
    """로그 축 눈금을 '1e-05' 같은 일반 텍스트로 표시한다.

    기본 로그 눈금은 수식(10⁻⁵)으로 그려지는데, 이때 쓰는 마이너스
    기호가 한글 글꼴에 없어 네모로 깨진다. 일반 하이픈으로 바꾼다.
    """
    formatter = FuncFormatter(lambda value, _: f"{value:.0e}")
    target = ax.yaxis if axis == "y" else ax.xaxis
    target.set_major_formatter(formatter)


def save_figure(fig, save_path):
    """Figure를 PNG로 저장하고 저장 경로를 돌려준다.

    Args:
        fig (matplotlib.figure.Figure): 저장할 그림.
        save_path (str | Path | None): 저장 경로. None이면 저장하지 않는다.

    Returns:
        Path | None: 실제로 저장한 경로.
    """
    if save_path is None:
        return None
    path = Path(save_path)
    # outputs/ 폴더가 없을 때도 바로 실행되도록 부모 폴더를 만든다.
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=SAVE_DPI, bbox_inches="tight")
    return path
