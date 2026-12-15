# Cắt lát và phân tích theo thời gian — Cá nhân Đỗ Huy Kiên (2A202603216)

Mọi ô Recall đều ghi cả tỉ lệ (%) và tử số / mẫu số (`TP / n_gt`) theo cùng giao thức `BEV IoU >= 0,3` (tham lam, không xét class) và dùng **cùng tập hộp nhãn** cho v1 và v2 (`lab_match >= 0` tính vào tử số). Các lát có mẫu số `< 30` được đánh dấu rõ **`(ít mẫu)`**.

> *Ghi chú ánh xạ class 1–5 (xác minh theo trung vị kích thước `l×w×h` của toàn bộ nhãn trong gói dữ liệu):* Class 1 ≈ ô tô con (`4,42×1,80×1,55 m`), Class 2 ≈ xe tải/van (`5,99×2,36×2,43 m`), Class 3 ≈ xe buýt/xe cỡ lớn (`12,00×2,90×3,23 m`), Class 4 ≈ xe hai bánh/VRU (`2,30×0,80×1,40 m`), Class 5 ≈ người đi bộ/VRU (`0,80×0,80×1,70 m`).

## Bảng cắt lát chính (gộp 5 sequence)

| Nhóm lát | Lát | Định nghĩa | Recall v1 (`a/b`) | Recall v2 (`a/b`) | Chênh lệch (`v2 − v1`) | Nhận xét |
| --- | --- | --- | ---: | ---: | ---: | --- |
| **Tổng** | Toàn bộ 5 sequence | Tất cả hộp nhãn trong 300 frame | 83,4% (`5683/6816`) | 79,8% (`5438/6816`) | `-3,6` điểm % | Mốc gộp công bố (`-245` TP). |
| **Khoảng cách BEV** | **Khoảng cách 0–10 m** | `hypot(x, y) < 10 m` từ tâm hộp nhãn tới xe ego | 92,3% (`492/533`) | 91,2% (`486/533`) | `-1,1` điểm % | Cả hai bản đạt cao (>91%), v2 giảm nhẹ (`-6` TP). |
| | Khoảng cách 10–25 m | `10 m <= hypot(x, y) < 25 m` | 87,7% (`1594/1818`) | 79,8% (`1451/1818`) | **`-7,9` điểm %** | **Giảm sâu nhất theo khoảng cách** (`-143` TP, chiếm `58,4%` tổng TP mất). |
| | Khoảng cách 25–40 m | `25 m <= hypot(x, y) < 40 m` | 83,7% (`1684/2013`) | 79,3% (`1596/2013`) | `-4,4` điểm % | Giảm đáng kể (`-88` TP). |
| | Khoảng cách 40–60 m | `40 m <= hypot(x, y) < 60 m` | 80,3% (`1333/1659`) | 79,9% (`1326/1659`) | `-0,4` điểm % | Gần như không đổi (`-7` TP). |
| | Khoảng cách ≥ 60 m | `hypot(x, y) >= 60 m` | 73,1% (`580/793`) | 73,0% (`579/793`) | `-0,1` điểm % | Thấp ở **cả hai bản** do xa/điểm thưa, v2 gần như không giảm thêm (`-1` TP). |
| **Theo class (1–5)** | Class 1 (ô tô con) | `labels.cls == 1` | 82,8% (`3808/4597`) | 82,4% (`3787/4597`) | `-0,5` điểm % | Giảm nhẹ (`-21` TP); chiếm `67,4%` mẫu số nên che khuất sụt giảm cục bộ ở class khác. |
| | Class 2 (xe tải/van) | `labels.cls == 2` | 91,0% (`202/222`) | 91,0% (`202/222`) | `0,0` điểm % | Không đổi Recall (`0` TP chênh lệch), nhưng IDSW tăng nhẹ (`8 → 10`). |
| | Class 3 (xe buýt) | `labels.cls == 3` | 80,6% (`125/155`) | 80,6% (`125/155`) | `0,0` điểm % | Recall không đổi, nhưng episode lỗi `size` tăng vọt từ `0` (v1) lên `30` (v2) — **bác bỏ tuyên bố "ổn định hơn ở xe lớn"**. |
| | Class 4 (xe hai bánh) | `labels.cls == 4` | 83,9% (`1107/1320`) | 82,8% (`1093/1320`) | `-1,1` điểm % | Giảm nhẹ Recall (`-14` TP), nhưng IDSW tăng `2 → 11` và xuất hiện `7` episode `yaw` (v1: `0`). |
| | **Class 5 (người đi bộ)** | `labels.cls == 5` | **84,5% (`441/522`)** | **44,3% (`231/522`)** | **`-40,2` điểm %** | **SỤT GIẢM NGHIÊM TRỌNG NHẤT!** Riêng Class 5 mất **`210/245` TP (`85,7%` tổng suy giảm toàn tập)**, sập trên cả 5/5 sequence! |
| **Số điểm LiDAR** | `n_points == 0` | `support.csv` (`src=label`), `n_points == 0` | 7,1% (`46/649`) | 6,9% (`45/649`) | `-0,2` điểm % | Rất thấp ở cả hai bản; gồm hộp rơi vào cung góc mất điểm LiDAR (`SNS`), lệch frame (`PRC`), che khuất hoặc nhãn ma (`LBL`). |
| | `n_points` 1–7 | `1 <= n_points < 8` | 11,3% (`27/239`) | 10,9% (`26/239`) | `-0,4` điểm % | Thấp ở cả hai bản (điểm quá thưa). |
| | **`< 8` điểm LiDAR trong hộp** | `0 <= n_points < 8` (`src=label`) | **8,2% (`73/888`)** | **8,0% (`71/888`)** | **`-0,2` điểm %** | **Ranh giới vật lý cực gắt:** dưới 8 điểm cả v1 và v2 đều ~8%, không phải lỗi riêng của v2. |
| | `n_points` 8–19 | `8 <= n_points < 20` | 93,8% (`1010/1077`) | 91,5% (`985/1077`) | `-2,3` điểm % | Bước nhảy lớn từ 8% lên >91%; v2 bắt đầu giảm (`-25` TP). |
| | `n_points` 20–49 | `20 <= n_points < 50` | 91,5% (`1353/1479`) | 85,3% (`1262/1479`) | **`-6,2` điểm %** | Điểm LiDAR đầy đủ nhưng v2 giảm mạnh (`-91` TP) — dấu hiệu rõ của `MDL`. |
| | `n_points >= 50` | `n_points >= 50` | 96,3% (`3247/3372`) | 92,5% (`3120/3372`) | `-3,8` điểm % | Vật rất rõ trên LiDAR nhưng v2 vẫn mất `-127` TP. |
| **Vị trí & Khoảng đứt** | Đầu sequence (`f0–19`) | `0 <= frame <= 19` | 88,0% (`2427/2758`) | 83,8% (`2310/2758`) | `-4,2` điểm % | Cao nhất về tuyệt đối, nhưng v2 giảm mạnh nhất (`-117` TP). |
| | Giữa sequence (`f20–39`) | `20 <= frame <= 39` | 83,2% (`1808/2174`) | 79,2% (`1722/2174`) | `-4,0` điểm % | Chịu ảnh hưởng mạnh của lệch frame `seq03 f22–30` và mất cung góc `seq04 f10–24`. |
| | Cuối sequence (`f40–59`) | `40 <= frame <= 59` | 76,9% (`1448/1884`) | 74,6% (`1406/1884`) | `-2,2` điểm % | Thấp ở **cả hai bản** do 3 cửa sổ mất cung góc LiDAR rơi vào cuối sequence (`seq01 f40–54`, `seq03 f38–50`, `seq05 f38–52`). |
| | Đúng khung biên khoảng đứt | `frame ∈ {g-1, g}` với `ego[g] == null` | 93,2% (`544/584`) | 88,2% (`515/584`) | `-5,0` điểm % | Mức giảm `v1→v2` tại đúng khung biên khoảng đứt rộng hơn trung bình (`-5,0` vs `-3,6` điểm %). |
| | **Gần khoảng đứt dữ liệu (±1 frame)** | `min(|f-g|, |f-(g-1)|) <= 1` quanh mọi `ego[g]=null` | 89,9% (`968/1077`) | 85,7% (`923/1077`) | `-4,2` điểm % | Recall cao hơn phần xa gap do các cửa sổ mất cung góc `SNS` nằm xa gap, nhưng độ giảm `v1→v2` rộng hơn (`-4,2` vs `-3,5` điểm %). |
| | Gần khoảng đứt dữ liệu (±2 frame) | `min(|f-g|, |f-(g-1)|) <= 2` quanh mọi `ego[g]=null` | 89,2% (`1333/1495`) | 85,2% (`1274/1495`) | `-3,9` điểm % | Xu hướng nhất quán với ngưỡng ±1 frame. |
| | Xa khoảng đứt (>2 frame) | Phần bù của lát ±2 frame | 81,8% (`4350/5321`) | 78,3% (`4164/5321`) | `-3,5` điểm % | Mức suy giảm vẫn rất lớn (`-186` TP) ngay cả khi loại hẳn vùng gần khoảng đứt. |
| **Lát kết hợp (tự chọn)** | Vùng dễ cô lập `MDL` | `dist < 25 m` & `n_points >= 20` & xa gap (>2f) | 96,7% (`1541/1593`) | 90,1% (`1435/1593`) | **`-6,7` điểm %** | **Cô lập lỗi mô hình:** ngay ở vùng gần, dày điểm, xa khoảng đứt, v2 vẫn tụt `-6,7` điểm % (`-106` TP)! |
| | Class 5 ở vùng dễ cô lập `MDL` | `cls == 5` & `dist < 25 m` & `n_points >= 20` & xa gap | **95,3% (`121/127`)** | **28,3% (`36/127`)** | **`-66,9` điểm %** | **Bằng chứng đanh thép nhất:** v1 bắt `95,3%` người đi bộ gần rõ điểm LiDAR, còn v2 tụt xuống `28,3%`! |
| | Class 5 đủ điểm LiDAR | `cls == 5` & `n_points >= 8` | 94,5% (`433/458`) | 49,1% (`225/458`) | **`-45,4` điểm %** | Hầu như toàn bộ lỗi của v2 trên Class 5 xảy ra khi **đủ điểm LiDAR (`>= 8`)**. |
| | `seq03` đoạn lệch 1 frame (`PRC`) | `sequence_03`, `22 <= frame <= 30` | **7,6% (`9/118`)** | **7,6% (`9/118`)** | `0,0` điểm % | Cả v1 và v2 đều chỉ khớp `9/118`; nếu dịch đối chiếu `labels[f]` với `preds[f+1]` thì khớp **`109/118` (`92,4%`)**! |
| | 4 cửa sổ mất cung góc LiDAR (`SNS`) | `seq01 f40–54`, `seq03 f38–50`, `seq04 f10–24`, `seq05 f38–52` | 62,6% (`979/1565`) | 60,4% (`946/1565`) | `-2,1` điểm % | Giải thích phần lớn các hộp `n_points == 0` và Recall thấp đồng thời ở cả v1 & v2. |

