"""
ui/admin_view.py
----------------
Giao diện Admin (Chế độ Quản lý Tri thức):
  - Xem / sửa tập luật (trong phiên)
  - Xem / sửa tập kết luận và trọng số
  - Hiển thị log suy diễn tiến (Max-Min)
"""

import pandas as pd
import streamlit as st

from logic.inference_forward import suy_dien_tien_min_max
from graph.graph_rpg import ve_do_thi_RPG
from graph.graph_agraph import ve_do_thi_agraph
from knowledge_base import (
    LUAT_DOCX_RAW,
    CAC_KET_LUAN_GOC,
    TRONG_SO_F_GOC,
    ham_phan_tich_luat,
)


def admin_interface(tap_luat: dict) -> None:
    """Render toàn bộ giao diện Admin."""
    st.header("🔑 Chế độ Admin (Chuyên gia)")

    # ------------------------------------------------------------------
    # 1. Quản lý Tập Luật
    # ------------------------------------------------------------------
    st.subheader("1. Tập Luật Hiện Tại & Quản lý")
    st.warning("Các chức năng sửa luật chỉ mang tính mô phỏng trong phiên này, không thay đổi file gốc.")

    luat_raw_input = st.text_area(
        "Sửa / Xem Luật (Mỗi dòng 1 luật, định dạng: A ^ B ^ C -> D)",
        value=st.session_state.get("tap_luat_raw_str", LUAT_DOCX_RAW),
        height=300,
    )

    if st.button("Áp dụng Luật mới (Chỉ áp dụng trong phiên này)", key="apply_luat"):
        new_tap_luat = ham_phan_tich_luat(luat_raw_input)
        if new_tap_luat:
            st.session_state["tap_luat_hien_tai"] = new_tap_luat
            st.session_state["tap_luat_raw_str"] = luat_raw_input
            st.success(f"Tập luật mới ({len(new_tap_luat)} luật) đã được cập nhật thành công!")
        else:
            st.error("Không có luật hợp lệ nào được tìm thấy trong nội dung đã nhập.")

    st.markdown("---")

    # ------------------------------------------------------------------
    # 2. Quản lý Tập Kết Luận (Goals)
    # ------------------------------------------------------------------
    st.subheader("2. Tập Kết Luận (Goals) & Quản lý")

    current_goals_str = ", ".join(st.session_state.get("CAC_KET_LUAN", CAC_KET_LUAN_GOC))
    goals_raw_input = st.text_input(
        "Sửa / Xem Kết Luận (phân cách bằng dấu phẩy; trọng số tăng dần từ trái sang phải)",
        value=current_goals_str,
    )

    if st.button("Áp dụng Kết Luận mới", key="apply_goals"):
        new_goals = [g.strip() for g in goals_raw_input.split(",") if g.strip()]
        if new_goals:
            st.session_state["CAC_KET_LUAN"] = new_goals
            new_trong_so = {g: i for i, g in enumerate(new_goals)}
            st.session_state["TRONG_SO_F"] = new_trong_so
            st.success(f"Tập kết luận mới ({', '.join(new_goals)}) đã cập nhật! Trọng số: {new_trong_so}")
        else:
            st.error("Vui lòng nhập ít nhất một kết luận hợp lệ.")

    st.markdown("---")

    # ------------------------------------------------------------------
    # 3. Quá trình Suy diễn Tiến (Max-Min)
    # ------------------------------------------------------------------
    st.subheader("3. Quá trình suy diễn (Suy diễn tiến Max-Min)")

    required_keys = ("tap_luat_goc", "tap_gia_thiet_goc", "goal_cuoi")
    if all(k in st.session_state for k in required_keys):
        tap_gia_thiet = st.session_state["tap_gia_thiet_goc"]
        goal = st.session_state["goal_cuoi"]
        tap_luat_hien_tai = st.session_state["tap_luat_hien_tai"]

        st.success(
            f"Dữ liệu từ phiên chẩn đoán gần nhất: "
            f"Giả thiết: `{{{', '.join(sorted(tap_gia_thiet))}}}` | Mục tiêu: **{goal}**"
        )

        st.markdown("#### Suy Diễn Tiến (Forward Reasoning) - Chiến lược MAX")
        log, ket_qua = suy_dien_tien_min_max(tap_luat_hien_tai, tap_gia_thiet.copy(), goal, chien_luoc="max")

        st.info(f"Kết quả Suy diễn Tiến (MAX): {ket_qua}")
        if log:
            df = pd.DataFrame(log)
            num_rows = len(df)
            if num_rows > 15:
                separator = pd.DataFrame([{col: "..." for col in df.columns}])
                df_show = pd.concat([df.head(7), separator, df.tail(7)], ignore_index=True)
                st.dataframe(df_show)
                st.markdown(f"*(Hiển thị 7 dòng đầu và 7 dòng cuối trong tổng số {num_rows} bước)*")
            else:
                st.dataframe(df)
                st.markdown(f"*(Tổng số {num_rows} bước)*")

        st.markdown("---")
        st.subheader("4. Trực quan hóa Đồ thị")
        col_g1, col_g2 = st.columns(2)
        
        with col_g1:
            st.markdown("#### Đồ thị RPG (Rules Precedence Graph)")
            ve_do_thi_RPG(tap_luat_hien_tai, goal)
            
        with col_g2:
            st.markdown("#### Đồ thị FPG (Fact Precedence Graph)")
            ve_do_thi_agraph(tap_luat_hien_tai, tap_gia_thiet, goal)
    else:
        st.info("Vui lòng thực hiện một lần chẩn đoán ở 'Chế độ Người dùng' để có dữ liệu hiển thị.")
