"""Ghi đáp án hiện hành (sau các thay đổi năm 2026) bên cạnh đáp án mốc 01/07/2025 cho bộ v0.3.

Theo góp ý mentor (06/12/2026): vòng 2 giữ phạm vi mốc 01/07/2025; với các câu bị thay đổi năm 2026
ảnh hưởng thì ghi cả đáp án mốc 2025 và đáp án hiện hành, chấp nhận cả hai khi chấm. Đáp án chính
`gold_answer.text` giữ nguyên; thêm `gold_answer.current_2026 = {text, as_of, changes}`.

Ba thay đổi (nguồn trong docs/changes_2026.md):
  - Đồng Nai: thành phố trực thuộc trung ương từ 30/04/2026 (NQ 30/2026/QH16); 10 xã thành phường
    (NQ 237/NQ-UBTVQH16) -> 95 ĐVHC cấp xã gồm 33 phường, 62 xã.
  - Quảng Ninh: thành phố trực thuộc trung ương từ 01/09/2026 (NQ 36/2026/QH16).
  - Bắc Ninh: thành phố trực thuộc trung ương từ 20/09/2026 (NQ 39/2026/QH16); 12 xã thành phường
    (NQ 388/NQ-UBTVQH16) -> 99 ĐVHC cấp xã gồm 45 phường, 54 xã.

Chạy: python scripts/add_current_2026.py   (idempotent; ghi đè current_2026 nếu đã có)
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "data/benchmark/benchmark_v0.3.jsonl"
AS_OF = "2026-12-01"


# Đáp án hiện hành viết tay từng câu: chỉ đổi phần nói về tình trạng HIỆN NAY; phần lịch sử
# (trước 01/07/2025, hợp nhất năm 2025, địa chỉ cũ trong ngoặc) giữ "tỉnh" như cũ.
DN, QN, BN = "Đồng Nai", "Quảng Ninh", "Bắc Ninh"
CURRENT = {
    "P-T-A05": ([BN], "Bắc Giang hợp nhất với Bắc Ninh thành tỉnh Bắc Ninh (01/07/2025), nay là thành phố Bắc Ninh; trung tâm chính trị - hành chính đặt tại khu vực Bắc Giang cũ."),
    "P-V-C06": ([QN], "Thành phố Quảng Ninh (tỉnh Quảng Ninh không hợp nhất năm 2025, từ 01/09/2026 là thành phố trực thuộc trung ương)."),
    "P-V-D05": ([BN], "Trước: TP Bắc Ninh. Sau: tỉnh Bắc Ninh mới (hợp nhất Bắc Ninh và Bắc Giang), nay là thành phố Bắc Ninh, đặt trung tâm hành chính tại khu vực tỉnh Bắc Giang cũ."),
    "A-0017": ([DN], "Tỉnh Bình Phước không còn là đơn vị hành chính cấp tỉnh riêng: từ 01/07/2025 đã hợp nhất với Đồng Nai thành tỉnh Đồng Nai, nay là thành phố Đồng Nai."),
    "A-0020": ([BN], "Thành phố Bắc Ninh (trước 20/09/2026 là tỉnh Bắc Ninh) được hình thành từ Bắc Giang và Bắc Ninh."),
    "A-0036": ([DN], "Thành phố Đồng Nai (trước 30/04/2026 là tỉnh Đồng Nai) được hình thành từ Bình Phước và Đồng Nai."),
    "A-0048": ([BN], "99 đơn vị hành chính cấp xã, gồm 54 xã và 45 phường (từ 20/09/2026, NQ 388/NQ-UBTVQH16 thành lập 12 phường trên cơ sở 12 xã)."),
    "A-0078": ([DN], "95 đơn vị hành chính cấp xã, gồm 62 xã và 33 phường (từ 30/04/2026, NQ 237/NQ-UBTVQH16 thành lập 10 phường trên cơ sở 10 xã)."),
    "A-0081": ([BN], "Phường Hương Mạc (thành phố Từ Sơn, tỉnh Bắc Ninh) đã được sắp xếp cùng phường Châu Khê và phường Phù Khê thành phường Phù Khê, nay thuộc thành phố Bắc Ninh."),
    "A-0101": ([QN], "Xã Bản Sen (huyện Vân Đồn, tỉnh Quảng Ninh) đã được sắp xếp cùng thị trấn Cái Rồng, xã Bình Dân, xã Đài Xuyên, xã Đoàn Kết, xã Đông Xá, xã Hạ Long, xã Minh Châu, xã Ngọc Vừng, xã Quan Lạn, xã Thắng Lợi và xã Vạn Yên thành đặc khu Vân Đồn, nay thuộc thành phố Quảng Ninh."),
    "A-0112": ([DN], "Xã Xuân Hưng (huyện Xuân Lộc, tỉnh Đồng Nai) đã được sắp xếp cùng xã Xuân Hòa và phần còn lại của xã Xuân Tâm thành xã Xuân Hòa, nay thuộc thành phố Đồng Nai."),
    "B-0002": ([BN], "Câu hỏi có tiền giả định sai: thành phố Bắc Giang không còn là đơn vị hành chính, vì cấp huyện kết thúc hoạt động từ 01/07/2025. Tỉnh Bắc Giang cũng đã hợp nhất vào tỉnh Bắc Ninh, nay là thành phố Bắc Ninh. Địa bàn cũ nay thuộc các xã, phường trực thuộc thành phố Bắc Ninh."),
    "B-0022": ([QN], "Câu hỏi có tiền giả định sai: huyện Đầm Hà không còn là đơn vị hành chính, vì cấp huyện kết thúc hoạt động từ 01/07/2025. Địa bàn cũ nay thuộc các xã, phường trực thuộc thành phố Quảng Ninh."),
    "B-0033": ([DN], "Câu hỏi có tiền giả định sai: huyện Long Thành không còn là đơn vị hành chính, vì cấp huyện kết thúc hoạt động từ 01/07/2025. Địa bàn cũ nay thuộc các xã, phường trực thuộc thành phố Đồng Nai."),
    "B-0040": ([QN], "Không. Xã Cái Chiên thuộc nhóm đơn vị hành chính cấp xã không thực hiện sắp xếp năm 2025, giữ nguyên và nay trực thuộc thành phố Quảng Ninh."),
    "B-0043": ([DN], "Không. Xã Thanh Sơn (huyện Định Quán, tỉnh Đồng Nai) thuộc nhóm đơn vị hành chính cấp xã không thực hiện sắp xếp năm 2025, giữ nguyên và nay trực thuộc thành phố Đồng Nai."),
    "C-0020": ([DN], "Có, giáp Vương quốc Campuchia (Campuchia), vì tỉnh Bình Phước đã hợp nhất với tỉnh Đồng Nai thành tỉnh Đồng Nai (01/07/2025), nay là thành phố Đồng Nai."),
    "C-0024": ([BN], "Đúng. Thành phố Hà Nội giữ nguyên không sắp xếp (NQ 202 K24), và theo NQ 202 K3 và K5, cả tỉnh Thái Nguyên mới và tỉnh Bắc Ninh mới (nay là thành phố Bắc Ninh) đều giáp thành phố Hà Nội."),
    "D-0011": ([QN], "Trước 01/07/2025: là hai huyện (cấp huyện) thuộc tỉnh Quảng Ninh. Sau 01/07/2025: chuyển thành đặc khu Vân Đồn và đặc khu Cô Tô (đơn vị hành chính cấp xã), nay trực thuộc thành phố Quảng Ninh."),
}


def main() -> int:
    rows = [json.loads(l) for l in BENCH.read_text(encoding="utf-8").splitlines() if l.strip()]
    seen = set()
    for r in rows:
        if r["id"] in CURRENT:
            changes, text = CURRENT[r["id"]]
            r["gold_answer"]["current_2026"] = {"text": text, "as_of": AS_OF, "changes": changes}
            seen.add(r["id"])
    missing = set(CURRENT) - seen
    assert not missing, missing
    BENCH.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(f"Ghi current_2026 cho {len(seen)} câu -> {BENCH.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
