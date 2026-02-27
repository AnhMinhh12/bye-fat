"""
graph/graph_rpg.py
------------------
Vẽ đồ thị RPG (Rules Precedence Graph) bằng streamlit-agraph.
Cạnh R_i → R_j nếu kết luận của R_i là tiền đề của R_j.
"""

from streamlit_agraph import agraph, Node, Edge, Config


def ve_do_thi_RPG(
    tap_luat: dict,
    ket_luan_cuoi_cung: str,
):
    """
    Vẽ đồ thị ưu tiên luật (RPG).

    Màu sắc:
        - Đỏ nhạt (#F08080) : luật "bắt đầu" (không phụ thuộc luật khác)
        - Xanh da trời (#87CEEB) : luật tạo ra kết luận cuối cùng
        - Xám (#D3D3D3) : luật trung gian

    Args:
        tap_luat: Dict { id: (set[premises], conclusion) }.
        ket_luan_cuoi_cung: Kết luận cuối để xác định luật "goal".

    Returns:
        Kết quả agraph.
    """
    nodes = []
    edges = []
    rule_ids = tap_luat.keys()

    incoming: dict[int, list] = {id_: [] for id_ in rule_ids}
    goal_rules: set = set()

    for id_i, (_, conclusion_i) in tap_luat.items():
        if conclusion_i == ket_luan_cuoi_cung:
            goal_rules.add(id_i)
        for id_j, (premises_j, _) in tap_luat.items():
            if id_i != id_j and conclusion_i in premises_j:
                edges.append(Edge(source=f"R{id_i}", target=f"R{id_j}", label=""))
                incoming[id_j].append(id_i)

    for id_ in rule_ids:
        if not incoming[id_]:
            color = "#F08080"   # luật bắt đầu
        elif id_ in goal_rules:
            color = "#87CEEB"   # luật kết thúc
        else:
            color = "#D3D3D3"   # trung gian
        nodes.append(Node(id=f"R{id_}", label=f"R{id_}", color=color, size=20, shape="circle"))

    config = Config(width=800, height=600, directed=True, physics=True, hierarchical=False)
    return agraph(nodes=nodes, edges=edges, config=config)
