"""
app.py
------
Entry point của ứng dụng Hệ Chuyên gia Chẩn đoán Béo phì.
Chỉ chứa cấu hình trang, khởi tạo session state và điều hướng giao diện.
"""

import streamlit as st

from knowledge_base import (
    TAP_LUAT_GOC,
    LUAT_DOCX_RAW,
    CAC_KET_LUAN_GOC,
    TRONG_SO_F_GOC,
)
from ui.user_view import user_interface
from ui.admin_view import admin_interface


def main() -> None:
    st.set_page_config(page_title="Hệ Chuyên gia Chẩn đoán Béo phì", layout="wide")
    st.title("💡 Hệ Chuyên gia Chẩn đoán Béo phì (Sử dụng Logic Suy Diễn)")

    # Khởi tạo session state lần đầu
    defaults = {
        "tap_luat_hien_tai": TAP_LUAT_GOC,
        "tap_luat_raw_str":  LUAT_DOCX_RAW,
        "CAC_KET_LUAN":      CAC_KET_LUAN_GOC,
        "TRONG_SO_F":        TRONG_SO_F_GOC,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

    # Sidebar chọn chế độ
    st.sidebar.title("🛠️ Chế độ Ứng dụng")
    mode = st.sidebar.radio(
        "Chọn chế độ làm việc:",
        ("Người dùng (Chẩn đoán)", "Admin (Quản lý Tri thức)"),
    )

    if mode == "Người dùng (Chẩn đoán)":
        user_interface(st.session_state["tap_luat_hien_tai"])
    else:
        admin_interface(st.session_state["tap_luat_hien_tai"])


if __name__ == "__main__":
    main()