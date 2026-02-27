"""
logic/inference_forward.py
--------------------------
Suy diễn tiến (Forward Chaining):
  - suy_dien_tien_queue_stack : chiến lược queue / stack
  - suy_dien_tien_min_max     : chiến lược min / max (theo chỉ số luật)
"""

from collections import deque


def suy_dien_tien_queue_stack(
    tap_luat: dict,
    tap_gia_thiet_ban_dau: set,
    ket_luan_can_chung_minh: str,
    chien_luoc: str = "queue",
) -> tuple[list, str]:
    """
    Suy diễn tiến theo hàng đợi (Queue) hoặc ngăn xếp (Stack).

    Args:
        tap_luat: Dict { id: (set[premises], conclusion) }.
        tap_gia_thiet_ban_dau: Tập giả thiết ban đầu.
        ket_luan_can_chung_minh: Kết luận cần chứng minh.
        chien_luoc: "queue" (FIFO) hoặc "stack" (LIFO).

    Returns:
        (log_buoc_giai, ket_qua_str)
    """
    def fmt_set(s):
        return ",".join(map(str, sorted(s))) if s else "Æ"

    def fmt_list(l):
        return ",".join(map(str, l)) if l else "Æ"

    TG = tap_gia_thiet_ban_dau.copy()
    R = set(tap_luat.keys())
    VET = []
    THOA = deque()
    log = []

    for id_luat in range(1, len(tap_luat) + 1):
        if id_luat in R:
            ve_trai, _ = tap_luat[id_luat]
            if ve_trai.issubset(TG):
                THOA.append(id_luat)

    log.append({"r": "", "THOA": fmt_list(list(THOA)), "TG": fmt_set(TG), "R": fmt_set(R), "VET": fmt_list(VET)})

    while THOA and (ket_luan_can_chung_minh not in TG):
        r = THOA.popleft() if chien_luoc == "queue" else THOA.pop()
        if r not in R:
            continue
        _, ket_luan_moi = tap_luat[r]
        if ket_luan_moi not in TG:
            TG.add(ket_luan_moi)
            VET.append(r)
            R.remove(r)
            for id_luat_moi in range(1, len(tap_luat) + 1):
                if id_luat_moi in R and id_luat_moi not in THOA:
                    ve_trai, _ = tap_luat[id_luat_moi]
                    if ve_trai.issubset(TG):
                        THOA.append(id_luat_moi)
        log.append({"r": str(r), "THOA": fmt_list(list(THOA)), "TG": fmt_set(TG), "R": fmt_set(R), "VET": fmt_list(VET)})

    ket_qua = (
        f"✅ Đúng. Đã tìm thấy kết luận '{ket_luan_can_chung_minh}'."
        if ket_luan_can_chung_minh in TG
        else f"😥 Sai. Không thể chứng minh được kết luận '{ket_luan_can_chung_minh}'."
    )
    return log, ket_qua


def suy_dien_tien_min_max(
    tap_luat: dict,
    tap_gia_thiet_ban_dau: set,
    ket_luan_can_chung_minh: str,
    chien_luoc: str = "min",
) -> tuple[list, str]:
    """
    Suy diễn tiến theo chiến lược MIN (ưu tiên luật chỉ số nhỏ)
    hoặc MAX (ưu tiên luật chỉ số lớn).

    Returns:
        (log_final, ket_qua_str)
    """
    def fmt_set(s):
        return ",".join(map(str, sorted(s))) if s else "Æ"

    def fmt_list(l):
        return ",".join(map(str, l)) if l else "Æ"

    TG = tap_gia_thiet_ban_dau.copy()
    R = set(tap_luat.keys())
    VET = []
    log = []

    while True:
        THOA = [i for i in R if tap_luat[i][0].issubset(TG) and tap_luat[i][1] not in TG]
        log.append({
            "r": "" if not VET else str(VET[-1]),
            "THOA": fmt_list(sorted(THOA)),
            "TG": fmt_set(TG),
            "R": fmt_set(R),
            "VET": fmt_list(VET),
        })
        if not THOA or (ket_luan_can_chung_minh in TG):
            break
        r = min(THOA) if chien_luoc == "min" else max(THOA)
        _, ket_luan_moi = tap_luat[r]
        TG.add(ket_luan_moi)
        VET.append(r)
        R.remove(r)

    # Dịch chuyển cột 'r' sang trái 1 bước để khớp với thứ tự hiển thị
    for i in range(len(log) - 1):
        log[i]["r"] = log[i + 1]["r"]
    log[-1]["r"] = ""

    ket_qua = (
        f"✅ Đúng. Đã tìm thấy kết luận '{ket_luan_can_chung_minh}'."
        if ket_luan_can_chung_minh in TG
        else f"😥 Sai. Không thể chứng minh được kết luận '{ket_luan_can_chung_minh}'."
    )
    return log, ket_qua
