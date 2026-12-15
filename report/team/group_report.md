# Báo cáo gửi đội mô hình — Cá nhân Đỗ Huy Kiên (2A202603216)

> *Tài liệu một trang. Chỉ sử dụng số liệu tổng hợp; không đính kèm ảnh chụp, tệp nhãn hay tọa độ từng hộp của dữ liệu VinFast.*

## Kết luận ngắn (2 câu)

Tuyên bố quy trách nhiệm suy giảm v2 cho nhãn và khẳng định "v2 ổn định hơn ở xe lớn" là **không có cơ sở**: tái lập độc lập khớp 100% số công bố (`Recall` giảm `3,6` điểm % từ `83,4%` xuống `79,8%`, `IDSW` tăng gần gấp đôi từ `49` lên `94`), nhưng cắt lát và phân loại 40 episode chứng minh phần lớn suy giảm `v1 → v2` xuất phát từ lỗi mô hình (`MDL`: `22/40` episode), đặc biệt Class 5 (người đi bộ) sập `-40,2` điểm % (`84,5% → 44,3%`) và Class 3 (xe buýt) bùng phát `30` episode co chiều dài (so với `0` ở v1). **Đề xuất `Rework` (không phát hành) đối với mô hình v2**, đồng thời **`Rework` bộ nhãn (`seq01/04/05`) và quy trình đồng bộ `seq03` (`f22–30`)** trước khi tái đánh giá.

## Suy giảm recall và phân loại nguyên nhân

Recall gộp (`BEV IoU >= 0,3`, tham lam, không xét class): **v1 = `83,4%` (`5683/6816`)**, **v2 = `79,8%` (`5438/6816`)**, chênh lệch = **`-3,6` điểm phần trăm (`-245` TP)**; Precision giảm `-1,0` điểm % (`96,8% [5683/5869] → 95,9% [5438/5673]`), IDSW tăng `+45` (`49 → 94`; trên 2 frame khớp liền kề: `27 → 51`), Frag tăng `+18` (`207 → 225`). Khi xét class (`class-aware`), khoảng cách Recall nới rộng thành `-4,2` điểm % (`82,8% → 78,6%`, cặp lệch class tăng `41 → 81`).

| Nguyên nhân | Số episode trong mẫu v2 | Số đã phân loại dùng làm mẫu số | Tỷ trọng trong mẫu v2 | Vai trò chính quan sát được |
| --- | ---: | ---: | ---: | --- |
| **MDL** (Mô hình) | 22 | 40 | 55,0% | Tráo/đứt ID (`13`), co chiều dài xe buýt Class 3 (`3`), bỏ sót Class 5/4 (`3`), nhầm Class 1→2 (`2`), FP 0 điểm (`1`). |
| **SNS** (Cảm biến) | 10 | 40 | 25,0% | Mất cung góc LiDAR tại 4 cửa sổ (`seq01/03/04/05`) và che khuất `< 8` điểm (`7` `miss`, `3` `id` sau mất điểm). |
| **LBL** (Nhãn) | 7 | 40 | 17,5% | Nhãn ma 0 điểm (`2`), phình kích thước (`2`), thiếu nhãn trên xe thật (`2`), nhãn trùng chồng khít (`1`). |
| **PRC** (Quy trình) | 1 | 40 | 2,5% | Lệch `+1` frame sau khoảng đứt `f21` ở `sequence_03` (`f22–30`: Recall `7,6% = 9/118` ở cả v1 & v2). |

**Giới hạn suy luận:** Mẫu 40 episode (`sample40.json`, mã `2A202603216`) là mẫu **ưu tiên tầng** (tối đa `24` episode cấu trúc `id/cls/yaw/size`, sau đó `miss/fp >= 3` frame) và chỉ phản ánh tập lỗi của **v2** (bao gồm cả các lỗi `SNS`/`PRC`/`LBL` tồn tại sẵn ở v1), trong khi chỉ `miss` mới làm giảm Recall class-agnostic. Vì vậy **chưa đủ chứng cứ để quy chính xác tỷ lệ phần trăm chênh lệch `-3,6` điểm % cho từng nguyên nhân chỉ từ mẫu 40 episode v2**. Để kiểm chứng bổ sung, nhóm đã so **đối ứng cùng hộp & cùng frame** trên toàn bộ `6816` hộp nhãn: v2 không cứu được hộp nào v1 bỏ sót (`0` TP mới) mà mất thêm đúng `245` TP vốn đã khớp ở v1 — gồm **`210/245` (`85,7%`) thuộc Class 5**, `21` Class 1 và `14` Class 4 (`0` trên Class 2–3), và trên lát dễ cô lập `MDL` (`Class 5 & <25 m & >=20 điểm & xa gap`) Recall rơi từ `95,3% (121/127)` xuống `28,3% (36/127)` (`-66,9` điểm %). Để định lượng sạch hoàn toàn mức trần Recall, cần tái đánh giá cả v1 và v2 sau khi áp bộ sửa nhãn chuẩn hóa và sửa lệch frame `seq03`.

