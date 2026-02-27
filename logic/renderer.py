"""
logic/renderer.py
-----------------
Render chi tiết log suy diễn tiến (FPG & RPG) và vẽ đồ thị FPG qua Streamlit.
"""

import math
import networkx as nx
import matplotlib.pyplot as plt
import streamlit as st

from logic.fpg_builder import (
    xay_dung_do_thi_FPG,
    tinh_khoang_cach_cho_luat,
    format_dist_map,
)


# ---------------------------------------------------------------------------
# VẼ ĐỒ THỊ FPG (matplotlib → streamlit)
# ---------------------------------------------------------------------------
def ve_do_thi_FPG(
    G: nx.DiGraph,
    duong: list,
    tap_gia_thiet: set,
    ket_luan: str,
) -> None:
    """Vẽ đồ thị FPG và hiển thị trên Streamlit."""
    plt.figure(figsize=(10, 6))
    pos = nx.spring_layout(G, seed=42, k=1.2)

    node_colors = []
    for node in G.nodes():
        if node in tap_gia_thiet:
            node_colors.append("lightcoral")
        elif node == ket_luan:
            node_colors.append("skyblue")
        elif node in duong:
            node_colors.append("lightgreen")
        else:
            node_colors.append("lightgray")

    edge_labels = {(u, v): G.edges[u, v]["rule"] for u, v in G.edges()}
    nx.draw(G, pos, with_labels=True, node_color=node_colors,
            node_size=2200, edgecolors="black", font_weight="bold", arrowsize=20)
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_color="red")
    plt.title("Đồ thị FPG - Suy Diễn Lùi (theo khoảng cách nhỏ nhất)", fontsize=14)
    st.pyplot(plt)
    plt.close()


# ---------------------------------------------------------------------------
# RENDER CHI TIẾT SUY DIỄN TIẾN (FPG)
# ---------------------------------------------------------------------------
def render_forward_detailed(
    tap_luat: dict,
    log_buoc_giai: list,
    chien_luoc: str = "min",
) -> str:
    """
    Render log suy diễn tiến theo FPG với so sánh khoảng cách.

    Returns:
        Chuỗi log chi tiết.
    """
    lines = [
        "=== BẮT ĐẦU SUY DIỄN TIẾN (FPG - có so sánh khoảng cách) ===",
        f"Chiến lược chọn luật: {chien_luoc.upper()}",
    ]
    if not log_buoc_giai:
        return "Không có dữ liệu log để hiển thị."

    try:
        G = xay_dung_do_thi_FPG(tap_luat)
    except Exception:
        G = nx.DiGraph()
        for i, (vt, vp) in tap_luat.items():
            G.add_node(vp)
            for m in vt:
                G.add_node(m)
                G.add_edge(m, vp, rule=f"R{i}", rule_idx=i)

    first = log_buoc_giai[0]
    lines += [f"Giả thiết ban đầu: {{{first.get('TG','Æ')}}}", f"THOA ban đầu: {first.get('THOA','Æ')}\n"]

    for i in range(1, len(log_buoc_giai)):
        entry = log_buoc_giai[i]
        r = entry.get("r", "")
        THOA_str = entry.get("THOA", "Æ")
        TG_prev_str = log_buoc_giai[i - 1].get("TG", "Æ")
        TG_cur = {x for x in TG_prev_str.split(",") if x}

        if not THOA_str or THOA_str == "Æ":
            lines.append(f"--- Bước {i}: Không có luật được chọn (THOA = Æ) ---")
            lines.append(f"TG trước: {{{TG_prev_str}}}")
            lines.append(f"TG sau: {{{entry.get('TG','Æ')}}}\n")
            continue

        THOA_list = [int(x) for x in THOA_str.split(",") if x.strip()]
        lines.append(f"→ Bước {i}: THOA hiện tại: {THOA_str} | TG trước: {{{TG_prev_str}}}")
        if r and r != "Æ":
            lines.append(f"    ► Luật được chọn thực tế: R{r}")

        candidates = []
        for idx in THOA_list:
            if idx not in tap_luat:
                continue
            ve_trai, ve_phai = tap_luat[idx]
            total, maxd, reachable, dist_map = tinh_khoang_cach_cho_luat(G, TG_cur, list(ve_trai))
            dist_str = format_dist_map(dist_map, list(ve_trai))
            candidates.append((idx, ve_trai, ve_phai, total, maxd, reachable, dist_map, dist_str))

        reachable_list = [c for c in candidates if c[5]]
        unreachable_list = [c for c in candidates if not c[5]]

        if reachable_list:
            reachable_list.sort(key=lambda x: (x[3], x[4], len(x[1]), x[0]))
            pref = reachable_list[0]
            lines.append("    ▪ Luật khả dĩ (các chỉ số):")
            for idx, ve_trai, ve_phai, total, maxd, _, _dm, dist_str in reachable_list:
                mark = " (Ưu tiên)" if idx == pref[0] else ""
                lines.append(f"       - R{idx}: {' ^ '.join(sorted(ve_trai))} -> {ve_phai} | total={int(total)}, max={int(maxd)}{mark}")
                lines.append(f"           dist: {dist_str}")
        else:
            lines.append("    ✖ Không có luật khả dĩ.")
            for idx, ve_trai, ve_phai, total, maxd, _, _dm, dist_str in unreachable_list:
                lines.append(f"       - R{idx}: {' ^ '.join(sorted(ve_trai))} -> {ve_phai} | total=inf, max=inf")
                lines.append(f"           dist: {dist_str}")

        TG_next_str = entry.get("TG", "Æ")
        new_facts = {x for x in TG_next_str.split(",") if x} - {x for x in TG_prev_str.split(",") if x}
        for f in sorted(new_facts):
            lines.append(f"     ✓ Kết luận mới: '{f}'")
        lines.append("")

    last = log_buoc_giai[-1]
    TG_last = last.get("TG", "Æ")
    lines += [
        "=== KẾT THÚC SUY DIỄN TIẾN (FPG) ===",
        f"Trạng thái TG cuối: {{{TG_last}}}",
        f"Thứ tự luật đã dùng: {last.get('VET','Æ')}",
    ]

    TG_final = {x for x in TG_last.split(",") if x}
    found = any(v in TG_final for _, v in tap_luat.values())
    lines.append(
        f"✅ Đã tìm thấy kết luận theo chiến lược {chien_luoc.upper()}."
        if found
        else f"😥 Không tìm thấy kết luận theo chiến lược {chien_luoc.upper()}."
    )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# RENDER CHI TIẾT SUY DIỄN TIẾN (RPG)
