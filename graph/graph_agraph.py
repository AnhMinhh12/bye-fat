"""
graph/graph_agraph.py
---------------------
Vẽ đồ thị FPG (Fact Precedence Graph) bằng streamlit-agraph.
"""

from streamlit_agraph import agraph, Node, Edge, Config


def ve_do_thi_agraph(
    tap_luat: dict,
    tap_gia_thiet: set,
    ket_luan: str,
):
    """
    Vẽ đồ thị FPG tương tác bằng streamlit-agraph.

    Màu sắc:
        - Đỏ nhạt (#F08080) : giả thiết ban đầu
        - Xanh da trời (#87CEEB) : kết luận mục tiêu
        - Xám (#D3D3D3) : node trung gian

    Args:
        tap_luat: Dict { id: (set[premises], conclusion) }.
        tap_gia_thiet: Tập giả thiết hiện tại.
        ket_luan: Kết luận cần highlight.

    Returns:
        Kết quả agraph (node được click, nếu có).
    """
    nodes = []
    edges = []
    all_facts = set(tap_gia_thiet)

    # Xác định tất cả facts & cạnh
    known_facts = set(tap_gia_thiet)
    changed = True
    while changed:
        changed = False
        for _, (premises, conclusion) in tap_luat.items():
            all_facts.update(premises)
            all_facts.add(conclusion)
            if premises.issubset(known_facts) and conclusion not in known_facts:
                known_facts.add(conclusion)
                changed = True
            for p in premises:
                edges.append(Edge(source=p, target=conclusion, label=""))

    # Định màu cho từng node
    for fact in all_facts:
        if fact in tap_gia_thiet:
            color = "#F08080"   # giả thiết
        elif fact == ket_luan:
            color = "#87CEEB"   # kết luận
        else:
            color = "#D3D3D3"   # trung gian
        nodes.append(Node(id=fact, label=fact, color=color, size=20, shape="circle"))

    config = Config(width=800, height=600, directed=True, physics=True, hierarchical=False)
    return agraph(nodes=nodes, edges=edges, config=config)
