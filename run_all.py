"""Chạy toàn bộ bài làm và lưu kết quả thực tế vào results/.

    python run_all.py

1. Bài 1: tạo task1/output/{clean.csv, excluded.csv, summary.json}.
2. Bài 2 & 3: chạy v1/v2 trên file mẫu và file ví dụ biên, lưu output JSON.
3. Chạy toàn bộ kiểm thử, lưu log.
Exit code khác 0 nếu có bước nào lỗi.
"""
import datetime
import os
import platform
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(ROOT, "results")


def run(cmd, stdout_file=None, stdin_file=None):
    stdin = open(os.path.join(ROOT, stdin_file), encoding="utf-8") if stdin_file else None
    try:
        p = subprocess.run([sys.executable, *cmd], cwd=ROOT, stdin=stdin, capture_output=True,
                           text=True, encoding="utf-8")
    finally:
        if stdin:
            stdin.close()
    if stdout_file:
        with open(os.path.join(RESULTS, stdout_file), "w", encoding="utf-8", newline="\n") as f:
            f.write(p.stdout)
    shown = " ".join(cmd) + (f" < {stdin_file}" if stdin_file else "")
    print(f"[{'OK' if p.returncode == 0 else 'FAIL'}] python {shown}" + (f"  ->  results/{stdout_file}" if stdout_file else ""))
    return p


def main():
    os.makedirs(RESULTS, exist_ok=True)
    failed = False

    p = run(["task1/clean_orders.py"], "task1_run.txt")
    failed |= p.returncode != 0

    for version in ("v1", "v2"):
        script = f"checkout/checkout_{version}.py"
        p = run([script, f"data/sample_{version}.json"], f"sample_{version}_output.json")
        failed |= p.returncode != 0
        p = run([script], f"examples_{version}_output.json", stdin_file=f"data/examples_{version}.json")
        failed |= p.returncode != 0

    p = run(["-m", "unittest", "discover", "-s", "tests", "-v"])
    header = (f"# Chạy lúc {datetime.datetime.now():%Y-%m-%d %H:%M:%S}, "
              f"Python {platform.python_version()} trên {platform.system()} {platform.release()}\n"
              f"# Lệnh: python -m unittest discover -s tests -v\n\n")
    with open(os.path.join(RESULTS, "test_run.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(header + p.stderr + p.stdout)
    print("       ->  results/test_run.txt: " + (p.stderr.strip().splitlines() or ["?"])[-1])
    failed |= p.returncode != 0

    print("\nTẤT CẢ ĐỀU OK" if not failed else "\nCÓ BƯỚC LỖI, xem chi tiết ở trên")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
