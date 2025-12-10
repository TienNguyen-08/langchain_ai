# Hướng dẫn tạo cấu trúc folder và file cho từng bước trong quy trình

**Mục đích:** File này mô tả cách tạo cấu trúc folder và các file cần thiết cho mỗi bước trong quy trình, dựa trên mẫu đã tạo cho bước 1.1.

---

## Nguyên tắc chung

Mỗi folder bước (ví dụ: `[1-1] ThuThapLeadVaYeuCauCDT`) sẽ chứa:

1. **README.md** - Hướng dẫn tổng quan về bước
2. **BIEU_MAU_[TEN_BUOC].md** - Biểu mẫu chính để thực hiện bước
3. **CHECKLIST_[TEN_BUOC].md** - Checklist kiểm tra
4. **DANH_GIA_[TEN_BUOC].md** (nếu cần) - Template đánh giá
5. **TaiLieuDinhKem/** - Folder lưu tài liệu đính kèm

---

## Cấu trúc file README.md

### Template cơ bản:

```markdown
# [SỐ_THỨ_TỰ] [TÊN_BƯỚC]

## Mục đích
[Mô tả ngắn gọn mục đích của bước này]

## Phòng ban phụ trách
- **Chịu trách nhiệm chính:** [Phòng ban]
- **Tham gia tư vấn:** [Phòng ban khác nếu có]
- **Được thông báo:** [Phòng ban khác nếu có]

## Nội dung cần thực hiện

### 1. [Nội dung chính 1]
- [Chi tiết]

### 2. [Nội dung chính 2]
- [Chi tiết]

## Quy trình thực hiện

1. **Bước 1:** [Mô tả]
2. **Bước 2:** [Mô tả]
3. **Bước 3:** [Mô tả]

## Checklist

- [ ] [Mục cần kiểm tra 1]
- [ ] [Mục cần kiểm tra 2]

## Kết quả đầu ra

- [Kết quả 1]
- [Kết quả 2]
- [Kết quả 3]

## Tài liệu liên quan

- Form: `BIEU_MAU_[TEN].md`
- Checklist: `CHECKLIST_[TEN].md`
- [File khác nếu có]

## Lưu ý

- [Lưu ý quan trọng 1]
- [Lưu ý quan trọng 2]

---

**Cập nhật:** [Ngày]
```

---

## Cấu trúc file BIEU_MAU_[TEN_BUOC].md

### Template cơ bản:

```markdown
# Biểu mẫu [TÊN_BƯỚC]

**Dự án:** ___________________________  
**Ngày:** ___________________  
**Người thực hiện:** _________________  
**Phòng ban:** _______________________

---

## I. [PHẦN 1: THÔNG TIN CƠ BẢN]

### 1. [Mục 1]
- **Thông tin:** _________________________________
- **Ghi chú:** _________________________________

### 2. [Mục 2]
- [ ] Lựa chọn 1
- [ ] Lựa chọn 2
- [ ] Lựa chọn 3

---

## II. [PHẦN 2: CHI TIẾT]

[Điền thông tin chi tiết]

---

## III. [PHẦN 3: ĐÁNH GIÁ/KẾT LUẬN]

### 1. [Đánh giá 1]
- [ ] ✅ Đạt
- [ ] ⚠️ Cần cải thiện
- [ ] ❌ Không đạt

**Ghi chú:** _____________________________________________

---

## IV. PHÊ DUYỆT

**Người thực hiện:**  
Tên: ___________________  
Chữ ký: _________________  
Ngày: ___________________

**Người duyệt:**  
Tên: ___________________  
Chữ ký: _________________  
Ngày: ___________________
```

**Lưu ý:**
- Điều chỉnh các phần theo đặc thù của từng bước
- Thêm/bớt phần tùy theo nhu cầu
- Sử dụng checkbox `[ ]` cho lựa chọn
- Sử dụng `✅ ⚠️ ❌` cho đánh giá trạng thái

---

## Cấu trúc file CHECKLIST_[TEN_BUOC].md

### Template cơ bản:

```markdown
# Checklist [TÊN_BƯỚC]

**Dự án:** ___________________________  
**Ngày kiểm tra:** ___________________  
**Người kiểm tra:** _________________

---

## ✅ CHECKLIST THỰC HIỆN

### I. [Nhóm 1]
- [ ] [Mục cần kiểm tra 1]
- [ ] [Mục cần kiểm tra 2]
- [ ] [Mục cần kiểm tra 3]

### II. [Nhóm 2]
- [ ] [Mục cần kiểm tra 1]
- [ ] [Mục cần kiểm tra 2]

---

## ⚠️ CẢNH BÁO

Nếu thiếu bất kỳ thông tin nào ở trên, cần:
1. [Hành động 1]
2. [Hành động 2]

---

## 📋 KẾT QUẢ

- **Tổng số mục:** _____
- **Đã hoàn thành:** _____
- **Chưa hoàn thành:** _____
- **Tỷ lệ hoàn thành:** _____%

**Trạng thái:** [ ] Đạt yêu cầu [ ] Cần bổ sung

**Ghi chú:**
________________________________________________________

---

**Người duyệt:** ___________________ **Ngày duyệt:** ________
```

---

## Cấu trúc file DANH_GIA_[TEN_BUOC].md (nếu cần)

### Template cơ bản:

```markdown
# Đánh giá [TÊN_BƯỚC]

**Dự án:** ___________________________  
**Ngày đánh giá:** ___________________  
**Người đánh giá:** _________________  
**Phòng ban:** _______________________

---

## I. THÔNG TIN TỔNG QUAN

- **Thông tin 1:** _______________________________________
- **Thông tin 2:** _______________________________________

---

## II. ĐÁNH GIÁ [TIÊU_CHÍ_1]

### 1. [Tiêu chí con 1]
- [ ] ✅ Đạt
- [ ] ⚠️ Cần cải thiện
- [ ] ❌ Không đạt

**Điểm:** _____/10  
**Ghi chú:** _____________________________________________

---

## III. KẾT LUẬN VÀ ĐỀ XUẤT

### Tổng hợp đánh giá
- **Điểm tổng hợp:** _____/100
- **Xếp hạng:** [ ] Rất tốt [ ] Tốt [ ] Trung bình [ ] Kém

### Đề xuất
- [ ] ✅ **Tiếp tục** → Chuyển sang bước tiếp theo
- [ ] ⚠️ **Cần điều chỉnh** → [Mô tả]
- [ ] ❌ **Dừng lại** → [Lý do]

---

## IV. PHÊ DUYỆT

[Phần phê duyệt tương tự như biểu mẫu]
```

**Lưu ý:** File đánh giá chỉ cần thiết cho các bước có yêu cầu đánh giá, quyết định quan trọng.

---

## Quy trình tạo folder và file

### Bước 1: Xác định thông tin bước
1. Đọc file `AI_AGENT/AI_GUIDANCE/MAPPING_SO_THU_TU_BUOC.md` để lấy:
   - Số thứ tự bước (ví dụ: 1.1, 2.3)
   - Tên bước
   - Phòng ban phụ trách
   - Mô tả bước

### Bước 2: Tạo folder
- Tên folder: `[SỐ-PHA-SỐ-BƯỚC] TenBuocKhongDau`
- Ví dụ: `[1-1] ThuThapLeadVaYeuCauCDT`
- Ví dụ: `[2-3] LapKeHoachChiPhiVaBangKhoiLuong`

### Bước 3: Tạo các file cơ bản
1. **README.md** - Dựa trên template, điều chỉnh theo đặc thù bước
2. **BIEU_MAU_[TEN].md** - Tạo form phù hợp với công việc của bước
3. **CHECKLIST_[TEN].md** - Liệt kê các mục cần kiểm tra
4. **DANH_GIA_[TEN].md** - Chỉ tạo nếu bước có yêu cầu đánh giá/quyết định

### Bước 4: Tạo folder con
- **TaiLieuDinhKem/** - Luôn tạo để lưu tài liệu đính kèm

### Bước 5: Kiểm tra
- Đảm bảo tất cả file có format nhất quán
- Kiểm tra links giữa các file
- Đảm bảo thông tin phòng ban chính xác

---

## Ví dụ tham khảo

### Bước 1.1 - Thu thập lead và yêu cầu CĐT

**Files đã tạo:**
- `README.md` - Hướng dẫn tổng quan
- `BIEU_MAU_THU_THAP_LEAD.md` - Form thu thập thông tin CĐT và dự án
- `CHECKLIST_THU_THAP_LEAD.md` - Checklist kiểm tra đầy đủ thông tin
- `DANH_GIA_SO_BO.md` - Đánh giá tính khả thi và quyết định
- `TaiLieuDinhKem/` - Folder lưu tài liệu

**Đặc điểm:**
- Bước đầu tiên, cần thu thập nhiều thông tin
- Có yêu cầu đánh giá và quyết định (tiếp tục/từ chối)
- Cần lưu trữ nhiều tài liệu đính kèm

---

## Lưu ý khi tạo cho các bước khác

### Bước lập kế hoạch (Pha 2)
- Tập trung vào các kế hoạch chi tiết
- Có thể cần nhiều file template (WBS, Schedule, Cost, v.v.)
- Cần checklist cho từng loại kế hoạch

### Bước thực hiện (Pha 3)
- Tập trung vào biểu mẫu thực hiện công việc
- Cần biên bản, nhật ký công trường
- Cần checklist chất lượng và an toàn

### Bước giám sát (Pha 4)
- Tập trung vào báo cáo và theo dõi
- Cần template báo cáo định kỳ
- Cần checklist kiểm soát

### Bước kết thúc (Pha 5)
- Tập trung vào nghiệm thu và quyết toán
- Cần biên bản nghiệm thu
- Cần checklist hoàn thiện hồ sơ

---

## Quy tắc đặt tên file

### Tên file biểu mẫu:
- Format: `BIEU_MAU_[TEN_BUOC].md`
- Tên bước: Viết hoa chữ cái đầu, không dấu, không khoảng trắng
- Ví dụ: `BIEU_MAU_THU_THAP_LEAD.md`
- Ví dụ: `BIEU_MAU_SOAN_PROJECT_CHARTER.md`

### Tên file checklist:
- Format: `CHECKLIST_[TEN_BUOC].md`
- Ví dụ: `CHECKLIST_THU_THAP_LEAD.md`

### Tên file đánh giá:
- Format: `DANH_GIA_[TEN_BUOC].md`
- Ví dụ: `DANH_GIA_SO_BO.md`

### Tên folder:
- Format: `[SỐ-PHA-SỐ-BƯỚC] TenBuocKhongDau`
- Số pha và số bước cách nhau bằng dấu `-`
- Tên bước: Viết hoa chữ cái đầu, không dấu, không khoảng trắng
- Ví dụ: `[1-1] ThuThapLeadVaYeuCauCDT`
- Ví dụ: `[2-3] LapKeHoachChiPhiVaBangKhoiLuong`

---

## Checklist khi tạo folder mới

- [ ] Đã đọc thông tin bước từ `MAPPING_SO_THU_TU_BUOC.md`
- [ ] Đã tạo folder với tên đúng format
- [ ] Đã tạo `README.md` với đầy đủ thông tin
- [ ] Đã tạo biểu mẫu chính phù hợp với bước
- [ ] Đã tạo checklist kiểm tra
- [ ] Đã tạo file đánh giá (nếu cần)
- [ ] Đã tạo folder `TaiLieuDinhKem/`
- [ ] Đã kiểm tra links giữa các file
- [ ] Đã kiểm tra thông tin phòng ban chính xác
- [ ] Đã cập nhật ngày tháng

---

## Tự động hóa (gợi ý cho tương lai)

Có thể tạo script để tự động:
1. Đọc `MAPPING_SO_THU_TU_BUOC.md`
2. Tạo folder với tên đúng format
3. Tạo các file template cơ bản
4. Điền thông tin từ mapping vào README.md

---

**Cập nhật:** 2025-11-21  
**Dựa trên:** Cấu trúc folder `[1-1] ThuThapLeadVaYeuCauCDT`