### Lát chi tiết Class × Sequence (ghi rõ các lát ít mẫu `< 30`)

| Class | `sequence_01` (v1 → v2) | `sequence_02` (v1 → v2) | `sequence_03` (v1 → v2) | `sequence_04` (v1 → v2) | `sequence_05` (v1 → v2) |
| --- | --- | --- | --- | --- | --- |
| Class 1 | 85,7% (`821/958`) → 85,5% (`819/958`) | 91,8% (`713/777`) → 91,8% (`713/777`) | 73,9% (`586/793`) → 73,3% (`581/793`) | 78,9% (`878/1113`) → 78,2% (`870/1113`) | 84,7% (`810/956`) → 84,1% (`804/956`) |
| Class 2 | 90,9% (`60/66`) → 90,9% (`60/66`) | 100,0% (`4/4`) → 100,0% (`4/4`) **(ít mẫu)** | 96,0% (`24/25`) → 96,0% (`24/25`) **(ít mẫu)** | 89,7% (`26/29`) → 89,7% (`26/29`) **(ít mẫu)** | 89,8% (`88/98`) → 89,8% (`88/98`) |
| Class 3 | 96,2% (`25/26`) → 96,2% (`25/26`) **(ít mẫu)** | 96,9% (`31/32`) → 96,9% (`31/32`) | 59,1% (`26/44`) → 59,1% (`26/44`) | 71,4% (`15/21`) → 71,4% (`15/21`) **(ít mẫu)** | 87,5% (`28/32`) → 87,5% (`28/32`) |
| Class 4 | 85,2% (`393/461`) → 83,9% (`387/461`) | 90,5% (`143/158`) → 87,3% (`138/158`) | 81,9% (`163/199`) → 80,4% (`160/199`) | 71,0% (`132/186`) → 71,0% (`132/186`) | 87,3% (`276/316`) → 87,3% (`276/316`) |
| **Class 5** | **87,4% (`132/151`) → 39,1% (`59/151`) (`-48,3`pp)** | **88,9% (`96/108`) → 41,7% (`45/108`) (`-47,2`pp)** | **74,5% (`70/94`) → 36,2% (`34/94`) (`-38,3`pp)** | **80,8% (`59/73`) → 38,4% (`28/73`) (`-42,5`pp)** | **87,5% (`84/96`) → 67,7% (`65/96`) (`-19,8`pp)** |

