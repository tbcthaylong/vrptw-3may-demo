# Ví dụ GitHub: 3 máy cùng chạy VRPTW trên Solomon 25

Mục tiêu: 3 máy dùng chung một kho GitHub, cùng dữ liệu, cùng mã nguồn, nhưng mỗi máy chạy một thuật toán khác nhau:

- Máy 1: BIH làm nghiệm nền.
- Máy 2: GREEDY / tham lam.
- Máy 3: OR-Tools.

Dữ liệu mẫu nằm trong `data/solomon_25`.

---

## 1. Tạo repo trên GitHub

Trên GitHub tạo repo, ví dụ:

```text
vrptw-github-3may-demo
```

Chọn Public hoặc Private đều được.

---

## 2. Máy chính đẩy project lên GitHub lần đầu

Mở VS Code tại thư mục project, mở Terminal và chạy:

```bash
git init
git add .
git commit -m "Khoi tao vi du 3 may chay VRPTW"
git branch -M main
git remote add origin https://github.com/TEN_TAI_KHOAN/vrptw-github-3may-demo.git
git push -u origin main
```

Thay `TEN_TAI_KHOAN` bằng tài khoản GitHub của thầy/cô.

---

## 3. Cả 3 máy clone về VS Code

Trên mỗi máy:

```bash
git clone https://github.com/TEN_TAI_KHOAN/vrptw-github-3may-demo.git
cd vrptw-github-3may-demo
python -m venv .venv
```

Kích hoạt môi trường:

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Cài thư viện:

```bash
pip install -r requirements.txt
```

Nếu chỉ chạy BIH hoặc GREEDY thì không bắt buộc cần OR-Tools, nhưng nên cài giống nhau để công bằng môi trường.

---

## 4. Phân công 3 máy chạy

### Máy 1 chạy BIH nền

```bash
python run.py --algo BIH --limit 0
```

Kết quả lưu tại:

```text
results/BIH/
```

Đẩy kết quả lên GitHub:

```bash
git pull
git add results/BIH
git commit -m "May 1: ket qua BIH"
git push
```

### Máy 2 chạy tham lam GREEDY

```bash
python run.py --algo GREEDY --limit 0
```

Kết quả lưu tại:

```text
results/GREEDY/
```

Đẩy kết quả lên GitHub:

```bash
git pull
git add results/GREEDY
git commit -m "May 2: ket qua GREEDY"
git push
```

### Máy 3 chạy OR-Tools

```bash
python run.py --algo ORTOOLS --limit 0 --time_limit 10
```

Kết quả lưu tại:

```text
results/ORTOOLS/
```

Đẩy kết quả lên GitHub:

```bash
git pull
git add results/ORTOOLS
git commit -m "May 3: ket qua ORTOOLS"
git push
```

---

## 5. Chạy thử nhanh trước khi chạy tất cả

Mỗi máy có thể chạy thử 3 instance đầu:

```bash
python run.py --algo BIH --limit 3
python run.py --algo GREEDY --limit 3
python run.py --algo ORTOOLS --limit 3 --time_limit 5
```

---

## 6. Nguyên tắc tránh đụng file khi 3 máy cùng làm

Mỗi máy chỉ ghi vào một thư mục riêng:

```text
results/BIH      do máy 1 ghi
results/GREEDY   do máy 2 ghi
results/ORTOOLS  do máy 3 ghi
```

Trước khi `git push`, luôn chạy:

```bash
git pull
```

Sau đó mới:

```bash
git add results/TEN_THUAT_TOAN
git commit -m "..."
git push
```

---

## 7. Ý nghĩa dùng GitHub trong ví dụ này

GitHub không phải để chạy thuật toán trực tiếp trên 3 máy. GitHub đóng vai trò:

1. Lưu chung mã nguồn.
2. Lưu chung bộ dữ liệu.
3. Lưu kết quả riêng của từng máy.
4. Giúp kiểm tra lịch sử ai chạy thuật toán nào, ngày nào, commit nào.

Ba máy vẫn chạy bằng Python trong VS Code, sau đó đẩy kết quả về cùng một repo.
