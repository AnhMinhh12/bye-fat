"""
logic/inference_backward.py
---------------------------
Suy diễn lùi (Backward Chaining):
  - suy_dien_lui         : đệ quy thuần (có bảo vệ chu trình)
  - suy_dien_lui_theo_FPG: dùng FPG + khoảng cách để chọn luật
"""

from collections import deque

from logic.fpg_builder import (
    xay_dung_do_thi_FPG,
    tinh_khoang_cach_cho_luat,
)


def suy_dien_lui(
    tap_luat: dict,
    tap_gia_thiet_ban_dau: set,
    goal: str,
    chien_luoc: str = "min",
) -> tuple[bool, list, list]:
    """
    Suy diễn lùi thuần (đệ quy + backtracking).
    Có bảo vệ chu trình: không chứng minh lại mục tiêu đang xét dở.

    Args:
        tap_luat: Dict { id: (set[premises], conclusion) }.
        tap_gia_thiet_ban_dau: Tập giả thiết ban đầu.
        goal: Kết luận cần chứng minh.
        chien_luoc: "min" (ưu tiên luật nhỏ) hoặc "max".

    Returns:
        (thanh_cong, vet_luat, trace)
    """
    TG = set(tap_gia_thiet_ban_dau)
    vet_luat: list = []
    trace: list = []

    # Bảo vệ chu trình: tập các mục tiêu đang được prove
    dang_chung_minh: set = set()

    ds_luat = sorted(
        tap_luat.items(),
        key=lambda x: x[0],
        reverse=(chien_luoc == "max"),
    )

    def prove(muctieu: str) -> bool:
        # Tránh chu trình
        if muctieu in dang_chung_minh:
            return False
        trace.append(muctieu)

        # Đã có trong giả thiết
        if muctieu in TG:
            return True

        # Tìm luật có kết luận == muctieu
        luat_phu_hop = [
            (idx, ve_trai)
            for idx, (ve_trai, ve_phai) in ds_luat
            if ve_phai == muctieu
        ]
        if not luat_phu_hop:
            return False

        dang_chung_minh.add(muctieu)
        for idx, ve_trai in luat_phu_hop:
            ok = True
            for subgoal in ve_trai:
                if not prove(subgoal):
                    ok = False
                    break
            if ok:
                vet_luat.append(idx)
                TG.add(muctieu)
                dang_chung_minh.discard(muctieu)
                return True

        dang_chung_minh.discard(muctieu)
        return False

    thanh_cong = prove(goal)
    vet_luat = list(reversed(vet_luat))
    return thanh_cong, vet_luat, trace


def suy_dien_lui_theo_FPG(
    tap_luat: dict,
    tap_gia_thiet: set,
    ket_luan: str,
) -> tuple[bool, str, list, list]:
    """
    Suy diễn lùi theo FPG: chọn luật dựa trên khoảng cách ngắn nhất
    từ tập giả thiết đến các tiền đề.

    Returns:
        (thanh_cong, log_str, vet_luat, duong)
    """
    lines = [
        "=== SUY DIỄN LÙI THEO FPG (CHỌN LUẬT THEO KHOẢNG CÁCH) ===",
        f"Giả thiết ban đầu: {tap_gia_thiet}",
        f"Kết luận cần chứng minh: {ket_luan}\n",
    ]
    G = xay_dung_do_thi_FPG(tap_luat)
    TG = set(tap_gia_thiet)
    stack = deque([ket_luan])
    vet_luat, duong, da_xet = [], [], set()

    while stack:
        goal = stack.pop()
        duong.append(goal)
        lines.append(f"→ Xét goal: '{goal}'")

        if goal in TG:
            lines.append(f"  • '{goal}' đã có trong TG — bỏ qua.")
            continue

        cac_luat = [(i, vt) for i, (vt, vp) in tap_luat.items() if vp == goal]
        if not cac_luat:
            lines.append(f"  ✖ Không có luật nào kết luận '{goal}' ⇒ thất bại.")
            return False, "\n".join(lines), vet_luat, duong

        danh_sach = []
        for i, ve_trai in cac_luat:
            total, maxd, reach, dist = tinh_khoang_cach_cho_luat(G, TG, list(ve_trai))
            danh_sach.append((i, ve_trai, total, maxd, reach, dist))

        hop_le = [t for t in danh_sach if t[4]]
        if not hop_le:
            lines.append("  ✖ Không có luật khả thi.")
            return False, "\n".join(lines), vet_luat, duong

        hop_le.sort(key=lambda x: (x[2], x[3], len(x[1]), x[0]))
        i, ve_trai, total, maxd, _, dist_map = hop_le[0]
        lines.append(f"  ✅ Chọn R{i}: {' ^ '.join(ve_trai)} -> {goal} (total={total}, max={maxd})")
        vet_luat.append(f"R{i}")

        for m in sorted(ve_trai, key=lambda x: dist_map[x]):
            if m not in TG and m not in da_xet:
                lines.append(f"     → Cần chứng minh: {m} (dist={dist_map[m]})")
                stack.append(m)
                da_xet.add(m)
            else:
                lines.append(f"     ✓ '{m}' đã biết hoặc đã xét.")
        TG.add(goal)

    lines += ["\n=== KẾT THÚC SUY DIỄN ===", f"✅ Đã chứng minh được '{ket_luan}'.", f"Luật đã dùng: {', '.join(vet_luat)}"]
    return True, "\n".join(lines), vet_luat, duong