# ---------------------------------------------------------------------------
def render_rpg_detailed(
    tap_luat: dict,
    log_buoc_giai: list,
    chien_luoc: str = "min",
) -> str:
    """
    Render log suy diễn tiến theo RPG với so sánh khoảng cách.

    Returns:
        Chuỗi log chi tiết.
    """
    lines = [
        "=== BẮT ĐẦU SUY DIỄN TIẾN (RPG - có so sánh khoảng cách) ===",
        f"Chiến lược chọn luật: {chien_luoc.upper()}",
    ]
    if not log_buoc_giai:
        return "Không có dữ liệu log để hiển thị."

    try:
        G = xay_dung_do_thi_FPG(tap_luat)
    except Exception:
        G = nx.DiGraph()
        for i, (vt, vp) in tap_luat.items():
            G.add_node(vp)
            for m in vt:
                G.add_node(m)
                G.add_edge(m, vp, rule=f"R{i}", rule_idx=i)

    first = log_buoc_giai[0]
    lines += [f"Giả thiết ban đầu: {{{first.get('TG','Æ')}}}", f"THOA ban đầu: {first.get('THOA','Æ')}\n"]

    for i in range(1, len(log_buoc_giai)):
        entry = log_buoc_giai[i]
        r = entry.get("r", "")
        TG_prev_str = log_buoc_giai[i - 1].get("TG", "Æ")
        THOA_str = entry.get("THOA", "Æ")

        if not THOA_str or THOA_str == "Æ":
            lines.append(f"--- Bước {i}: THOA rỗng ---\n")
            continue

        THOA_list = [int(x) for x in THOA_str.split(",") if x.strip()]
        lines.append(f"→ Bước {i}: THOA = {THOA_str} | TG trước: {{{TG_prev_str}}}")
        if r and r != "Æ":
            lines.append(f"    ► Luật được chọn thực tế: R{r}")

        TG_cur = {x for x in TG_prev_str.split(",") if x}
        candidates = []
        for idx in THOA_list:
            if idx not in tap_luat:
                continue
            ve_trai, ve_phai = tap_luat[idx]
            total, maxd, reachable, dist_map = tinh_khoang_cach_cho_luat(G, TG_cur, list(ve_trai))
            dist_str = format_dist_map(dist_map, list(ve_trai))
            candidates.append((idx, ve_trai, ve_phai, total, maxd, reachable, dist_map, dist_str))

        reachable_list = [c for c in candidates if c[5]]
        if reachable_list:
            reachable_list.sort(key=lambda x: (x[3], x[4], len(x[1]), x[0]))
            pref = reachable_list[0]
            lines.append("    ▪ Luật khả dĩ (các chỉ số):")
            for idx, ve_trai, ve_phai, total, maxd, _, _dm, dist_str in reachable_list:
                mark = " (Ưu tiên)" if idx == pref[0] else ""
                lines.append(f"       - R{idx}: {' ^ '.join(sorted(ve_trai))} -> {ve_phai} | total={int(total)}, max={int(maxd)}{mark}")
                lines.append(f"           dist: {dist_str}")
        else:
            lines.append("    ✖ Không có luật khả dĩ.")
            for idx, ve_trai, ve_phai, total, maxd, _, _dm, dist_str in candidates:
                lines.append(f"       - R{idx}: {' ^ '.join(sorted(ve_trai))} -> {ve_phai} | total=inf, max=inf")
                lines.append(f"           dist: {dist_str}")

        TG_next_str = entry.get("TG", "Æ")
        new_facts = {x for x in TG_next_str.split(",") if x} - {x for x in TG_prev_str.split(",") if x}
        for f in sorted(new_facts):
            lines.append(f"     ✓ Kết luận mới: '{f}'")
        lines.append("")

    last = log_buoc_giai[-1]
    TG_last = last.get("TG", "Æ")
    lines += [
        "=== KẾT THÚC SUY DIỄN (RPG) ===",
        f"Trạng thái TG cuối: {{{TG_last}}}",
        f"Thứ tự luật đã dùng: {last.get('VET','Æ')}",
    ]
    TG_final = {x for x in TG_last.split(",") if x}
    found = any(v in TG_final for _, v in tap_luat.values())
    lines.append(
        f"✅ Đã tìm thấy kết luận theo chiến lược {chien_luoc.upper()}."
        if found
        else f"😥 Không tìm thấy kết luận theo chiến lược {chien_luoc.upper()}."
    )
    return "\n".join(lines)
