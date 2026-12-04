"""Chạy toàn bộ bài làm và lưu kết quả vào thư mục output/ của từng bài.

    python run_all.py

1. Bài 1: tạo task1/output/{clean.csv, excluded.csv, summary.json}.
2. Bài 2 & 3: chạy v1/v2 trên file mẫu và file ví dụ biên, lưu output JSON.
3. Chạy toàn bộ kiểm thử, lưu log vào tests/test_run.txt.
Exit code khác 0 nếu có bước nào lỗi.
"""
import datetime
import os
import platform
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
TEST_LOG = "tests/test_run.txt"


def run(cmd, stdout_file=None, stdin_file=None):
    stdin = open(os.path.join(ROOT, stdin_file), encoding="utf-8") if stdin_file else None
    try:
        p = subprocess.run([sys.executable, *cmd], cwd=ROOT, stdin=stdin, capture_output=True,
                           text=True, encoding="utf-8")
    finally:
        if stdin:
            stdin.close()
    if stdout_file:
        output_path = os.path.join(ROOT, stdout_file)
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(p.stdout)
    shown = " ".join(cmd) + (f" < {stdin_file}" if stdin_file else "")
    print(f"[{'OK' if p.returncode == 0 else 'FAIL'}] python {shown}" + (f"  ->  {stdout_file}" if stdout_file else ""))
    return p


def main():
    failed = False

    p = run(
        ["task1/clean_orders.py", "task1/input/orders.csv", "task1/output"],
        "task1/output/task1_run.txt",
    )
    failed |= p.returncode != 0

    for task, version in (("task2", "v1"), ("task3", "v2")):
        script = f"{task}/checkout_{version}.py"
        p = run(
            [script, f"{task}/input/sample_{version}.json"],
            f"{task}/output/sample_{version}_output.json",
        )
        failed |= p.returncode != 0
        p = run(
            [script],
            f"{task}/output/examples_{version}_output.json",
            stdin_file=f"{task}/input/examples_{version}.json",
        )
        failed |= p.returncode != 0

    p = run(["-m", "unittest", "discover", "-s", "tests", "-v"])
    header = (f"# Chạy lúc {datetime.datetime.now():%Y-%m-%d %H:%M:%S}, "
              f"Python {platform.python_version()} trên {platform.system()} {platform.release()}\n"
              f"# Lệnh: python -m unittest discover -s tests -v\n\n")
    with open(os.path.join(ROOT, TEST_LOG), "w", encoding="utf-8", newline="\n") as f:
        f.write(header + p.stderr + p.stdout)
    print(f"       ->  {TEST_LOG}: " + (p.stderr.strip().splitlines() or ["?"])[-1])
    failed |= p.returncode != 0

    print("\nTẤT CẢ ĐỀU OK" if not failed else "\nCÓ BƯỚC LỖI, xem chi tiết ở trên")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
