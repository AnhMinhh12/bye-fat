# 🩺 Hệ Chuyên gia Chẩn đoán Béo phì

Ứng dụng Streamlit mô phỏng hệ chuyên gia chẩn đoán mức độ béo phì dựa trên **suy diễn lùi** và **suy diễn tiến**, kết hợp đồ thị FPG/RPG.

---

## 📁 Cấu trúc dự án

```
bai béo/
├── app.py                        # Entry point – chạy ứng dụng
├── knowledge_base.py             # Tập luật, hằng số, hàm phân tích luật
├── requirements.txt              # Danh sách thư viện
│
├── logic/                        # Module xử lý logic suy diễn
│   ├── fpg_builder.py            # Xây đồ thị FPG + tính khoảng cách
│   ├── inference_backward.py     # Suy diễn lùi (thuần + FPG)
│   ├── inference_forward.py      # Suy diễn tiến (queue/stack + min/max)
│   └── renderer.py               # Render log chi tiết FPG/RPG
│
├── graph/                        # Module vẽ đồ thị
│   ├── graph_agraph.py           # Vẽ FPG bằng streamlit-agraph
│   └── graph_rpg.py              # Vẽ RPG (Rules Precedence Graph)
│
├── ui/                           # Module giao diện
│   ├── user_view.py              # Giao diện chẩn đoán (Người dùng)
│   └── admin_view.py             # Giao diện quản lý tri thức (Admin)
│
├── data/
│   └── rules.txt                 # File luật tham khảo
│
└── examples/
    └── VeFPG_ThamKhao.py         # Demo vẽ FPG kéo thả (matplotlib)
```

---

## 🚀 Hướng dẫn cài đặt & chạy

### 1. Cài thư viện

```bash
pip install -r requirements.txt
```

### 2. Chạy ứng dụng

```bash
streamlit run app.py
```

---

## 🧠 Tính năng

### 👤 Chế độ Người dùng (Chẩn đoán)
1. Nhập **cân nặng**, **chiều cao**, **giới tính** → tính BMI tự động
2. Tick các thuộc tính sức khỏe bổ sung (tiền sử gia đình, thói quen ăn uống, ...)
3. Bấm **Chẩn đoán** → hệ thống dùng suy diễn lùi và trả về mức béo phì **F0–F4**

### 🔑 Chế độ Admin (Quản lý Tri thức)
- **Xem/sửa tập luật** trong phiên làm việc
- **Xem/sửa tập kết luận** và trọng số ưu tiên
- **Xem log suy diễn tiến** (chiến lược Max-Min) từ lần chẩn đoán gần nhất

---

## 📊 Phân loại kết quả

| Mã | Ý nghĩa |
|---|---|
| **F0** | Không mắc béo phì |
| **F1** | Béo phì Mức 1 |
| **F2** | Béo phì Mức 2 |
| **F3** | Béo phì Mức 3 |
| **F4** | Tăng cân do yếu tố khách quan (thuốc, bệnh lý ngắn hạn…) |

---

## 🛠️ Công nghệ sử dụng

| Thư viện | Mục đích |
|---|---|
| `streamlit` | Giao diện web |
| `networkx` | Xây dựng & duyệt đồ thị FPG/RPG |
| `streamlit-agraph` | Vẽ đồ thị tương tác |
| `matplotlib` | Vẽ đồ thị tĩnh |
| `pandas` | Hiển thị bảng log |
| `numpy` | Tính toán khoảng cách (demo) |
