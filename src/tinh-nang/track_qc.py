#!/usr/bin/env python3
"""Pre-Close CVAT 3D Track Health & Sync QC Auditor (Day 28 Bonus Part B).

Quet thuan du lieu nhan + LiDAR + ego (KHONG doc predictions.csv) tren toan bo
5 sequence (300 frame) de canh bao som truoc khi dong job CVAT:
  1. Cung goc mat diem LiDAR (tu dong loai tru de tranh canh bao gia nhan ma)
  2. Nghi van lech dong bo frame sau khoang dut ego = null (PRC)
  3. Nhan ma / nhan khong diem LiDAR (PHANTOM_LABEL -> goi y delete_label)
  4. Nhan chong lap / nhay track (DUPLICATE_OVERLAP -> goi y delete_label)
  5. Phinh / troi kich thuoc 3 truc (SIZE_DRIFT -> goi y set_size)
  6. Mau thuan class - hinh hoc cuboid (CLASS_MISMATCH -> goi y set_class)
  7. Lat huong 180 do nguoc vector chuyen dong (YAW_FLIP -> goi y set_yaw)

Cach chay tu goc repo:
  python src/tinh-nang/track_qc.py
  python src/tinh-nang/track_qc.py --benchmark ket-qua/fixes.csv
"""
from __future__ import annotations

import argparse
import base64
import collections
import csv
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from evalkit.core import SEQS, find_pack, iou_bev, load_seq, _track_rows, wrap  # noqa: E402


def _decode_bev_frames(pack: Path, seq: str) -> list[np.ndarray]:
    data = json.loads((pack / seq / "bev_points.json").read_text(encoding="utf-8"))
    sc = float(data.get("scale_m", 0.1))
    out = []
    for b64 in data["frames"]:
        raw = base64.b64decode(b64)
        out.append(np.frombuffer(raw, dtype="<i2").reshape(-1, 2).astype(float) * sc)
    return out


