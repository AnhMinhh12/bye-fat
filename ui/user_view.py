"""
ui/user_view.py
---------------
Giao diện người dùng (Chế độ Chẩn đoán):
  - tinh_bmi_va_phan_loai : tính BMI, phân loại nhóm B và O
  - user_interface        : toàn bộ UI Streamlit cho người dùng
"""

import streamlit as st

from logic.inference_backward import suy_dien_lui
from graph.graph_agraph import ve_do_thi_agraph
from knowledge_base import (
    B_NHOM_MO_TA,
    O_NHOM_MO_TA,
    F_NHOM_MO_TA,
    CAC_THUOC_TINH_RUT_GON,
    CAC_KET_LUAN_GOC,
    TRONG_SO_F_GOC,
    LUAT_DOCX_RAW,
)


def tinh_bmi_va_phan_loai(
    can_nang: float,
    chieu_cao: float,
) -> tuple[float | None, str | None, str | None]:
    """
    Tính BMI và phân loại vào nhóm B (BMI) và O (dấu hiệu bệnh lý).

    Returns:
        (bmi, nhom_b, nhom_o) hoặc (None, None, None) nếu input không hợp lệ.
    """
    if chieu_cao <= 0 or can_nang <= 0:
        return None, None, None

    bmi = round(can_nang / (chieu_cao / 100) ** 2, 2)

    if bmi < 18.5:
        nhom_b, nhom_o = "B0", "O0"
    elif bmi < 25:
        nhom_b, nhom_o = "B1", "O0"
    elif bmi < 30:
        nhom_b, nhom_o = "B2", "O1"
    elif bmi < 35:
        nhom_b, nhom_o = "B4", "O1"
    else:
        nhom_b, nhom_o = "B5", "O2"

    return bmi, nhom_b, nhom_o


def user_interface(tap_luat: dict) -> None:
    """Render toàn bộ giao diện chẩn đoán béo phì cho người dùng."""
    st.header("👤 Chế độ Người dùng (Chẩn đoán Béo phì)")

    # --- Bước 1: Nhập thông số & tính BMI ---
    st.subheader("1. Chỉ số BMI và Trạng thái ban đầu")
    col1, col2, col3 = st.columns(3)
    can_nang = col1.number_input("Cân nặng (kg)", min_value=1.0, max_value=500.0, value=70.0, step=0.5)
    chieu_cao = col2.number_input("Chiều cao (cm)", min_value=1.0, max_value=300.0, value=170.0, step=0.1)
    gioi_tinh = col3.selectbox("Giới tính", ["Nam (G1)", "Nữ (G2)"])
    gioi_tinh_fact = "G1" if "Nam" in gioi_tinh else "G2"

    st.markdown("---")

    # Lưu chuỗi luật để Admin dùng
    st.session_state["tap_luat_raw_str"] = LUAT_DOCX_RAW

    bmi, nhom_b, nhom_o = tinh_bmi_va_phan_loai(can_nang, chieu_cao)
    if bmi is None:
        st.warning("Vui lòng nhập cân nặng và chiều cao hợp lệ.")
        return

    st.info(f"**BMI (kg/m²):** **`{bmi}`**")
    st.info(f"Phân loại BMI : {B_NHOM_MO_TA.get(nhom_b, nhom_b)}")
    st.info(f"Trạng thái : {O_NHOM_MO_TA.get(nhom_o, nhom_o)}")

    # --- Bước 2: Thuộc tính bổ sung (khi O1 hoặc O2) ---
    if nhom_o in ("O1", "O2"):
        st.subheader("2. Thuộc tính bổ sung (Lịch sử / Thói quen)")
        tap_gia_thiet: set = {nhom_b, gioi_tinh_fact, nhom_o}
        st.markdown(f"**Giả thiết ban đầu (GT):** `{{{', '.join(sorted(tap_gia_thiet))}}}`")
        st.markdown("---")

        col_a, col_b = st.columns(2)
        for i, (key, desc) in enumerate(CAC_THUOC_TINH_RUT_GON.items()):
            col = col_a if i % 2 == 0 else col_b
            if col.checkbox(f"**{key}:** {desc}", key=key):
                tap_gia_thiet.add(key)

        st.markdown("---")
        st.subheader("3. Kết quả Chẩn đoán")

        if st.button("Chẩn đoán Mức độ Béo phì (F0-F4)"):
            st.session_state["tap_gia_thiet"] = tap_gia_thiet
            ket_qua_mo_ta = "Không thể chẩn đoán"
            luat_su_dung: list = []

            cac_ket_luan = st.session_state.get("CAC_KET_LUAN", CAC_KET_LUAN_GOC)
            trong_so_f = st.session_state.get("TRONG_SO_F", TRONG_SO_F_GOC)
            uu_tien = sorted(cac_ket_luan, key=lambda f: trong_so_f.get(f, -1), reverse=True)

            for kl in uu_tien:
                thanh_cong, vet_luat, _ = suy_dien_lui(tap_luat, tap_gia_thiet.copy(), kl, chien_luoc="min")
                if thanh_cong:
                    mo_ta_f = F_NHOM_MO_TA.get(kl, f"Mức độ {kl}")
                    ket_qua_mo_ta = f"✅ **{kl}** - Mức độ: **{mo_ta_f}**"
                    luat_su_dung = vet_luat
                    st.session_state["goal_cuoi"] = kl
                    st.session_state["tap_luat_goc"] = tap_luat
                    st.session_state["tap_gia_thiet_goc"] = tap_gia_thiet
                    break

            st.success(f"**Kết quả chẩn đoán cuối cùng:** {ket_qua_mo_ta}")
            st.write(f"**Các giả thiết đã sử dụng:** `{{{', '.join(sorted(tap_gia_thiet))}}}`")
            st.write(f"**Luật đã áp dụng:** `{', '.join([f'R{r}' for r in luat_su_dung])}`")

            st.markdown("---")
            st.subheader("📊 Đồ thị FPG (Fact Precedence Graph)")
            ve_do_thi_agraph(tap_luat, tap_gia_thiet, st.session_state.get("goal_cuoi", ""))

    elif nhom_o == "O0":
        # B0/B1: không cần thêm thuộc tính, kết quả là F0
        mo_ta_f0 = F_NHOM_MO_TA.get("F0", "F0")
        st.success(f"✅ **F0** - {mo_ta_f0}")
        st.info("Không cần nhập thêm thuộc tính do chỉ số BMI nằm trong nhóm 'Bình thường'.")
