# Quy trình Quản lý Triển khai Dự án
## Le Bruder E&C - Phân khúc Nhà hàng Khách sạn Cao cấp

**Phiên bản:** 2.0 (PMP Enhanced)  
**Cập nhật:** 2025-11-21

---

## 📋 Tổng quan

Dự án này xây dựng quy trình quản lý triển khai dự án cho công ty xây dựng Le Bruder E&C, tuân thủ chuẩn PMP (Project Management Professional), tập trung vào phân khúc nhà hàng - khách sạn cao cấp.

---

## 🗂️ Cấu trúc thư mục

```
QuanLyDuAn/
├── AI_AGENT/                    # Tài liệu cho AI Agent
│   ├── AI_FACT/                 # Thông tin thực tế về công ty
│   └── AI_GUIDANCE/             # Hướng dẫn và quy trình
├── Diagram/                     # Sơ đồ quy trình
│   ├── file2_pmp_enhanced.mmd   # Sơ đồ chính (5 pha PMP)
│   ├── chi_tiet_thi_cong.mmd    # Sơ đồ chi tiết thi công
│   └── [PNG, SVG, XML files]    # Các bản xuất
└── TaiLieu/                     # Dành cho hướng dẫn/biểu mẫu (tùy chọn)
```

---

## 🚀 Bắt đầu nhanh

### Cho AI Agent
1. Đọc `AI_AGENT/AI_FACT/le_bruder_overview.md` - Thông tin công ty
2. Đọc `AI_AGENT/AI_GUIDANCE/quy_trinh_pmp_enhanced.md` - Quy trình chi tiết
3. Xem `AI_AGENT/AI_GUIDANCE/HUONG_DAN_SU_DUNG_PROJECT.md` - Hướng dẫn đầy đủ

### Cho người dùng
1. Xem sơ đồ: `Diagram/file2.png` (tổng quan) và `Diagram/chi_tiet_thi_cong.png` (chi tiết)
2. Đọc quy trình: `AI_AGENT/AI_GUIDANCE/quy_trinh_pmp_enhanced.md`
3. Sử dụng biểu mẫu: `AI_AGENT/AI_GUIDANCE/bieu_mau_ho_tro_quy_trinh.md`

---

## 📊 Sơ đồ quy trình

### Sơ đồ chính (5 pha PMP)
- **Mermaid:** `Diagram/file2_pmp_enhanced.mmd`
- **PNG:** `Diagram/file2.png` (3200×1800)
- **SVG:** `Diagram/file2.svg` (vector)
- **Draw.io:** `Diagram/file2.xml` (có thể chỉnh sửa)

### Sơ đồ chi tiết thi công
- **Mermaid:** `Diagram/chi_tiet_thi_cong.mmd`
- **PNG:** `Diagram/chi_tiet_thi_cong.png` (3200×2400)
- **SVG:** `Diagram/chi_tiet_thi_cong.svg` (vector)

---

## 📚 Tài liệu chính

| File | Mô tả |
|------|-------|
| `AI_AGENT/AI_FACT/le_bruder_overview.md` | Tổng quan công ty, lĩnh vực, lợi thế cạnh tranh |
| `AI_AGENT/AI_GUIDANCE/quy_trinh_pmp_enhanced.md` | Quy trình chi tiết 5 pha PMP |
| `AI_AGENT/AI_GUIDANCE/bieu_mau_ho_tro_quy_trinh.md` | 9 biểu mẫu chuẩn hỗ trợ quy trình |
| `AI_AGENT/AI_GUIDANCE/HUONG_DAN_SU_DUNG_PROJECT.md` | Hướng dẫn sử dụng đầy đủ |
| `AI_AGENT/AI_GUIDANCE/BAO_CAO_TINH_TRANG_QUY_TRINH.md` | Báo cáo tình trạng tổng hợp |
| `AI_AGENT/AI_GUIDANCE/DANH_GIA_MOI_QUAN_HE_PHONG_BAN.md` | Đánh giá mối quan hệ phòng ban |

---

## 🔧 Công cụ cần thiết

- **Node.js** (để render sơ đồ Mermaid)
- **Diagrams.net** (để chỉnh sửa file `.xml`)
- **Trình đọc Markdown** (VS Code, GitHub, Obsidian, v.v.)

---

## 📝 Render sơ đồ

```bash
# Render sơ đồ chính
npx -y @mermaid-js/mermaid-cli -i Diagram/file2_pmp_enhanced.mmd -o Diagram/file2.png -w 3200 -H 1800 -b white

# Render sơ đồ chi tiết thi công
npx -y @mermaid-js/mermaid-cli -i Diagram/chi_tiet_thi_cong.mmd -o Diagram/chi_tiet_thi_cong.png -w 3200 -H 2400 -b white
```

---

## ✅ Trạng thái dự án

- ✅ **Hoàn thành:** Sơ đồ quy trình (5 pha PMP), sơ đồ chi tiết thi công, tài liệu mô tả, biểu mẫu hỗ trợ
- ⚠️ **Cần chỉnh sửa nhỏ:** Mũi tên vào/ra hình thoi trong draw.io (thẩm mỹ)
- 💡 **Có thể mở rộng:** Ma trận RACI, sơ đồ tổ chức, tích hợp hệ thống

Xem chi tiết: `AI_AGENT/AI_GUIDANCE/BAO_CAO_TINH_TRANG_QUY_TRINH.md`

---

## 📞 Liên hệ

- **Công ty:** Le Bruder E&C
- **Email:** info@lebruder.com
- **Điện thoại:** 097 710 3488

---

**Cập nhật lần cuối:** 2025-11-21