*(Lưu ý: không rút kết luận mạnh riêng lẻ từ các ô Class 2 ở `seq02/03/04` và Class 3 ở `seq01/04` vì mẫu số `< 30`; nhận định về xe lớn được dựa trên tổng gộp Class 2 (`222`), Class 3 (`155`) và nhóm gộp `2+3` (`377` hộp).)*

---

## Lát nào suy giảm nhiều nhất từ v1 sang v2? (Lát làm thay đổi hoàn toàn kết luận)

1. **Lát Class 5 (người đi bộ / VRU) là lát làm đảo ngược hoàn toàn bức tranh gộp:**
   - Con số gộp chỉ cho thấy Recall giảm nhẹ `-3,6` điểm % (`83,4% → 79,8%`, `-245` TP), dễ tạo cảm giác "suy giảm nhỏ có thể chấp nhận".
   - Khi cắt lát theo class, **Class 5 sụt tới `-40,2` điểm %** (`84,5% [441/522]` xuống `44,3% [231/522]`, mất **`210` TP** — chiếm **`85,7%`** toàn bộ TP mất của v2), xảy ra đồng loạt trên **cả 5/5 sequence** (từ `-19,8` đến `-48,3` điểm %).
   - Trên lát cô lập **"vùng dễ"** (`Class 5` & `dist < 25 m` & `n_points >= 20` & xa gap), v1 đạt **`95,3% (121/127)`** còn v2 rơi xuống **`28,3% (36/127)`** (`-66,9` điểm %). Đây là bằng chứng không thể chối cãi về **lỗi mô hình (`MDL`)** nghiêm trọng của v2 trên nhóm người đi bộ (rủi ro an toàn cao nhất), hoàn toàn bác bỏ tuyên bố quy lỗi cho nhãn.
