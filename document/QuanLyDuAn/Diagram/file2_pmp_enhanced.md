## Quy trình triển khai dự án Le Bruder E&C (bổ sung PMP)

```mermaid
flowchart TD
    subgraph INIT[Khởi động]
        A0([Bắt đầu dự án])
        A1[/Thu thập lead & yêu cầu CĐT/]
        A2[Soạn Project Charter sơ bộ]
        A3[Danh sách stakeholder & kế hoạch truyền thông ban đầu]
        A4[Rà soát rủi ro cấp cao & tính khả thi]
        A0 --> A1 --> A2 --> A3 --> A4
        A4 --> D1{Go / No-Go?}
    end

    D1 -- "No-Go" --> Z([CLOSE])

    subgraph PLAN[Lập kế hoạch]
        B1[Phân rã phạm vi (WBS)]
        B2[Lập tiến độ & mốc nghiệm thu]
        B3[Lập kế hoạch chi phí & bảng khối lượng]
        B4[Kế hoạch chất lượng & HSE]
        B5[Kế hoạch nguồn lực, mua sắm, thầu phụ]
        B6[Kế hoạch truyền thông & stakeholder]
        B7[Kế hoạch rủi ro & quy trình thay đổi]
        B8[Baseline tổng (Scope / Schedule / Cost)]
        B1 --> B2 --> B3 --> B4 --> B5 --> B6 --> B7 --> B8
    end

    D1 -- "Go" --> PLAN
    PLAN --> C0([Kick-off phê duyệt kế hoạch])

    subgraph EXEC[Thực hiện]
        C1[Họp Kick-off & phân công RACI]
        C2[Khảo sát chi tiết, thu thập bản vẽ, shop-drawing]
        C3[Lập bảng khối lượng chi tiết & đề xuất thầu phụ / NCC]
        C4[Yêu cầu báo giá & duyệt nội bộ (LB)]
        C5{KH duyệt báo giá?}
        C6[Lập hợp đồng KH]
        C7[Lập hợp đồng thầu phụ / mua sắm vật tư]
        C8[Thi công / sửa chữa theo FastHub + AI]
        C1 --> C2 --> C3 --> C4 --> C5
        C5 -- "Không" --> C4
        C5 -- "Có" --> C6 --> C7 --> C8
    end

    C0 --> C1

    subgraph MON[Giám sát & Kiểm soát]
        D2[Theo dõi tiến độ & chi phí (EVM)]
        D3[Quản lý chất lượng & nghiệm thu từng hạng mục]
        D4[Xử lý rủi ro / issue log]
        D5{Yêu cầu thay đổi?}
        D6[Quy trình thay đổi (LB + KH)]
        D7[Báo cáo tiến độ / stakeholder update]
        D2 --> D3 --> D4 --> D5
        D5 -- "Có" --> D6 --> PLAN
        D5 -- "Không" --> D7
        D3 -- "Không đạt" --> C8
    end

    C8 --> MON
    D7 --> E1{Nghiệm thu tổng thể đạt?}

    subgraph CLOSE[Kết thúc]
        E2[Thanh toán KH & thầu phụ]
        E3[Đánh giá/ghi nhận ý kiến khách hàng]
        E4[Lessons Learned nội bộ]
        E5[Hoàn thiện & lưu trữ hồ sơ dự án]
        E6[Kế hoạch bảo hành / chăm sóc KH]
        E2 --> E3 --> E4 --> E5 --> E6 --> Z
    end

    E1 -- "Chưa" --> C8
    E1 -- "Đạt" --> E2
```

