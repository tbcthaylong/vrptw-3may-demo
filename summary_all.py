from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


ALGORITHMS = ["BIH", "GREEDY", "ORTOOLS"]


# ============================================================
# 1. ĐỌC KẾT QUẢ
# ============================================================

def read_result_file(file_path: Path):
    """
    Đọc file kết quả .csv.
    """
    try:
        if file_path.suffix.lower() == ".csv":
            df = pd.read_csv(file_path)
            return df
    except Exception as e:
        print(f"Không đọc được file {file_path}: {e}")

    return None


def collect_results(results_root: Path):
    """
    Gom toàn bộ kết quả từ:
    results/BIH/
    results/GREEDY/
    results/ORTOOLS/
    """
    all_data = []

    for algo in ALGORITHMS:
        algo_folder = results_root / algo

        if not algo_folder.exists():
            print(f"Không thấy thư mục: {algo_folder}")
            continue

        csv_files = list(algo_folder.rglob("*.csv"))

        if not csv_files:
            print(f"Không có file CSV trong: {algo_folder}")
            continue

        for file in csv_files:
            df = read_result_file(file)

            if df is None or df.empty:
                continue

            if "algorithm" not in df.columns:
                df["algorithm"] = algo

            if "instance" not in df.columns:
                df["instance"] = file.stem

            df["source_file"] = str(file)

            all_data.append(df)

    if not all_data:
        return pd.DataFrame()

    return pd.concat(all_data, ignore_index=True)


def standardize_columns(df: pd.DataFrame):
    """
    Chuẩn hóa tên cột để tránh mỗi chương trình đặt tên khác nhau.
    """

    rename_map = {
        "Algorithm": "algorithm",
        "algo": "algorithm",
        "Instance": "instance",
        "name": "instance",

        "vehicles_used": "vehicles",
        "num_vehicles": "vehicles",
        "vehicle_count": "vehicles",
        "n_vehicles": "vehicles",
        "Vehicles": "vehicles",

        "total_distance": "distance",
        "Distance": "distance",
        "dist": "distance",
        "cost": "distance",

        "time": "runtime",
        "runtime_seconds": "runtime",
        "Runtime": "runtime",
        "run_time": "runtime",

        "X": "x",
        "Y": "y",
        "coord_x": "x",
        "coord_y": "y",
        "latitude": "lat",
        "longitude": "lon",

        "vehicle": "route",
        "vehicle_id": "route",
        "route_id": "route",
        "truck": "route",

        "customer": "node",
        "customer_id": "node",
        "node_id": "node",
        "id": "node",

        "order": "seq",
        "sequence": "seq",
        "position": "seq",
    }

    df = df.rename(columns=rename_map)

    if "instance" not in df.columns:
        df["instance"] = ""

    if "algorithm" not in df.columns:
        df["algorithm"] = ""

    if "vehicles" not in df.columns:
        df["vehicles"] = None

    if "distance" not in df.columns:
        df["distance"] = None

    if "runtime" not in df.columns:
        df["runtime"] = None

    return df


# ============================================================
# 2. TẠO BẢNG TỔNG HỢP
# ============================================================

def create_summary(df: pd.DataFrame, output_folder: Path):
    output_folder.mkdir(parents=True, exist_ok=True)

    df = standardize_columns(df)

    detail_cols = ["instance", "algorithm", "vehicles", "distance", "runtime"]

    if "source_file" in df.columns:
        detail_cols.append("source_file")

    detail_df = df[detail_cols].copy()

    for col in ["vehicles", "distance", "runtime"]:
        detail_df[col] = pd.to_numeric(detail_df[col], errors="coerce")

    detail_file = output_folder / "summary_detail.csv"
    detail_df.to_csv(detail_file, index=False, encoding="utf-8-sig")
    print(f"Đã lưu file chi tiết: {detail_file}")

    summary_df = (
        detail_df
        .groupby("algorithm", as_index=False)
        .agg(
            instances=("instance", "count"),
            avg_vehicles=("vehicles", "mean"),
            avg_distance=("distance", "mean"),
            avg_runtime=("runtime", "mean"),
            min_distance=("distance", "min"),
            max_distance=("distance", "max"),
        )
    )

    summary_file = output_folder / "summary_by_algorithm.csv"
    summary_df.to_csv(summary_file, index=False, encoding="utf-8-sig")
    print(f"Đã lưu file tổng hợp theo thuật toán: {summary_file}")

    pivot_distance = detail_df.pivot_table(
        index="instance",
        columns="algorithm",
        values="distance",
        aggfunc="first"
    ).reset_index()

    pivot_distance_file = output_folder / "compare_distance_by_instance.csv"
    pivot_distance.to_csv(pivot_distance_file, index=False, encoding="utf-8-sig")
    print(f"Đã lưu file so sánh quãng đường: {pivot_distance_file}")

    pivot_vehicles = detail_df.pivot_table(
        index="instance",
        columns="algorithm",
        values="vehicles",
        aggfunc="first"
    ).reset_index()

    pivot_vehicles_file = output_folder / "compare_vehicles_by_instance.csv"
    pivot_vehicles.to_csv(pivot_vehicles_file, index=False, encoding="utf-8-sig")
    print(f"Đã lưu file so sánh số xe: {pivot_vehicles_file}")

    print("\n===== TỔNG HỢP THEO THUẬT TOÁN =====")
    print(summary_df)

    return detail_df, summary_df, pivot_distance, pivot_vehicles


