# HƯỚNG DẪN SỬ DỤNG PROJECT
## Quy trình Quản lý Triển khai Dự án - Le Bruder E&C

**Phiên bản:** 2.0  
**Cập nhật:** 2025-11-21

---

## 1. CẤU TRÚC THƯ MỤC

```
QuanLyDuAn/
├── AI_AGENT/                    # Tài liệu cho AI Agent
│   ├── AI_FACT/                 # Thông tin thực tế về công ty
│   │   └── le_bruder_overview.md
│   └── AI_GUIDANCE/             # Hướng dẫn và quy trình
│       ├── quy_trinh_pmp_enhanced.md
│       ├── bieu_mau_ho_tro_quy_trinh.md
│       ├── BAO_CAO_TINH_TRANG_QUY_TRINH.md
│       └── DANH_GIA_MOI_QUAN_HE_PHONG_BAN.md
├── Diagram/                     # Sơ đồ quy trình
│   ├── file2_pmp_enhanced.mmd   # Nguồn Mermaid (sơ đồ chính)
│   ├── file2.png               # PNG high-res (3200×1800)
│   ├── file2.svg               # SVG vector
│   ├── file2.xml               # Draw.io (có thể chỉnh sửa)
│   ├── chi_tiet_thi_cong.mmd   # Nguồn Mermaid (chi tiết thi công)
│   ├── chi_tiet_thi_cong.png   # PNG high-res (3200×2400)
│   └── chi_tiet_thi_cong.svg   # SVG vector
└── TaiLieu/                     # Tài liệu cho từng bước trong quy trình
    ├── [1-1] ThuThapLeadVaYeuCauCDT/
    ├── [1-2] SoanProjectCharterSoBo/
    ├── [1-3] DanhSachStakeholderVaKeHoachTruyenThongBanDau/
    ├── [1-4] RaSoatRuiRoCapCaoVaTinhKhaThi/
    ├── [2-1] PhanRaPhamViWBS/
    ├── [2-2] LapTienDoVaMocNghiemThu/
    ├── ... (29 folder bước)
    └── GiaiThich.md             # Giải thích các thuật ngữ
```

---

## 2. TÀI LIỆU CHÍNH

### 2.1. Thông tin công ty
**File:** `AI_AGENT/AI_FACT/le_bruder_overview.md`

- Tổng quan về Le Bruder E&C
- Lĩnh vực hoạt động
- Hệ sinh thái liên kết
- Lợi thế cạnh tranh
- Tài nguyên dự án

### 2.2. Quy trình PMP
**File:** `AI_AGENT/AI_GUIDANCE/quy_trinh_pmp_enhanced.md`

- Mô tả chi tiết 5 pha PMP:
  1. Khởi động (Initiation)
  2. Lập kế hoạch (Planning)
  3. Thực hiện (Execution)
  4. Giám sát & Kiểm soát (Monitoring & Controlling)
  5. Kết thúc (Closing)
- Liên kết với sơ đồ
- Mô tả sơ đồ chi tiết thi công

### 2.3. Biểu mẫu hỗ trợ
**File:** `AI_AGENT/AI_GUIDANCE/bieu_mau_ho_tro_quy_trinh.md`

- 9 biểu mẫu chuẩn:
  1. Project Charter
  2. Stakeholder Register
  3. Risk Register
  4. Change Request Form
  5. QA/QC & HSE Checklist
  6. Biên bản nghiệm thu
  7. Báo cáo tiến độ
  8. Lessons Learned Log
  9. Customer Feedback Form

### 2.4. Tài liệu từng bước
**Vị trí:** `TaiLieu/[PHA-BUOC] TenBuoc/`

**Đã hoàn thành:** ✅ **29 bước** với đầy đủ tài liệu

**Cấu trúc mỗi bước:**
- `README.md` - Hướng dẫn tổng quan
- `BIEU_MAU_*.md` - Biểu mẫu chính
- `CHECKLIST_*.md` - Checklist kiểm tra
- `TaiLieuDinhKem/` - Folder lưu tài liệu đính kèm

**Xem chi tiết:** `AI_AGENT/AI_GUIDANCE/MAPPING_SO_THU_TU_BUOC.md`

### 2.5. Báo cáo và đánh giá
- `BAO_CAO_TINH_TRANG_QUY_TRINH.md` - Báo cáo tổng hợp tình trạng
- `DANH_GIA_MOI_QUAN_HE_PHONG_BAN.md` - Đánh giá mối quan hệ phòng ban

### 2.6. Hướng dẫn và template
- `MAPPING_SO_THU_TU_BUOC.md` - Mapping số thứ tự các bước
- `HUONG_DAN_TAO_CAU_TRUC_FOLDER_BUOC.md` - Hướng dẫn tạo cấu trúc folder
- `TEMPLATE_TAO_FOLDER_BUOC.md` - Template nhanh

