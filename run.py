from __future__ import annotations

import argparse
import time
from pathlib import Path
import sys

# Cho phép import các file trong thư mục src
sys.path.append(str(Path(__file__).parent / "src"))

from common import read_solomon, list_instances, write_result
from algorithms import best_insertion_heuristic, greedy_nearest, ortools_vrptw


def main():
    parser = argparse.ArgumentParser(
        description="Chạy các thuật toán VRPTW trên bộ dữ liệu Solomon 25 qua GitHub"
    )

    parser.add_argument(
        "--algo",
        choices=["BIH", "GREEDY", "ORTOOLS"],
        required=True,
        help="Chọn thuật toán cần chạy: BIH, GREEDY hoặc ORTOOLS",
    )

    parser.add_argument(
        "--data",
        default="data/solomon_25",
        help="Đường dẫn thư mục chứa dữ liệu Solomon. Mặc định: data/solomon_25",
    )

    parser.add_argument(
        "--out",
        default="results",
        help="Thư mục lưu kết quả. Mặc định: results",
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=0,
        help="Số instance muốn chạy. Mặc định 0 nghĩa là chạy tất cả.",
    )

    parser.add_argument(
        "--time_limit",
        type=int,
        default=90,
        help="Giới hạn thời gian cho OR-Tools, tính theo giây trên mỗi instance. Mặc định: 90",
    )

    args = parser.parse_args()

    data_dir = Path(args.data)

    if not data_dir.exists():
        raise SystemExit(f"Không tìm thấy thư mục dữ liệu: {data_dir}")

    # limit = 0 nghĩa là chạy tất cả
    limit = None if args.limit == 0 else args.limit

    paths = list_instances(data_dir, limit)

    if not paths:
        raise SystemExit(f"Không tìm thấy file dữ liệu trong thư mục: {data_dir}")

    print("=" * 70)
    print(f"THUAT TOAN : {args.algo}")
    print(f"DU LIEU    : {data_dir}")
    print(f"SO INSTANCE: {len(paths)}")
    print(f"KET QUA    : {Path(args.out) / args.algo}")
    print("=" * 70)

    total_start = time.time()

    for idx, path in enumerate(paths, start=1):
        inst = read_solomon(path)

        t0 = time.time()

        if args.algo == "BIH":
            routes = best_insertion_heuristic(inst)
        elif args.algo == "GREEDY":
            routes = greedy_nearest(inst)
        elif args.algo == "ORTOOLS":
            routes = ortools_vrptw(inst, args.time_limit)
        else:
            raise ValueError(f"Thuật toán không hợp lệ: {args.algo}")

        runtime = time.time() - t0

        out_dir = Path(args.out) / args.algo
        write_result(out_dir, inst, args.algo, routes, runtime)

        print(
            f"{idx:02d}/{len(paths):02d} | "
            f"{args.algo:7s} | "
            f"{inst.name:6s} | "
            f"routes={len(routes):3d} | "
            f"time={runtime:8.2f}s | "
            f"saved={out_dir}"
        )

    total_runtime = time.time() - total_start

    print("=" * 70)
    print(f"DA CHAY XONG {len(paths)} INSTANCE")
    print(f"THOI GIAN TONG: {total_runtime:.2f} giay")
    print(f"KET QUA LUU TAI: {Path(args.out) / args.algo}")
    print("=" * 70)


if __name__ == "__main__":
    main()