2. **Lát khoảng cách 10–25 m (`-7,9` điểm %, `1594/1818 → 1451/1818`) và mật độ điểm `20–49` (`-6,2` điểm %, `1353/1479 → 1262/1479`):**
   - Sự suy giảm của v2 **không nằm ở vùng xa hay ít điểm**, mà tập trung ngay ở vùng tầm trung (`10–40 m`) và vùng đủ điểm LiDAR (`>= 20` điểm: mất `91 + 127 = 218` TP trong tổng `245` TP mất!). Điều này tiếp tục bác bỏ giả thuyết cảm biến hay nhãn là nguyên nhân chính của mức giảm `v1 → v2`.
3. **Bác bỏ trực tiếp tuyên bố "ổn định hơn ở xe lớn":**
   - Recall trên Class 2 (`91,0%`, `202/222`) và Class 3 (`80,6%`, `125/155`) không tăng chút nào (`0,0` điểm %), trong khi episode lệch kích thước (`size`) trên **Class 3 tăng vọt từ `0` (v1) lên `30` (v2)** và episode lệch hướng (`yaw`) trên **Class 4 tăng từ `0` lên `7`**.

---

## Lát nào có recall thấp ở cả hai bản (khả năng không phải do mô hình v2)?

1. **Lát `< 8 điểm LiDAR trong hộp`:** v1 đạt **`8,2% (73/888)`** và v2 đạt **`8,0% (71/888)`** (`Δ = -0,2` điểm %), đặc biệt nhóm `n_points == 0` chỉ đạt **`7,1% (46/649)`** (v1) và **`6,9% (45/649)`** (v2). Có tới **`815/1133` (`71,9%`)** tổng số miss của v1 nằm ở lát `< 8` điểm! Đây là nút thắt chung không phải do riêng v2, phát sinh từ 3 nguồn phi-mô-hình:
   - **Mất cung góc LiDAR (`SNS`)** tại 4 cửa sổ cố định (`seq01 f40–54`, `seq03 f38–50`, `seq04 f10–24`, `seq05 f38–52`).
   - **Lệch 1 frame giữa nhãn và LiDAR/dự đoán (`PRC`)** tại `sequence_03 f22–30` khiến hộp nhãn đứng lệch khỏi cụm điểm thật (`med_pts = 0,0` ở `f22–27`).
   - **Che khuất / ở xa (`≥ 60 m`: `73,1%` v1 vs `73,0%` v2, `580/793 → 579/793`)** và một phần nhỏ **nhãn ma/thừa (`LBL`)** không có điểm LiDAR ở khoảng cách gần.
