# Tái lập số liệu — Cá nhân Đỗ Huy Kiên (2A202603216)

Lệnh đã chạy (dán nguyên văn):

```powershell
python -m evalkit --metrics all --v1
python -m evalkit --metrics all
python -m evalkit --metrics all --v1 --iou 0.5
python -m evalkit --metrics all --iou 0.5
python -m evalkit --metrics all --v1 --iou 0.1
python -m evalkit --metrics all --iou 0.1
python -m evalkit --metrics all --v1 --iou 0.7
python -m evalkit --metrics all --iou 0.7
python -m evalkit --metrics all --v1 --consecutive-idsw
python -m evalkit --metrics all --consecutive-idsw
```

## Gộp 5 sequence

| Chỉ số | Bản | Đội mô hình công bố | Nhóm đo | Chênh lệch | Tử số / mẫu số | Giải thích chênh lệch |
| --- | --- | --- | --- | --- | --- | --- |
| Recall | v1 | 83,4% (`0,8338`) | 83,4% (`83,38%`) | 0,0 điểm % | `5683 / 6816` | Khớp tuyệt đối với `model_report.json` (`0,8338`, làm tròn 1 chữ số thập phân thành `83,4%`). |
| Recall | v2 | 79,8% (`0,7978`) | 79,8% (`79,78%`) | 0,0 điểm % | `5438 / 6816` | Khớp tuyệt đối với `model_report.json` (`0,7978`, giảm `3,60` điểm % tương ứng `-245` TP so với v1). |
| Precision | v1 | 96,8% (`0,9683`) | 96,8% (`96,83%`) | 0,0 điểm % | `5683 / 5869` | Khớp tuyệt đối với `model_report.json` (`0,9683`, tổng `186` FP). |
| Precision | v2 | 95,9% (`0,9586`) | 95,9% (`95,86%`) | 0,0 điểm % | `5438 / 5673` | Khớp tuyệt đối với `model_report.json` (`0,9586`, tổng `235` FP). Lưu ý: hiệu chính xác là `-0,97` điểm % (làm tròn thành giảm `1,0` điểm % trên thẻ báo cáo, trong khi lấy hiệu sau làm tròn `95,9 - 96,8` là `-0,9` điểm %). |
| IDSW | v1 | 49 | 49 | 0 | `49` sự kiện (đếm số lần `pred_id` của lần khớp hiện tại khác `pred_id` của lần khớp gần nhất trước đó trên cùng track nhãn) | Khớp tuyệt đối. |
| IDSW | v2 | 94 | 94 | 0 | `94` sự kiện (cùng định nghĩa đếm trên mỗi track nhãn; tăng `+45` lần, tức `+91,8%` so với v1) | Khớp tuyệt đối. |
| Frag | v1 | 207 | 207 | 0 | `207` sự kiện (cộng `(số đoạn khớp liên tiếp - 1)` trên mỗi track nhãn có ít nhất 1 lần khớp) | Khớp tuyệt đối. |
| Frag | v2 | 225 | 225 | 0 | `225` sự kiện (cùng định nghĩa đếm trên mỗi track nhãn; tăng `+18` lần, tức `+8,7%` so với v1) | Khớp tuyệt đối. |

Recall = `TP / số hộp nhãn`. Precision = `TP / số hộp dự đoán`. IDSW và Frag là số đếm sự kiện theo đúng cài đặt trong `evalkit/core.py` (`count_seq`).

## Theo sequence (v1)

| Sequence | Số hộp nhãn | Số hộp dự đoán | TP | Recall | Precision | IDSW | Frag |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `sequence_01` | 1662 | 1450 | 1431 | 86,1% (`1431/1662`) | 98,7% (`1431/1450`) | 18 | 57 |
| `sequence_02` | 1079 | 987 | 987 | 91,5% (`987/1079`) | 100,0% (`987/987`) | 0 | 26 |
| `sequence_03` | 1155 | 1006 | 869 | 75,2% (`869/1155`) | 86,4% (`869/1006`) | 12 | 33 |
| `sequence_04` | 1422 | 1125 | 1110 | 78,1% (`1110/1422`) | 98,7% (`1110/1125`) | 10 | 50 |
| `sequence_05` | 1498 | 1301 | 1286 | 85,8% (`1286/1498`) | 98,8% (`1286/1301`) | 9 | 41 |
| **Gộp 5 sequence** | **6816** | **5869** | **5683** | **83,4% (`5683/6816`)** | **96,8% (`5683/5869`)** | **49** | **207** |