# ============================================================
# 3. VẼ BIỂU ĐỒ THỐNG KÊ
# ============================================================

def save_bar_chart(summary_df: pd.DataFrame, x_col: str, y_col: str, title: str, ylabel: str, output_file: Path):
    plt.figure(figsize=(8, 5))
    plt.bar(summary_df[x_col], summary_df[y_col])
    plt.title(title)
    plt.xlabel("Thuật toán")
    plt.ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(output_file, dpi=300)
    plt.close()
    print(f"Đã vẽ biểu đồ: {output_file}")


def save_line_chart_by_instance(pivot_df: pd.DataFrame, title: str, ylabel: str, output_file: Path):
    if pivot_df.empty:
        return

    plt.figure(figsize=(12, 6))

    x = range(len(pivot_df["instance"]))

    for algo in ALGORITHMS:
        if algo in pivot_df.columns:
            plt.plot(x, pivot_df[algo], marker="o", label=algo)

    plt.title(title)
    plt.xlabel("Instance")
    plt.ylabel(ylabel)
    plt.xticks(x, pivot_df["instance"], rotation=90)
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_file, dpi=300)
    plt.close()
    print(f"Đã vẽ biểu đồ: {output_file}")


def save_boxplot(detail_df: pd.DataFrame, value_col: str, title: str, ylabel: str, output_file: Path):
    data = []
    labels = []

    for algo in ALGORITHMS:
        temp = detail_df[detail_df["algorithm"] == algo][value_col].dropna()
        if not temp.empty:
            data.append(temp)
            labels.append(algo)

    if not data:
        return

    plt.figure(figsize=(8, 5))
    plt.boxplot(data, tick_labels=labels)
    plt.title(title)
    plt.xlabel("Thuật toán")
    plt.ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(output_file, dpi=300)
    plt.close()
    print(f"Đã vẽ biểu đồ: {output_file}")


def create_all_charts(detail_df: pd.DataFrame, summary_df: pd.DataFrame, pivot_distance: pd.DataFrame, pivot_vehicles: pd.DataFrame, chart_folder: Path):
    chart_folder.mkdir(parents=True, exist_ok=True)

    save_bar_chart(
        summary_df,
        "algorithm",
        "avg_vehicles",
        "So sánh số xe trung bình",
        "Số xe trung bình",
        chart_folder / "bar_avg_vehicles.png"
    )

    save_bar_chart(
        summary_df,
        "algorithm",
        "avg_distance",
        "So sánh quãng đường trung bình",
        "Quãng đường trung bình",
        chart_folder / "bar_avg_distance.png"
    )

    save_bar_chart(
        summary_df,
        "algorithm",
        "avg_runtime",
        "So sánh thời gian chạy trung bình",
        "Thời gian chạy trung bình",
        chart_folder / "bar_avg_runtime.png"
    )

    save_line_chart_by_instance(
        pivot_distance,
        "So sánh quãng đường theo từng instance",
        "Quãng đường",
        chart_folder / "line_distance_by_instance.png"
    )

    save_line_chart_by_instance(
        pivot_vehicles,
        "So sánh số xe theo từng instance",
        "Số xe",
        chart_folder / "line_vehicles_by_instance.png"
    )

    save_boxplot(
        detail_df,
        "distance",
        "Phân bố quãng đường theo thuật toán",
        "Quãng đường",
        chart_folder / "boxplot_distance.png"
    )

    save_boxplot(
        detail_df,
        "vehicles",
        "Phân bố số xe theo thuật toán",
        "Số xe",
        chart_folder / "boxplot_vehicles.png"
    )


# ============================================================
# 4. VẼ TUYẾN XE
# ============================================================