2. **Lát `sequence_03 f22–30`:** Recall tụt xuống **`7,6% (9/118)`** ở **cả hai bản v1 và v2** (`Δ = 0,0` điểm %), kèm Precision `sequence_03` thấp kỷ lục ở cả v1 (`86,4%`) lẫn v2 (`85,1%`). Khớp chéo `labels[f]` với `preds[f+1]` khôi phục **`109/118` (`92,4%`)** hộp → chắc chắn là lỗi quy trình lệch 1 frame (`PRC`), không phải lỗi detector.
3. **Lát cuối sequence (`f40–59`):** Recall thấp hơn hẳn đầu sequence ở cả hai bản (`76,9%` v1 / `74,6%` v2 so với `88,0%` / `83,8%` ở `f0–19`) vì 3/4 cửa sổ mất cung góc LiDAR (`SNS`) rơi vào đoạn `f38–54`.

---

## Phân tích theo thời gian và khoảng đứt dữ liệu

Tổng số episode lỗi tăng từ **`806` (v1)** lên **`1009` (v2)** (`+203` episode: `miss` `649→724`, `fp` `77→94`, `id` `55→124`, `size` `6→36`, `yaw` `5→13`, `cls` `14→18`). Bảng dưới tổng hợp phân bố khoảng đứt (`ego = null`), mật độ episode theo thời gian và các khung hình bùng phát nhiều track lỗi đồng thời (`co_eps` cao):