## Theo sequence (v2)

| Sequence | Số hộp nhãn | Số hộp dự đoán | TP | Recall | Precision | IDSW | Frag |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `sequence_01` | 1662 | 1378 | 1350 | 81,2% (`1350/1662`) | 98,0% (`1350/1378`) | 25 | 62 |
| `sequence_02` | 1079 | 941 | 931 | 86,3% (`931/1079`) | 98,9% (`931/941`) | 11 | 32 |
| `sequence_03` | 1155 | 969 | 825 | 71,4% (`825/1155`) | 85,1% (`825/969`) | 22 | 34 |
| `sequence_04` | 1422 | 1099 | 1071 | 75,3% (`1071/1422`) | 97,5% (`1071/1099`) | 20 | 54 |
| `sequence_05` | 1498 | 1286 | 1261 | 84,2% (`1261/1498`) | 98,1% (`1261/1286`) | 16 | 43 |
| **Gộp 5 sequence** | **6816** | **5673** | **5438** | **79,8% (`5438/6816`)** | **95,9% (`5438/5673`)** | **94** | **225** |

**Nhận xét nhanh theo sequence:**
- **Cả 5/5 sequence đều giảm Recall và đều tăng IDSW ở v2**: giảm Recall mạnh nhất tại `sequence_02` (`-5,2` điểm %, `91,5% → 86,3%`, `-56` TP) và `sequence_01` (`-4,9` điểm %, `86,1% → 81,2%`, `-81` TP); giảm nhẹ nhất tại `sequence_05` (`-1,7` điểm %, `85,8% → 84,2%`).
- **`sequence_03` nổi bật bất thường ở CẢ hai bản:** Precision thấp nhất toàn tập ở cả v1 (`86,4%`, `137` FP) lẫn v2 (`85,1%`, `144` FP), đồng thời Recall cũng thấp nhất ở cả hai bản (`75,2%` và `71,4%`). Đây là dấu hiệu mạnh cho thấy `sequence_03` có vấn đề hệ thống ngoài riêng mô hình v2 (nhãn thiếu / lệch quy trình / khoảng đứt), cần soi kỹ ở T3–T4.
- **`sequence_02` có IDSW nhảy từ `0` (v1) lên `11` (v2)** và `sequence_04` gấp đôi (`10 → 20`), `sequence_03` gần gấp đôi (`12 → 22`).

## Giao thức đã kiểm

- **Ngưỡng IoU:** BEV IoU ≥ `0,3` (tính diện tích giao/hợp của đa giác hình chữ nhật xoay trong mặt phẳng XY, bỏ qua `z` và `h`).
- **Cách khớp:** Khớp tham lam (greedy) theo từng frame, ưu tiên cặp có BEV IoU cao nhất trước (hòa thì theo chỉ số dòng nhãn rồi dự đoán).
- **Có xét class không:** Không (`class_agnostic = true` theo `model_report.json`).
- **Cách gộp sequence:** Micro-average — cộng tổng tử số (`TP`) và tổng mẫu số (`n_gt` hoặc `n_pred`) qua 5 sequence rồi mới chia; `IDSW` và `Frag` là tổng số đếm qua 5 sequence.
- **Đối chiếu khớp công bố:** Số đo của nhóm khớp **100%** (`0` sai khác) với cả bảng gộp lẫn bảng từng sequence trong `student_pack/model_report.json` cho cả v1 và v2.

### Kiểm độ nhạy giao thức (Sensitivity Analysis)