def looks_like_route_file(df: pd.DataFrame):
    """
    Một file có thể vẽ tuyến nếu có:
    - tọa độ x, y
    - route hoặc vehicle
    - seq hoặc thứ tự điểm
    """
    df = standardize_columns(df)

    has_xy = "x" in df.columns and "y" in df.columns
    has_route = "route" in df.columns
    has_seq = "seq" in df.columns

    return has_xy and has_route and has_seq


def plot_route_file(file_path: Path, algo: str, output_folder: Path):
    """
    Vẽ tuyến xe từ một file csv.

    File cần có tối thiểu các cột:
    instance, route, seq, x, y

    Hoặc các tên tương đương:
    vehicle_id, route_id, order, sequence, coord_x, coord_y...
    """
    df = read_result_file(file_path)

    if df is None or df.empty:
        return False

    df = standardize_columns(df)

    if not looks_like_route_file(df):
        return False

    if "instance" in df.columns:
        instance_name = str(df["instance"].iloc[0])
    else:
        instance_name = file_path.stem

    df["x"] = pd.to_numeric(df["x"], errors="coerce")
    df["y"] = pd.to_numeric(df["y"], errors="coerce")
    df["seq"] = pd.to_numeric(df["seq"], errors="coerce")

    df = df.dropna(subset=["x", "y", "seq", "route"])

    if df.empty:
        return False

    output_folder.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(8, 8))

    for route_id, route_df in df.groupby("route"):
        route_df = route_df.sort_values("seq")
        plt.plot(route_df["x"], route_df["y"], marker="o", linewidth=1, markersize=3, label=f"Xe {route_id}")

    plt.title(f"Tuyến xe - {algo} - {instance_name}")
    plt.xlabel("Tọa độ X")
    plt.ylabel("Tọa độ Y")
    plt.axis("equal")

    if df["route"].nunique() <= 12:
        plt.legend(fontsize=7)

    plt.tight_layout()

    safe_instance = instance_name.replace("/", "_").replace("\\", "_").replace(":", "_")
    output_file = output_folder / f"{algo}_{safe_instance}_routes.png"

    plt.savefig(output_file, dpi=300)
    plt.close()

    print(f"Đã vẽ tuyến xe: {output_file}")
    return True


def create_route_plots(results_root: Path, route_output_folder: Path):
    """
    Quét toàn bộ file csv trong results/BIH, results/GREEDY, results/ORTOOLS.
    File nào có đủ x, y, route, seq thì tự động vẽ tuyến.
    """
    total_plots = 0

    for algo in ALGORITHMS:
        algo_folder = results_root / algo

        if not algo_folder.exists():
            continue

        csv_files = list(algo_folder.rglob("*.csv"))

        algo_route_folder = route_output_folder / algo

        for file in csv_files:
            ok = plot_route_file(file, algo, algo_route_folder)
            if ok:
                total_plots += 1

    if total_plots == 0:
        print("\nChưa vẽ được tuyến xe.")
        print("Lý do thường gặp: file kết quả chưa có đủ các cột x, y, route, seq.")
        print("Muốn vẽ tuyến xe, mỗi file route nên có dạng:")
        print("instance,algorithm,route,seq,node,x,y")
    else:
        print(f"\nĐã vẽ tổng cộng {total_plots} hình tuyến xe.")


# ============================================================
# 5. HÀM MAIN
# ============================================================

def main():
    project_root = Path(__file__).parent
    results_root = project_root / "results"
    output_folder = project_root / "summary_results"
    chart_folder = output_folder / "charts"
    route_output_folder = output_folder / "route_plots"

    print("Đang đọc kết quả từ thư mục:", results_root)

    df = collect_results(results_root)

    if df.empty:
        print("Không tìm thấy dữ liệu kết quả.")
        print("Kiểm tra lại cấu trúc thư mục:")
        print("results/BIH/")
        print("results/GREEDY/")
        print("results/ORTOOLS/")
        return

    detail_df, summary_df, pivot_distance, pivot_vehicles = create_summary(df, output_folder)

    print("\nĐang vẽ các biểu đồ thống kê...")
    create_all_charts(detail_df, summary_df, pivot_distance, pivot_vehicles, chart_folder)

    print("\nĐang vẽ hình tuyến xe nếu có dữ liệu tọa độ...")
    create_route_plots(results_root, route_output_folder)

    print("\nHOÀN THÀNH.")
    print(f"Kết quả tổng hợp nằm trong thư mục: {output_folder}")


if __name__ == "__main__":
    main()