| Sequence | Khoảng đứt `ego = null` (`dt` ms) | Tổng ep v2 (`near_gap`) | TB ep đang mở/frame (gần gap vs thường) | Cửa sổ bùng phát lỗi đồng thời (top frame: ep v2 / ep v1) | Nguyên nhân chính của cụm bùng phát |
| --- | --- | ---: | ---: | --- | --- |
| `sequence_01` | Không có (`—`) | `210` (`0`) | `—` vs `8,03` | **`f40–54`** (`f48: 17/14`, `f50: 16/16`, `f54: 16/12`, `f43: 15/14`) & **`f2`** (`15/6`) | `f40–54`: mất cung góc LiDAR `+60°..+150°` (**`SNS`** — cả v1 & v2 đều bùng phát). `f2`: tăng riêng ở v2 (`6→15`, **`MDL`** Class 5 & IDSW). |
| `sequence_02` | `f28` (`1501`), `f49` (`1500`), `f52` (`1501`) | `119` (`12`) | `1,27` vs `4,12` | **`f6–11`** (`f10: 13/4`, `f9: 11/3`, `f6: 11/3`, `f11: 11/2`) | Không có mất cung góc LiDAR, `0/17` episode `id` nằm gần gap. Cụm `f6–11` bùng phát **riêng ở v2** (gấp 3–5 lần v1) do bỏ sót Class 5 và đổi ID (**`MDL`**). |
| `sequence_03` | `f5` (`13500`), **`f21`** (`2000`) | `249` (**`95`**) | **`13,12`** vs `8,21` | **`f22–25`** (`f22: 67/71`, `f23: 52/53`, `f24: 34/34`, `f25: 24/24`) & **`f38–50`** (`f50: 17/15`, `f48: 17/16`) | **`f22–30`**: lệch đúng `+1` frame ngay sau `gap=21` (**`PRC`** — tạo 67 ep cùng lúc ở f22 trên cả v1 & v2!). **`f38–50`**: mất cung góc LiDAR `-180°..-60°` (**`SNS`**). |
| `sequence_04` | `f4` (`1499`), `f7` (`2001`) | `217` (`29`) | `5,29` vs `7,68` | **`f18–24`** (`f23: 40/29`, `f24: 31/29`, `f21: 28/24`, `f22: 28/23`) | **`f10–24`**: mất cung góc LiDAR `0°..+120°` (**`SNS`** — riêng `f24` có `28/52` hộp nhãn `0` điểm LiDAR; `f25` bật lại còn `0/32` hộp `0` điểm!). Không có `id` ep nào sát gap (`0/26`). |
| `sequence_05` | `f3` (`2999`), **`f20`** (`13499`), `f26` (`1499`), `f29` (`1499`), `f36` (`1500`) | `214` (`69`) | `4,53` vs `6,66` | **`f42–46`** (`f45: 22/22`, `f46: 15/15`, `f44: 12/12`) & cụm `id` quanh gap (`9/23` ep `id` sát gap) | **`f38–52`**: mất cung góc LiDAR `+60°..+180°` (**`SNS`** — `f45` có `19/37`, `f46` có `18/24` hộp `0` điểm, cả v1 & v2 giống hệt nhau `22/22`). `seq05` cũng có `9/23` (`39,1%`) episode `id` của v2 rơi sát 5 khoảng đứt (`PRC`/`MDL`). |

**Tổng kết phân tích thời gian & khoảng đứt:**
- Khoảng đứt dữ liệu (`ego = null`) tạo ra 2 tác động khác biệt rõ rệt: (1) ở `sequence_03`, ngay sau `gap = 21` xảy ra **lỗi quy trình lệch 1 frame (`f22–30`, `PRC`)** làm mật độ lỗi gần gap nhảy lên `13,12` ep/frame so với `8,21` ở frame thường; (2) ở `sequence_05` (có tới 5 gap, gồm khoảng nhảy `13,5` giây tại `f20`), `9/23` (`39,1%`) episode `id` của v2 tập trung quanh gap.
- Tuy nhiên, **phần lớn lỗi tăng thêm của v2 không do khoảng đứt**: trên toàn bộ `sequence_01` (0 gap), `sequence_02` (`0/17` ep `id` gần gap), và `sequence_04` (`0/26` ep `id` gần gap), lỗi v2 vẫn tăng mạnh ở các frame xa gap — đặc biệt là bỏ sót người đi bộ (Class 5), đổi ID giữa các frame liền kề (`27 → 51`), lệch kích thước xe buýt (Class 3, `0 → 30`), và lệch hướng xe hai bánh (Class 4, `0 → 7`).
- Đếm theo frame dễ bị nhiễu nặng bởi 2 hiện tượng trên (ví dụ `seq03 f22–30` tạo ra hàng trăm lỗi frame và `67` episode mở cùng lúc tại `f22`, hay 4 cửa sổ mất cung góc `SNS` tạo ra hàng trăm frame `0` điểm); phân tích theo **episode** ở T4 sẽ cho phép tách rạch ròi từng nguyên nhân `MDL`, `LBL`, `SNS`, `PRC`.