| Phép thử giao thức | v1 | v2 | Chênh lệch (`v2 - v1`) | Ý nghĩa kiểm chứng |
| --- | --- | --- | --- | --- |
| Chuẩn công bố (`BEV IoU >= 0,3`, micro, class-agnostic) | Recall `83,4% (5683/6816)` · Prec `96,8% (5683/5869)` · IDSW `49` · Frag `207` | Recall `79,8% (5438/6816)` · Prec `95,9% (5438/5673)` · IDSW `94` · Frag `225` | Recall `-3,60` điểm % · Prec `-0,97` điểm % · IDSW `+45` · Frag `+18` | Mốc tái lập chuẩn. |
| Nới ngưỡng `--iou 0.1` | Recall `83,7% (5704/6816)` · Prec `97,2% (5704/5869)` · IDSW `51` · Frag `204` | Recall `80,1% (5459/6816)` · Prec `96,2% (5459/5673)` · IDSW `96` · Frag `222` | Recall `-3,59` điểm % · Prec `-0,97` điểm % · IDSW `+45` | Mức suy giảm của v2 gần như bất biến (`-3,59` điểm %). Đáng chú ý: riêng `sequence_03` tăng đúng `+17` TP ở **cả v1 lẫn v2** (`869→886` và `825→842`), gợi ý có các hộp bị lệch vị trí/lệch frame cố định giữa nhãn và dự đoán. |
| Siết ngưỡng `--iou 0.5` | Recall `82,1% (5598/6816)` · Prec `95,4% (5598/5869)` · IDSW `48` · Frag `221` | Recall `78,6% (5359/6816)` · Prec `94,5% (5359/5673)` · IDSW `92` · Frag `233` | Recall `-3,51` điểm % · Prec `-0,92` điểm % · IDSW `+44` | Kết luận không thay đổi khi siết ngưỡng IoU lên `0,5`. |
| Siết chặt `--iou 0.7` | Recall `70,3% (4792/6816)` · Prec `81,6% (4792/5869)` · IDSW `47` · Frag `345` | Recall `66,2% (4509/6816)` · Prec `79,5% (4509/5673)` · IDSW `87` · Frag `329` | Recall `-4,15` điểm % · Prec `-2,17` điểm % · IDSW `+40` | Khi đòi hỏi định vị chính xác cao (`IoU >= 0,7`), mức suy giảm của v2 còn **nặng hơn** (`-4,15` điểm % Recall, `-2,17` điểm % Precision). |
| Đổi định nghĩa `--consecutive-idsw` | IDSW `27` (giảm `22` so với `49`, tức `44,9%` IDSW xảy ra sau gián đoạn) | IDSW `51` (giảm `43` so với `94`, tức `45,7%` IDSW xảy ra sau gián đoạn) | IDSW `+24` (`+88,9%`, gần gấp đôi) | Gần một nửa số IDSW ở cả hai bản xảy ra sau khi bị mất khớp/qua khoảng đứt dữ liệu (`last_f < f - 1`), nhưng ngay cả trên **2 frame khớp liền kề**, v2 vẫn tăng gần gấp đôi IDSW (`27 → 51`; riêng `sequence_02` tăng từ `0 → 6`). Do đó không thể đổ toàn bộ tăng IDSW cho khoảng đứt dữ liệu. |
| Gộp trung bình đều 5 sequence (`macro-average`) | Recall `83,34%` · Prec `96,52%` | Recall `79,69%` · Prec `95,51%` | Recall `-3,65` điểm % · Prec `-1,01` điểm % | Khớp sát micro-average; kết luận không nhạy với cách gộp. |
| Khớp có xét class (`class-aware`, IoU ≥ `0,3`) | Recall `82,8% (5642/6816)` (`41` cặp TP lệch class) | Recall `78,6% (5357/6816)` (`81` cặp TP lệch class) | Recall `-4,18` điểm % (`+40` cặp lệch class, tăng `97,6%`) | Giao thức class-agnostic của đội mô hình đã **che bớt** lỗi phân loại tăng gần gấp đôi ở v2 (`41 → 81` cặp khớp sai class); khi xét class, khoảng cách suy giảm nới rộng từ `-3,60` thành `-4,18` điểm %. |