## Căn cứ sửa nhãn (`ket-qua/fixes.csv` — 30/30 thao tác hợp lệ, 115 hộp)

Toàn bộ 30 thao tác đều dựa thuần trên dữ liệu LiDAR (`support.csv`, `bev_points.json`) và động học bù ego (`ego.json`), **tuyệt đối không sửa theo dự đoán v2**:
- **Dòng 1–9 (`delete_label`, 9 thao tác, 45 hộp — `seq01/04/05`):** Xóa 9 track nhãn ma dài 5 frame có kích thước đóng cứng (`std = 0`), `0` điểm LiDAR (1 điểm đơn lẻ ở 1 frame) ở khoảng cách gần `12–40 m`, hoàn toàn ngoài 4 cung góc mất điểm và không bị che khuất.
- **Dòng 10 (`delete_label`, 1 thao tác, 4 hộp — `seq01`):** Xóa đoạn 4 frame của track nhảy vị trí (`4,3 m`, `Δz = 0,74 m`) đè chồng khít (`IoU = 0,91–0,93`) lên một xe đỗ đã có nhãn khác.
- **Dòng 11–16 (`set_size`, 6 thao tác, 36 hộp — `seq01/04/05`):** Khôi phục kích thước chuẩn Class 1 từ các frame đầu chưa bị phình và đối chiếu độ trải cụm điểm BEV (`3,7–4,5 × 1,5–1,8 m`) cho 6 track phình đột ngột `~1,3–1,4×` cả 3 trục (`~5,2–6,1 × 2,3–2,7 m`).
- **Dòng 17–19 (`set_class`, 3 thao tác, 19 hộp — `seq01/05`):** Chỉnh về Class 1 cho 3 track bị gán nhầm Class 2 nhưng kích thước hộp và cụm điểm BEV (tới `976–1343` điểm) đúng chuẩn ô tô con (`4,19–4,44 × 1,69–1,80 × 1,40–1,58 m`, thấp hơn ngưỡng Class 2).
- **Dòng 20–30 (`set_yaw`, 11 thao tác, 11 hộp — `seq01/04`):** Xoay lại `+π` radian cho 11 frame có `yaw < 0` ngược `~180°` với vector vận tốc thực bù ego (`4–14 m/s`) và frame kề trên 3 track Class 1 di chuyển thẳng (do trần 30 thao tác, 3 frame còn lại của 1 track được chuyển thành khuyến nghị).
- **Lỗi nhãn ngoài phạm vi 6 lệnh T5:** Ghi nhận thiếu nhãn trên xe thật (`2/4` episode `fp` trong mẫu 40 có tới `1096` và `5043` điểm LiDAR ở `4,8–10,4 m`) và gãy ID nhãn ở `seq01` — cần bổ sung trực tiếp trên CVAT. *(Đang chờ điểm tổng hợp khôi phục chất lượng nhãn từ Coach sau mốc phút 110.)*

## Phát hiện và khuyến nghị ưu tiên