---

## 3. SƠ ĐỒ QUY TRÌNH

### 3.1. Sơ đồ chính (5 pha PMP)
**File nguồn:** `Diagram/file2_pmp_enhanced.mmd`

**Các định dạng:**
- **Mermaid (.mmd)**: Nguồn để render, dễ chỉnh sửa
- **PNG (.png)**: 3200×1800, high-res, dùng để in ấn/presentation
- **SVG (.svg)**: Vector, phóng to không vỡ nét
- **Draw.io (.xml)**: Có thể mở và chỉnh sửa trực tiếp trong diagrams.net

**Cách sử dụng:**
- Xem sơ đồ: Mở file PNG hoặc SVG
- Chỉnh sửa: Mở file `.mmd` (Mermaid) hoặc `.xml` (Draw.io)
- Render lại: `npx -y @mermaid-js/mermaid-cli -i Diagram/file2_pmp_enhanced.mmd -o Diagram/file2.png -w 3200 -H 1800 -b white`

### 3.2. Sơ đồ chi tiết thi công
**File nguồn:** `Diagram/chi_tiet_thi_cong.mmd`

Mở rộng node "Họp / Lập biên bản tình hình công việc" thành quy trình chi tiết:
- Chuẩn bị thi công
- Thi công phần thô
- Thi công MEP
- Hoàn thiện
- Nghiệm thu
- Họp và báo cáo
- Quản lý song song (HSE, vật tư, tiến độ, sự cố)

---

## 4. CÁCH SỬ DỤNG

### 4.1. Cho AI Agent
1. Đọc `AI_AGENT/AI_FACT/le_bruder_overview.md` để nắm thông tin công ty
2. Đọc `AI_AGENT/AI_GUIDANCE/quy_trinh_pmp_enhanced.md` để hiểu quy trình
3. Tham khảo biểu mẫu trong `bieu_mau_ho_tro_quy_trinh.md` khi cần tạo form

### 4.2. Cho người dùng
1. Xem sơ đồ tổng quan: `Diagram/file2.png`
2. Xem sơ đồ chi tiết thi công: `Diagram/chi_tiet_thi_cong.png`
3. Đọc tài liệu quy trình: `AI_AGENT/AI_GUIDANCE/quy_trinh_pmp_enhanced.md`
4. **Sử dụng tài liệu từng bước:** Vào folder `TaiLieu/[PHA-BUOC] TenBuoc/` để tìm biểu mẫu và checklist cho từng bước
5. Sử dụng biểu mẫu: Copy từ `bieu_mau_ho_tro_quy_trinh.md` hoặc từ folder bước tương ứng

### 4.3. Chỉnh sửa sơ đồ
- **Mermaid**: Chỉnh file `.mmd`, sau đó render lại bằng CLI
- **Draw.io**: Mở file `.xml` trong diagrams.net, chỉnh sửa trực tiếp

---

## 5. LƯU Ý QUAN TRỌNG

### 5.1. Đường dẫn file
- Tất cả đường dẫn trong tài liệu đều tương đối từ thư mục gốc `QuanLyDuAn/`
- Khi di chuyển file, cần cập nhật đường dẫn trong các tài liệu tham chiếu

### 5.2. Render sơ đồ
- Cần cài đặt Node.js để sử dụng Mermaid CLI
- Lệnh render: `npx -y @mermaid-js/mermaid-cli -i <input.mmd> -o <output.png> -w <width> -H <height> -b white`

### 5.3. Tính nhất quán
- Sơ đồ Mermaid và Draw.io cần đồng bộ với nhau
- Khi chỉnh sửa, nên cập nhật cả hai định dạng

---

## 6. TÍNH NĂNG TƯƠNG LAI

### 6.1. Đã có khả năng (chưa triển khai)
- Render sơ đồ HTML tương tác
- Gắn event click vào từng node để mở form
- Quản lý nhiều dự án song song
- Lưu trữ dữ liệu vào database

### 6.2. Cần bổ sung
- Ma trận RACI chi tiết
- Sơ đồ tổ chức (organizational chart)
- Quy trình phối hợp giữa phòng ban
- Dashboard KPI theo từng pha

---

## 7. HỖ TRỢ

Nếu cần hỗ trợ hoặc có câu hỏi:
- Xem báo cáo tình trạng: `AI_AGENT/AI_GUIDANCE/BAO_CAO_TINH_TRANG_QUY_TRINH.md`
- Xem đánh giá mối quan hệ phòng ban: `AI_AGENT/AI_GUIDANCE/DANH_GIA_MOI_QUAN_HE_PHONG_BAN.md`

---

**Cập nhật lần cuối:** 2025-11-21  
**Phiên bản:** 3.0 (Đã hoàn thành tất cả 29 bước)

