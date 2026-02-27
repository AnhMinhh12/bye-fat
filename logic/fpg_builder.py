"""
logic/fpg_builder.py
--------------------
Xây dựng đồ thị FPG (Fact Precedence Graph) từ tập luật
và tính khoảng cách giữa các node trên đồ thị đó.
"""

import math
import networkx as nx


def xay_dung_do_thi_FPG(tap_luat: dict) -> nx.DiGraph:
    """
    Tạo đồ thị có hướng (DiGraph) từ tập luật.
    Mỗi cạnh đi từ tiền đề → kết luận, gắn nhãn tên luật.

    Returns:
        nx.DiGraph với các node và cạnh từ tập luật.
    """
    G = nx.DiGraph()
    for i, (ve_trai, ve_phai) in tap_luat.items():
        G.add_node(ve_phai)
        for menh_de in ve_trai:
            G.add_node(menh_de)
            G.add_edge(menh_de, ve_phai, rule=f"R{i}", rule_idx=i)
    return G


def tinh_khoang_cach_cho_luat(
    G: nx.DiGraph,
    TG: set,
    ve_trai: list,
) -> tuple[float, float, bool, dict]:
    """
    Tính tổng khoảng cách và khoảng cách lớn nhất từ TG đến từng tiền đề.

    Args:
        G: Đồ thị FPG.
        TG: Tập giả thiết hiện tại.
        ve_trai: Danh sách tiền đề của luật cần xét.

    Returns:
        (total, max_d, reachable, dist_map)
        - total: Tổng khoảng cách đến tất cả tiền đề.
        - max_d: Khoảng cách lớn nhất đến 1 tiền đề.
        - reachable: True nếu tất cả tiền đề có thể tiếp cận.
        - dist_map: {tiền_đề: khoảng_cách}.
    """
    if not TG:
        return math.inf, math.inf, False, {m: math.inf for m in ve_trai}

    dist_map = {}
    total, max_d, reachable = 0, 0, True

    for m in ve_trai:
        if m in TG:
            dist_map[m] = 0
            continue
        best = math.inf
        for fact in TG:
            try:
                d = nx.shortest_path_length(G, source=fact, target=m)
                best = min(best, d)
            except (nx.NetworkXNoPath, nx.NodeNotFound):
                pass
        dist_map[m] = best
        if best == math.inf:
            reachable = False
        else:
            total += best
            max_d = max(max_d, best)

    return total, max_d, reachable, dist_map


def format_dist_map(dist_map: dict, ve_trai) -> str:
    """
    Định dạng dist_map thành chuỗi dễ đọc.
    Ví dụ: {'A': 0, 'B': 2, 'C': inf} → "A:0, B:2, C:inf"
    """
    parts = []
    for m in ve_trai:
        val = dist_map.get(m, math.inf)
        parts.append(f"{m}:inf" if val == math.inf else f"{m}:{int(val)}")
    return ", ".join(parts)