| # | Nguyên nhân gốc | Bằng chứng (số liệu tổng hợp) | Khuyến nghị hành động cụ thể | Ưu tiên |
| --- | --- | --- | --- | :---: |
| 1 | **MDL** (Bỏ sót Class 5) | Class 5 giảm **`-40,2` điểm %** (`84,5% [441/522] → 44,3% [231/522]`, chiếm `85,7%` tổng TP mất); vùng dễ `<25 m & >=20 điểm & xa gap` sụt **`-66,9` điểm %** (`95,3% → 28,3%`). | **Đội mô hình:** Kiểm tra lại trọng số loss, anchor/ngưỡng điểm Class 5 và dữ liệu huấn luyện v2 cho người đi bộ; chặn phát hành cho tới khi Recall Class 5 ≥ v1 (`≥84,5%`). | **P0** |
| 2 | **MDL** (Tracker & kích thước xe lớn) | IDSW tăng **`+91,8%`** (`49 → 94`; liền kề `27 → 51`; riêng `seq02` `0 → 11`); `size` Class 3 tăng **`0 → 30`** (v2 co chiều dài xe buýt còn `~62%`); `cls` lệch tăng `41 → 81`; `yaw` Class 4 tăng `0 → 7`. | **Đội mô hình:** Sửa phép liên kết dữ liệu tracker chống tráo ID giữa xe gần nhau, sửa nhánh hồi quy chiều dài Class 3, đầu phân loại Class 1/2 và hướng Class 4. | **P0** |
| 3 | **PRC** (Lệch frame sau gap) | `sequence_03 f22–30` ngay sau `gap = 21` có Recall **`7,6% (9/118)`** ở cả v1 & v2, tạo `67` episode cùng lúc ở `f22`; khớp chéo `labels[f]` với `preds[f+1]` khôi phục **`92,4% (109/118)`**. | **Đội dữ liệu / Pipeline:** Sửa bộ đồng bộ timestamp sau `ego = null` ở `seq03` và tách đoạn đánh giá qua khoảng đứt để không tính nhầm lỗi đồng bộ vào mô hình. | **P0** |
| 4 | **LBL** (Lỗi nhãn tập huấn luyện/đánh giá) | `7/40` episode mẫu (`17,5%`); kiểm định toàn tập phát hiện `9` track nhãn ma (`45` hộp), `6` track phình kích thước (`36` hộp), `3` track sai class (`19` hộp), `14` hộp lật yaw 180°, `3` cặp chồng lấn và ít nhất `2` đoạn thiếu nhãn xe thật gần (`4,8–10,4 m`). | **Đội gán nhãn / QC:** Áp dụng bộ sửa `fixes.csv`, bổ sung các track thiếu nhãn (`seq04/05`), và tích hợp cổng QC tiền đóng job thuần LiDAR (`src/tinh-nang/track_qc.py`, chạy `1,74` giây/5 seq). | **P1** |
| 5 | **SNS** (Mất cung góc LiDAR & `< 8` điểm) | `4` cửa sổ mất cung góc LiDAR (`seq01/03/04/05`, `1565` hộp, Recall `62,6%/60,4%`) và lát `< 8` điểm LiDAR có Recall **`8,2% (73/888)`** (v1) vs **`8,0% (71/888)`** (v2). | **Đội cảm biến / Đánh giá:** Gắn cờ chất lượng quét LiDAR theo cung góc trước khi đánh giá; tách báo cáo lát `>= 8` điểm khỏi lát `< 8` điểm / vùng mất điểm để không méo chỉ số mô hình. | **P2** |

## Recall có trọng số theo class

**Bộ trọng số dương đã chọn (dùng chung cho v1 và v2, cùng giao thức `BEV IoU >= 0,3`):**
- **Class 5 (Người đi bộ — VRU): `w = 3`** (nguy cơ chấn thương nặng cao nhất, không có vỏ bảo vệ).
- **Class 4 (Xe hai bánh — VRU): `w = 2`** (nhóm dễ tổn thương, kích thước nhỏ, dễ xảy ra va chạm nghiêm trọng).
- **Class 1, 2, 3 (Ô tô con, xe tải/van, xe buýt): `w = 1`** (phương tiện có khung bảo vệ).

| Phiên bản | Tổng trọng số hộp nhãn đã khớp | Tổng trọng số mọi hộp nhãn | Recall có trọng số | Recall thường (đối chiếu) | IDSW (báo riêng) |
| --- | ---: | ---: | ---: | ---: | ---: |
| **v1** | `7672` (`3808×1 + 202×1 + 125×1 + 1107×2 + 441×3`) | `9180` (`4597×1 + 222×1 + 155×1 + 1320×2 + 522×3`) | **83,6%** (`83,57%`) | 83,4% (`5683/6816`) | **49** (liền kề: `27`) |
| **v2** | `6993` (`3787×1 + 202×1 + 125×1 + 1093×2 + 231×3`) | `9180` | **76,2%** (`76,18%`) | 79,8% (`5438/6816`) | **94** (liền kề: `51`) |
| **Chênh lệch (`v2 − v1`)** | **`-679`** | `0` | **`-7,4` điểm %** | `-3,6` điểm % | **`+45` (`+91,8%`)** |

**So sánh với Recall thường:** Khi tính đúng rủi ro an toàn VRU, mức suy giảm của v2 **tăng hơn gấp đôi** — từ `-3,6` điểm % lên **`-7,4` điểm %** (`83,6% → 76,2%`) vì lỗi bỏ sót của v2 đánh trực diện vào Class 5 (`-40,2` điểm %). *(Ghi chú kiểm độ nhạy: ngay cả với bộ trọng số bảo thủ hơn `2` cho Class 4–5 và `1` cho Class 1–3, Recall có trọng số vẫn giảm `-5,4` điểm % từ `83,5% [7231/8658]` xuống `78,1% [6762/8658]`.)* **IDSW được báo riêng** tăng từ `49` lên `94` (`+45` lần đổi ID).

## Quyết định: **Rework** (Mô hình v2, Bộ nhãn `seq01/04/05`, Quy trình đồng bộ `seq03`) — điều kiện mở khóa chi tiết trong `ket-qua/decision.md`.
