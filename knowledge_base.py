"""
knowledge_base.py
-----------------
Chứa toàn bộ tri thức tĩnh của hệ chuyên gia:
- Tập luật mặc định (LUAT_DOCX_LIST)
- Các dictionary mô tả nhóm B, O, F
- Thuộc tính bổ sung (CAC_THUOC_TINH_RUT_GON)
- Hàm chuyển đổi / phân tích luật
"""

import streamlit as st

# ----------------------------------------------------------------------
# TẬP LUẬT MẶC ĐỊNH
# ----------------------------------------------------------------------
LUAT_DOCX_LIST = [
    "B0 ^ G1 -> O0", "B0 ^ G2 -> O0", "B1 ^ G1 -> O0", "B1 ^ G2 -> O0",
    "B2 ^ G1 -> O1", "B4 ^ G1 -> O1", "B4 ^ G2 -> O1",
    "B5 ^ G1 -> O2", "B5 ^ G2 -> O2",
    "O0 -> F0", "O0 ^ DISN -> F4",
    "O1 ^ HIS -> F1", "O1 ^ CALO -> F1", "O1 ^ FAT -> F1", "O1 ^ DIS -> F1", "O1 ^ DISN -> F1",
    "O1 ^ DEG ^ HIS -> F1", "O1 ^ DEG ^ CALO -> F1", "O1 ^ DEG ^ FAT -> F1", "O1 ^ DEG ^ DIS -> F1", "O1 ^ DEG ^ DISN -> F1",
    "O1 ^ HIS ^ CALO -> F2", "O1 ^ HIS ^ FAT -> F2", "O1 ^ HIS ^ DIS -> F2", "O1 ^ HIS ^ DISN -> F2",
    "O1 ^ CALO ^ FAT -> F2", "O1 ^ CALO ^ DIS -> F2", "O1 ^ CALO ^ DISN -> F2",
    "O1 ^ FAT ^ DIS -> F2", "O1 ^ FAT ^ DISN -> F2", "O1 ^ DIS ^ DISN -> F2",
    "O2 -> F3",
    "O1 ^ HIS ^ CALO ^ FAT ^ DIS -> F3", "O1 ^ HIS ^ CALO ^ FAT ^ DISN -> F3",
    "O1 ^ HIS ^ CALO ^ DIS ^ DISN -> F3", "O1 ^ HIS ^ FAT ^ DIS ^ DISN -> F3",
    "O1 ^ CALO ^ FAT ^ DIS ^ DISN -> F3",
    "O1 ^ HIS ^ CALO ^ FAT ^ DIS ^ DISN -> F3",
    "O1 ^ DISN -> F4",
]

# Chuỗi thô để hiển thị / chỉnh sửa trong Admin
LUAT_DOCX_RAW = "\n".join(LUAT_DOCX_LIST)

# Tập kết luận và trọng số mặc định (F4 > F3 > F2 > F1 > F0)
CAC_KET_LUAN_GOC = ["F4", "F3", "F2", "F1", "F0"]
TRONG_SO_F_GOC = {"F4": 4, "F3": 3, "F2": 2, "F1": 1, "F0": 0}

# ----------------------------------------------------------------------
# DICTIONARY MÔ TẢ
# ----------------------------------------------------------------------
B_NHOM_MO_TA = {
    "B0": "Thiếu cân (< 18.5)",
    "B1": "Bình thường (18.5 - 25)",
    "B2": "Thừa cân (25 - 30)",
    "B4": "Béo phì (30 - 35)",
    "B5": "Béo phì nguy hiểm (>= 35)",
}

O_NHOM_MO_TA = {
    "O0": "Không có dấu hiệu bệnh lý",
    "O1": "Có dấu hiệu bệnh lý nhẹ",
    "O2": "Dấu hiệu bệnh lý khẩn cấp",
}

F_NHOM_MO_TA = {
    "F0": "Không mắc béo phì",
    "F1": "Béo phì Mức 1",
    "F2": "Béo phì Mức 2",
    "F3": "Béo phì Mức 3",
    "F4": "Tăng cân do yếu tố khách quan (dùng thuốc, bệnh lý ngắn hạn...)",
}

# Thuộc tính bổ sung (hiển thị khi O1 hoặc O2)
CAC_THUOC_TINH_RUT_GON = {
    "HIS":  "Tiểu sử gia đình có người bị bệnh",
    "CALO": "Có thói quen ăn uống độc hại",
    "DEG":  "Có thói quen vận động thường xuyên",
    "FAT":  "Tỉ trọng mỡ lớn",
    "DIS":  "Tiền sử bệnh tật liên quan (Tiểu đường, Mỡ máu...)",
    "DISN": "Sử dụng thuốc gây giữ nước tạm thời",
}

# ----------------------------------------------------------------------
# HÀM CHUYỂN ĐỔI LUẬT
# ----------------------------------------------------------------------
def convert_luat(luat_list: list[str]) -> dict:
    """
    Chuyển list string luật → dict { id: (set[premises], conclusion) }.
    Ví dụ: "A ^ B -> C"  →  { 1: ({'A','B'}, 'C') }
    """
    tap_luat = {}
    for i, dong in enumerate(luat_list, 1):
        if '->' not in dong:
            continue
        ve_trai_str, ve_phai_str = dong.split('->')
        premises = {p.strip() for p in ve_trai_str.split('^') if p.strip()}
        conclusion = ve_phai_str.strip()
        if premises and conclusion:
            tap_luat[i] = (premises, conclusion)
    return tap_luat


def ham_phan_tich_luat(chuoi_luat_raw: str) -> dict:
    """
    Phân tích chuỗi luật thô (mỗi dòng 1 luật) → dict luật.
    Hiển thị cảnh báo Streamlit cho các dòng không hợp lệ.
    """
    tap_luat = {}
    cac_dong = [d.strip() for d in chuoi_luat_raw.split('\n') if d.strip()]

    for chi_so, dong in enumerate(cac_dong, 1):
        if '->' not in dong:
            st.warning(f"Bỏ qua dòng không hợp lệ (thiếu '->'): '{dong}'")
            continue
        try:
            ve_trai_str, ve_phai_str = dong.split('->')
            premises = {p.strip() for p in ve_trai_str.split('^') if p.strip()}
            conclusion = ve_phai_str.strip()
            if not premises or not conclusion:
                st.warning(f"Bỏ qua luật có vế rỗng: '{dong}'")
                continue
            tap_luat[chi_so] = (premises, conclusion)
        except Exception as e:
            st.warning(f"Bỏ qua luật bị lỗi cú pháp: '{dong}' (Lỗi: {e})")

    return tap_luat


# Tạo tập luật gốc ngay khi import
TAP_LUAT_GOC = convert_luat(LUAT_DOCX_LIST)