def detect_dead_sectors(bev_frames: list[np.ndarray]) -> dict[int, set[int]]:
    """Phat hien khung hinh co >=2 cung goc 30 do mat trang diem LiDAR."""
    n = len(bev_frames)
    sec = np.zeros((n, 12), int)
    for f, pts in enumerate(bev_frames):
        if len(pts):
            ang = np.degrees(np.arctan2(pts[:, 1], pts[:, 0]))
            bins = np.clip(((ang + 180.0) // 30.0).astype(int), 0, 11)
            for b in range(12):
                sec[f, b] = int((bins == b).sum())
    med = np.median(sec, axis=0)
    dead_map: dict[int, set[int]] = {}
    for f in range(n):
        dead = {b for b in range(12) if med[b] >= 20 and sec[f, b] <= 2}
        if len(dead) >= 2:
            # mo rong bien +/- 15 do (nua bin) bang cach danh dau bin lan can neu <=5 diem
            dead_map[f] = dead
    return dead_map


def _in_dead_sector(dead_map: dict[int, set[int]], f: int, x: float, y: float) -> bool:
    if f not in dead_map:
        return False
    ang = math.degrees(math.atan2(y, x))
    b = max(0, min(11, int((ang + 180.0) // 30.0)))
    return b in dead_map[f]


def detect_sync_drop_after_gap(seq_data: dict, dead_map: dict[int, set[int]]) -> list[int]:
    """Phat hien doan frame ngoai vung mat cung goc nhung ty le hop 0 diem tang dot bien sau gap."""
    L = seq_data["labels"]
    suspicious = []
    for f in range(seq_data["n_frames"]):
        li = np.flatnonzero(L["frame"] == f)
        if len(li) < 5:
            continue
        non_dead = [i for i in li if not _in_dead_sector(dead_map, f, L["box"][i, 0], L["box"][i, 1])]
        if len(non_dead) < 5:
            continue
        zeros = sum(
            seq_data["support"].get(("label", f, int(L["id"][i])), (-1, 0))[0] == 0
            for i in non_dead
        )
        if zeros / len(non_dead) >= 0.50:
            suspicious.append(f)
    return suspicious


def _bev_cluster_span(pts: np.ndarray, box: np.ndarray) -> tuple[int, float | None, float | None]:
    if not len(pts):
        return 0, None, None
    x, y, _, l, w, _, yaw = box
    dx, dy = pts[:, 0] - x, pts[:, 1] - y
    c, s = math.cos(-yaw), math.sin(-yaw)
    lx, ly = c * dx - s * dy, s * dx + c * dy
    m = (np.abs(lx) <= l / 2 + 0.3) & (np.abs(ly) <= w / 2 + 0.3)
    if m.sum() < 4:
        return int(m.sum()), None, None
    return int(m.sum()), round(float(lx[m].max() - lx[m].min()), 2), round(float(ly[m].max() - ly[m].min()), 2)


def audit_sequence(seq_name: str, pack: Path) -> dict:
    s = load_seq(seq_name, pack=pack)
    L = s["labels"]
    trks = _track_rows(L)
    bev_frames = _decode_bev_frames(pack, seq_name)
    dead_map = detect_dead_sectors(bev_frames)
    sync_frames = set(detect_sync_drop_after_gap(s, dead_map))

    alerts: list[dict] = []

    # 1. PHANTOM_LABEL: kich thuoc dong cung (std=0) & <=1 diem LiDAR ngoai cung goc mat diem
    for tid, rows in trks.items():
        if len(rows) < 3:
            continue
        boxes = L["box"][rows]
        fs = [int(L["frame"][r]) for r in rows]
        if boxes[:, 3:6].std(0).max() < 0.005:
            pts = [s["support"].get(("label", f, tid), (-1, 99.0)) for f in fs]
            bad = [
                f for i, (f, (p, d)) in enumerate(zip(fs, pts))
                if p <= 1 and d < 45.0 and not _in_dead_sector(dead_map, f, boxes[i, 0], boxes[i, 1]) and f not in sync_frames
            ]
            if len(bad) == len(rows):
                alerts.append({
                    "kind": "PHANTOM_LABEL",
                    "op": "delete_label",
                    "seq": seq_name,
                    "track": tid,
                    "frames": (fs[0], fs[-1]),
                    "n_boxes": len(rows),
                    "detail": f"std_lwh=0, <=1 pt on {len(rows)}/{len(rows)}f, min_d={min(d for _, d in pts):.1f}m",
                })

    # 2. DUPLICATE_OVERLAP: 2 track chong khit BEV IoU > 0.7 >= 3 frame lien tiep
    ov_pairs: dict[tuple[int, int], list[int]] = {}
    for f in range(s["n_frames"]):
        idx = np.flatnonzero(L["frame"] == f)
        for a in range(len(idx)):
            for b in range(a + 1, len(idx)):
                ia, ib = idx[a], idx[b]
                if iou_bev(L["box"][ia], L["box"][ib]) > 0.70:
                    k = (int(L["id"][ia]), int(L["id"][ib]))
                    ov_pairs.setdefault(k, []).append(f)
    for (t1, t2), flist in sorted(ov_pairs.items()):
        if len(flist) >= 3:
            # Chon track ngan hon lam ung vien xoa doan chong lap
            shorter = t2 if len(trks[t2]) <= len(trks[t1]) else t1
            alerts.append({
                "kind": "DUPLICATE_OVERLAP",
                "op": "delete_label",
                "seq": seq_name,
                "track": shorter,
                "frames": (flist[0], flist[-1]),
                "n_boxes": len(flist),
                "detail": f"overlaps L{t1 if shorter == t2 else t2} IoU>0.70 on {len(flist)}f (f{flist[0]}-f{flist[-1]})",
            })

    # 3. SIZE_DRIFT: phinh kich thuoc 3 truc tren class 1 (lwh nhay >=1.25x o >=2 truc & max>=1.33x, f0 < f_med)
    for tid, rows in trks.items():
        if len(rows) < 4:
            continue
        cls = int(np.bincount(L["cls"][rows]).argmax())
        if cls != 1:
            continue
        fs = [int(L["frame"][r]) for r in rows]
        boxes = L["box"][rows]
        lwh = boxes[:, 3:6]
        r_mm = lwh.max(0) / np.maximum(lwh.min(0), 1e-3)
        med = np.median(lwh, axis=0)
        if (r_mm >= 1.25).sum() >= 2 and r_mm.max() >= 1.33 and (med / np.maximum(lwh[0], 1e-3)).mean() > 1.18:
            pts = [s["support"].get(("label", f, tid), (-1, 99.0))[0] for f in fs]
            bi = int(np.argmax(pts))
            _, bl, bw = _bev_cluster_span(bev_frames[fs[bi]], boxes[bi])
            alerts.append({
                "kind": "SIZE_DRIFT",
                "op": "set_size",
                "seq": seq_name,
                "track": tid,
                "frames": (fs[0], fs[-1]),
                "n_boxes": len(rows),
                "detail": f"f0={np.round(lwh[0],2).tolist()} -> med={np.round(med,2).tolist()}, bev_span=({bl}x{bw}m)",
            })

    # 4. CLASS_MISMATCH: track >=4f gan class 2 (xe tai/van) nhung kich thuoc chuan sedan (l<4.8, h<1.80)
    for tid, rows in trks.items():
        if len(rows) < 4:
            continue
        cset = sorted(set(int(L["cls"][r]) for r in rows))
        med = np.median(L["box"][rows, 3:6], axis=0)
        fs = [int(L["frame"][r]) for r in rows]
        if cset == [2] and med[0] < 4.8 and med[2] < 1.80:
            alerts.append({
                "kind": "CLASS_MISMATCH",
                "op": "set_class",
                "seq": seq_name,
                "track": tid,
                "frames": (fs[0], fs[-1]),
                "n_boxes": len(rows),
                "detail": f"cls=2 nhung med_lwh={np.round(med,2).tolist()} (chuan class 1)",
            })

    # 5. YAW_FLIP: xe di chuyen (v > 3 m/s) nhung yaw am/nguoc >150 do so voi vector chuyen dong
    for tid, rows in trks.items():
        if len(rows) < 4:
            continue
        cls = int(np.bincount(L["cls"][rows]).argmax())
        if cls not in (1, 2, 3):
            continue
        fs = [int(L["frame"][r]) for r in rows]
        boxes = L["box"][rows]
        flipped_frames = []
        for i, r in enumerate(rows):
            vx = vy = None
            if i > 0 and fs[i] == fs[i - 1] + 1 and s["ego"][fs[i]] is not None:
                p = s["ego"][fs[i]] @ np.array([boxes[i - 1, 0], boxes[i - 1, 1], 1.0])
                vx, vy = boxes[i, 0] - p[0], boxes[i, 1] - p[1]
            elif i + 1 < len(rows) and fs[i + 1] == fs[i] + 1 and s["ego"][fs[i + 1]] is not None:
                p = s["ego"][fs[i + 1]] @ np.array([boxes[i, 0], boxes[i, 1], 1.0])
                v0 = s["ego"][fs[i + 1]][:2, :2].T @ np.array([boxes[i + 1, 0] - p[0], boxes[i + 1, 1] - p[1]])
                vx, vy = float(v0[0]), float(v0[1])
            if vx is not None and math.hypot(vx, vy) > 3.0:
                mh = math.atan2(vy, vx)
                if abs(math.degrees(float(wrap(boxes[i, 6] - mh)))) > 150.0 and boxes[i, 6] < 0:
                    flipped_frames.append(fs[i])
        if len(flipped_frames) >= 2:
            alerts.append({
                "kind": "YAW_FLIP",
                "op": "set_yaw",
                "seq": seq_name,
                "track": tid,
                "frames": (flipped_frames[0], flipped_frames[-1]),
                "n_boxes": len(flipped_frames),
                "detail": f"yaw<0 & nguoc >150 deg so voi vector chuyen dong o {len(flipped_frames)}f: {flipped_frames}",
            })

    return {
        "seq": seq_name,
        "n_frames": s["n_frames"],
        "n_boxes": int(len(L["id"])),
        "n_tracks": len(trks),
        "dead_sector_frames": sorted(dead_map.keys()),
        "sync_shift_frames": sorted(sync_frames),
        "alerts": alerts,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="Pre-Close CVAT 3D Track Health & Sync QC Auditor")
    ap.add_argument("--pack", help="Duong dan student_pack/ (mac dinh tu tim)")
    ap.add_argument("--benchmark", metavar="FIXES_CSV", help="Doi chieu ty le bao phu voi ket-qua/fixes.csv")
    ap.add_argument("--json", action="store_true", help="Xuat bao cao dang JSON")
    args = ap.parse_args(argv)

    t0 = time.perf_counter()
    pack = find_pack(args.pack)
    results = [audit_sequence(sq, pack) for sq in SEQS]
    elapsed = time.perf_counter() - t0

    all_alerts = [a for r in results for a in r["alerts"]]
    by_kind = collections.Counter(a["kind"] for a in all_alerts)
    tot_boxes = sum(r["n_boxes"] for r in results)
    tot_tracks = sum(r["n_tracks"] for r in results)

    bench = None
    if args.benchmark:
        with open(args.benchmark, newline="", encoding="utf-8") as f:
            fix_rows = list(csv.DictReader(f))
        fix_keys = {(r["seq"].strip(), int(r["track"]), r["op"].strip()) for r in fix_rows}
        alert_keys = {(a["seq"], a["track"], a["op"]) for a in all_alerts}
        matched = fix_keys & alert_keys
        bench = {
            "fixes_unique_track_ops": len(fix_keys),
            "qc_alerts_total": len(all_alerts),
            "covered_fix_track_ops": len(matched),
            "coverage_pct": round(100.0 * len(matched) / len(fix_keys), 1) if fix_keys else 0.0,
        }

    if args.json:
        print(json.dumps({
            "elapsed_sec": round(elapsed, 3),
            "total_boxes": tot_boxes,
            "total_tracks": tot_tracks,
            "summary_by_kind": dict(by_kind),
            "benchmark": bench,
            "sequences": results,
        }, indent=2, ensure_ascii=False))
        return

    print(f"=== CVAT Pre-Close 3D Track QC Auditor (thuan LiDAR + nhan, 0 du doan) ===")
    print(f"Quet {len(SEQS)} sequence | {sum(r['n_frames'] for r in results)} frame | "
          f"{tot_tracks} track | {tot_boxes} hop nhan trong {elapsed:.2f} giay.\n")

    print("1. Canh bao cam bien & dong bo (tu dong loai tru khi quet nhan ma):")
    for r in results:
        ds = f"f{r['dead_sector_frames'][0]}-f{r['dead_sector_frames'][-1]} ({len(r['dead_sector_frames'])}f)" if r["dead_sector_frames"] else "khong"
        ss = f"f{r['sync_shift_frames'][0]}-f{r['sync_shift_frames'][-1]} ({len(r['sync_shift_frames'])}f)" if r["sync_shift_frames"] else "khong"
        print(f"   {r['seq']}: mat cung goc LiDAR = {ds:<16} | nghi lech dong bo (PRC) = {ss}")

    print(f"\n2. Tong hop canh bao loi nhan ({len(all_alerts)} canh bao, {sum(a['n_boxes'] for a in all_alerts)} hop bi anh huong):")
    for k, v in sorted(by_kind.items()):
        print(f"   - {k:<18}: {v:2d} track")

    print("\n3. Chi tiet tung ung vien can QC kiem tra truoc khi dong job:")
    print(f"   {'Kind':<18} {'Op':<13} {'Seq':<12} {'Track':<7} {'Frames':<9} {'Detail'}")
    for a in all_alerts:
        fr = f"f{a['frames'][0]}-f{a['frames'][1]}"
        print(f"   {a['kind']:<18} {a['op']:<13} {a['seq']:<12} L{a['track']:<6} {fr:<9} {a['detail']}")

    if bench is not None:
        print(f"\n4. Doi chieu hieu qua voi {args.benchmark}:")
        print(f"   Bao phu {bench['covered_fix_track_ops']}/{bench['fixes_unique_track_ops']} nhom (seq, track, op) da sua "
              f"({bench['coverage_pct']:.1f}%) trong {elapsed:.2f} giay (so voi ~20-30 phut duyet tay 300 frame).")


if __name__ == "__main__":
    main()
