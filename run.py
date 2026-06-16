from __future__ import annotations
import argparse, time
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent / 'src'))
from common import read_solomon, list_instances, write_result
from algorithms import best_insertion_heuristic, greedy_nearest, ortools_vrptw


def main():
    p = argparse.ArgumentParser(description='Ví dụ 3 máy cùng chạy VRPTW qua GitHub')
    p.add_argument('--algo', choices=['BIH','GREEDY','ORTOOLS'], required=True)
    p.add_argument('--data', default='data/solomon_25')
    p.add_argument('--out', default='results')
    p.add_argument('--limit', type=int, default=3, help='Chạy thử bao nhiêu instance. Đổi 0 để chạy tất cả.')
    p.add_argument('--time_limit', type=int, default=10, help='Giới hạn giây cho OR-Tools / mỗi instance')
    args = p.parse_args()

    paths = list_instances(args.data, None if args.limit == 0 else args.limit)
    if not paths:
        raise SystemExit(f'Không tìm thấy file .txt trong {args.data}')

    for path in paths:
        inst = read_solomon(path)
        t0 = time.time()
        if args.algo == 'BIH':
            routes = best_insertion_heuristic(inst)
        elif args.algo == 'GREEDY':
            routes = greedy_nearest(inst)
        else:
            routes = ortools_vrptw(inst, args.time_limit)
        runtime = time.time() - t0
        out_dir = Path(args.out) / args.algo
        write_result(out_dir, inst, args.algo, routes, runtime)
        print(f'{args.algo:7s} | {inst.name:5s} | routes={len(routes):2d} | saved={out_dir}')

if __name__ == '__main__':
    main()
