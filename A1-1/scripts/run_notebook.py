"""분석 노트북을 처음부터 끝까지 실행하고 실행 기록을 남긴다.

실행 방법 (A1-1 폴더에서)
    .venv\\Scripts\\python scripts\\run_notebook.py          # 캐시 사용
    .venv\\Scripts\\python scripts\\run_notebook.py --fresh  # 캐시 삭제 후

nbconvert로 notebooks/analysis_report.ipynb를 새 커널에서 실행해 결과를
노트북에 저장하고, 실행 증거를 outputs/run_log.txt에 기록한다.
기록 내용: 실행 시각·소요 시간, Python·라이브러리 버전, nbconvert 출력,
코드 셀 실행 수·오류 수, 오래 걸린 셀, 이번 실행에서 저장된 그림,
핵심 결과 수치.
"""

import json
import platform
import shutil
import subprocess
import sys
import time
from datetime import datetime
from importlib.metadata import version
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
NOTEBOOK = PROJECT_ROOT / "notebooks" / "analysis_report.ipynb"
CACHE_DIR = PROJECT_ROOT / "data" / "processed"
FIGURE_DIR = PROJECT_ROOT / "outputs" / "figures"
LOG_PATH = PROJECT_ROOT / "outputs" / "run_log.txt"
TIMEOUT_SECONDS = 900                 # 셀 하나가 이보다 오래 걸리면 실패
PACKAGES = ["numpy", "pandas", "matplotlib", "seaborn", "nbconvert",
            "ipykernel"]
# 노트북 출력 중 실행 결과를 증명하는 줄의 시작 문구
KEY_OUTPUT_PREFIXES = ["구매 행 수:", "고객 수:", "상품 수:", "최대 차이:",
                       "F 점수별 고객 수:", "1회 구매 고객 비율:",
                       "상위 10% 고객의 구매 금액 비중:"]
SLOW_CELL_COUNT = 5                   # 기록할 오래 걸린 셀 수


def run_nbconvert():
    """nbconvert로 노트북을 실행하고 (반환 코드, 출력 문자열)을 준다."""
    command = [sys.executable, "-m", "nbconvert", "--to", "notebook",
               "--execute", "--inplace",
               f"--ExecutePreprocessor.timeout={TIMEOUT_SECONDS}",
               NOTEBOOK.name]
    # 노트북은 notebooks/ 폴더에서 실행된다는 전제로 경로를 잡는다.
    result = subprocess.run(command, cwd=NOTEBOOK.parent,
                            capture_output=True, text=True,
                            encoding="utf-8", errors="replace")
    return result.returncode, result.stdout + result.stderr


def parse_timestamp(text):
    """노트북 메타데이터의 ISO 시각 문자열을 datetime으로 바꾼다."""
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def summarize_cells(notebook):
    """코드 셀별 실행 여부·오류·소요 시간과 핵심 출력 줄을 모은다."""
    code_cells = []
    key_lines = []
    for position, cell in enumerate(notebook["cells"], start=1):
        if cell["cell_type"] != "code":
            continue
        errors = [output for output in cell["outputs"]
                  if output["output_type"] == "error"
                  or output.get("name") == "stderr"]
        timing = cell["metadata"].get("execution", {})
        seconds = None
        if "iopub.execute_input" in timing:
            start = parse_timestamp(timing["iopub.execute_input"])
            end = parse_timestamp(timing["iopub.status.idle"])
            seconds = (end - start).total_seconds()
        code_cells.append({"position": position,
                           "executed": cell["execution_count"] is not None,
                           "errors": len(errors), "seconds": seconds})

        for output in cell["outputs"]:
            if output.get("name") != "stdout":
                continue
            for line in "".join(output["text"]).splitlines():
                if line.startswith(tuple(KEY_OUTPUT_PREFIXES)):
                    key_lines.append(f"[셀 {position}] {line}")
    return code_cells, key_lines


def list_new_figures(started_at):
    """이번 실행 시작 이후 저장된 그림 파일 목록을 만든다."""
    figures = []
    for path in sorted(FIGURE_DIR.glob("*.png")):
        modified = path.stat().st_mtime
        if modified >= started_at:
            saved_at = datetime.fromtimestamp(modified).strftime("%H:%M:%S")
            size_kb = path.stat().st_size / 1000
            figures.append(f"{path.name} ({size_kb:.0f} KB, {saved_at})")
    return figures


def build_log(info):
    """기록할 내용을 사람이 읽기 쉬운 텍스트로 만든다."""
    cells = info["cells"]
    cache_note = ("예 (--fresh, 사진 3,000장을 새로 읽음)" if info["fresh"]
                  else "아니오 (data/processed 캐시 사용)")
    timed = [cell for cell in cells if cell["seconds"] is not None]
    slowest = sorted(timed, key=lambda cell: cell["seconds"],
                     reverse=True)[:SLOW_CELL_COUNT]
    lines = [
        "A1-1 분석 노트북 실행 기록",
        "=" * 40,
        f"노트북      : {NOTEBOOK.relative_to(PROJECT_ROOT)}",
        f"실행 시작   : {info['started']}",
        f"실행 종료   : {info['finished']}",
        f"소요 시간   : {info['elapsed']:.1f}초",
        f"캐시 삭제   : {cache_note}",
        f"반환 코드   : {info['returncode']} (0이면 성공)",
        f"환경        : Python {platform.python_version()}, "
        f"{platform.system()} {platform.release()}",
        "라이브러리  : " + ", ".join(f"{name} {version(name)}"
                                for name in PACKAGES),
        "",
        f"코드 셀     : {len(cells)}개 중 "
        f"{sum(cell['executed'] for cell in cells)}개 실행, "
        f"오류·stderr 출력 {sum(cell['errors'] for cell in cells)}건",
        "오래 걸린 셀 (전체 셀 기준 위치):",
    ]
    lines += [f"  셀 {cell['position']:>2}: {cell['seconds']:.2f}초"
              for cell in slowest]
    lines += ["", f"이번 실행에서 저장된 그림: {len(info['figures'])}개"]
    lines += [f"  {name}" for name in info["figures"]]
    lines += ["", "핵심 결과 출력:"]
    lines += [f"  {line}" for line in info["key_lines"]]
    lines += ["", "nbconvert 출력:", info["nbconvert_output"].strip()]
    return "\n".join(lines) + "\n"


def main():
    fresh = "--fresh" in sys.argv
    if fresh and CACHE_DIR.exists():
        shutil.rmtree(CACHE_DIR)

    started_at = time.time()
    started = datetime.now().astimezone().isoformat(timespec="seconds")
    returncode, nbconvert_output = run_nbconvert()
    elapsed = time.time() - started_at
    finished = datetime.now().astimezone().isoformat(timespec="seconds")

    notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    cells, key_lines = summarize_cells(notebook)
    log_text = build_log({
        "started": started, "finished": finished, "elapsed": elapsed,
        "fresh": fresh, "returncode": returncode, "cells": cells,
        "key_lines": key_lines, "figures": list_new_figures(started_at),
        "nbconvert_output": nbconvert_output,
    })
    LOG_PATH.write_text(log_text, encoding="utf-8")
    print(log_text)

    has_errors = any(cell["errors"] for cell in cells)
    if returncode != 0 or has_errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
