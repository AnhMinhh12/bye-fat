import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.widgets import Button
import numpy as np

# --- Hàm phân tích luật (không đổi) ---
def parse_rules(rules_str):
    rules = []
    for line in rules_str.strip().split('\n'):
        if '->' in line:
            premise_str, conclusion = line.split('->')
            premises = {p.strip() for p in premise_str.strip().split('^')}
            rules.append((premises, conclusion.strip()))
    return rules

# --- Lớp cho phép kéo thả node ---
class DraggableGraph:
    def __init__(self, rules, initial_facts, goal_fact=None):
        self.rules = rules
        self.initial_facts = initial_facts
        self.goal_fact = goal_fact
        self.G = nx.DiGraph()
        self.edge_labels = {}
        self.known_facts = set(initial_facts)
        
        self.build_graph()
        self.setup_plot()
        
    def build_graph(self):
        """Xây dựng đồ thị từ các luật và sự kiện"""
        # Thêm các nút sự kiện ban đầu
        for fact in self.initial_facts:
            self.G.add_node(fact)
            
        # Lặp để kích hoạt các luật cho đến khi không có sự kiện mới nào được tạo ra
        new_facts_found = True
        while new_facts_found:
            new_facts_found = False
            for i, (premises, conclusion) in enumerate(self.rules):
                # Nếu tất cả các tiền đề của luật đều đã biết
                if premises.issubset(self.known_facts):
                    # Và nếu kết luận là một sự kiện mới
                    if conclusion not in self.known_facts:
                        self.known_facts.add(conclusion)
                        self.G.add_node(conclusion)
                        new_facts_found = True
                    
                    # Thêm các cạnh từ mỗi tiền đề đến kết luận
                    rule_name = f"r{i+1}"
                    for p in premises:
                        # Đảm bảo nút tiền đề đã tồn tại trong đồ thị
                        if not self.G.has_node(p):
                            self.G.add_node(p)
                        self.G.add_edge(p, conclusion)
                        # Gán nhãn luật cho cạnh vừa tạo
                        self.edge_labels[(p, conclusion)] = rule_name
    
    def setup_plot(self):
        """Thiết lập giao diện đồ họa"""
        self.fig, self.ax = plt.subplots(figsize=(14, 10))
        plt.subplots_adjust(bottom=0.15)
        
        # Tạo bố cục ban đầu
        self.pos = nx.spring_layout(self.G, k=2, seed=42)
        
        # Thiết lập các nút có thể kéo được
        self.dragging = False
        self.dragged_node = None
        self.cid_press = self.fig.canvas.mpl_connect('button_press_event', self.on_press)
        self.cid_release = self.fig.canvas.mpl_connect('button_release_event', self.on_release)
        self.cid_motion = self.fig.canvas.mpl_connect('motion_notify_event', self.on_motion)
        
        # Thêm nút reset
        self.reset_ax = plt.axes([0.7, 0.05, 0.1, 0.04])
        self.reset_button = Button(self.reset_ax, 'Reset Layout')
        self.reset_button.on_clicked(self.reset_layout)
        
        # Thêm nút sắp xếp tự động
        self.auto_ax = plt.axes([0.81, 0.05, 0.1, 0.04])
        self.auto_button = Button(self.auto_ax, 'Auto Layout')
        self.auto_button.on_clicked(self.auto_layout)
        
        self.draw_graph()
    
    def draw_graph(self):
        """Vẽ đồ thị"""
        self.ax.clear()
        
        # Xác định màu sắc cho các nút
        node_colors = []
        for node in self.G.nodes():
            if node in self.initial_facts:
                node_colors.append('lightcoral')  # Màu cho giả thiết (GT)
            elif self.goal_fact and node == self.goal_fact:
                node_colors.append('skyblue')  # Màu cho kết luận (KL)
            else:
                node_colors.append('lightgray')  # Màu cho các nút trung gian

        # Vẽ các nút và các cạnh
        nx.draw_networkx_nodes(self.G, self.pos, ax=self.ax, node_size=2500, 
                              node_color=node_colors, edgecolors='black', linewidths=2)
        nx.draw_networkx_labels(self.G, self.pos, ax=self.ax, font_size=12, font_weight='bold')
        nx.draw_networkx_edges(self.G, self.pos, ax=self.ax, node_size=2500, 
                              arrowstyle='->', arrowsize=20, edge_color='gray')
        
        # Vẽ nhãn cho các cạnh (tên các luật)
        nx.draw_networkx_edge_labels(self.G, self.pos, edge_labels=self.edge_labels, 
                                   ax=self.ax, font_color='red', font_size=10)

        self.ax.set_title("Đồ thị Phụ thuộc Sự kiện (FPG) - Kéo thả để sắp xếp", fontsize=16)
        self.ax.axis('on')
        self.ax.grid(True, linestyle='--', alpha=0.7)
        self.ax.set_facecolor('white')
        
        # Thêm chú thích
        legend_text = "Chú thích:\n• Đỏ: Giả thiết ban đầu\n• Xanh: Mục tiêu\n• Xám: Sự kiện trung gian\n• Mũi tên: Luật suy diễn"
        self.ax.text(1.05, 0.5, legend_text, transform=self.ax.transAxes, fontsize=10,
                    verticalalignment='center', bbox=dict(boxstyle="round,pad=0.3", facecolor="lightyellow"))
        
        self.fig.canvas.draw()
    
    def on_press(self, event):
        """Xử lý sự kiện nhấn chuột"""
        if event.inaxes != self.ax:
            return
        
        # Tìm node gần vị trí click nhất
        nodes = list(self.G.nodes())
        node_positions = np.array([self.pos[node] for node in nodes])
        
        if len(node_positions) > 0:
            mouse_pos = np.array([event.xdata, event.ydata])
            distances = np.linalg.norm(node_positions - mouse_pos, axis=1)
            min_idx = np.argmin(distances)
            
            # Nếu click đủ gần một node
            if distances[min_idx] < 0.1:  # Ngưỡng khoảng cách
                self.dragging = True
                self.dragged_node = nodes[min_idx]
    
    def on_motion(self, event):
        """Xử lý sự kiện di chuyển chuột khi đang kéo"""
        if self.dragging and event.inaxes == self.ax and event.xdata is not None and event.ydata is not None:
            self.pos[self.dragged_node] = [event.xdata, event.ydata]
            self.draw_graph()
    
    def on_release(self, event):
        """Xử lý sự kiện thả chuột"""
        self.dragging = False
        self.dragged_node = None
    
    def reset_layout(self, event):
        """Reset về bố cục ban đầu"""
        self.pos = nx.spring_layout(self.G, k=2, seed=42)
        self.draw_graph()
    
    def auto_layout(self, event):
        """Tự động sắp xếp lại bố cục"""
        self.pos = nx.spring_layout(self.G, k=3, iterations=50)
        self.draw_graph()

# --- Hàm chính để chạy chương trình ---
def run_interactive_graph():
    # Dữ liệu đầu vào
    rules_str = """
    a -> b
    a -> c
    a ^ b ^ c -> d
    d ^ b -> e
    b -> f
    c -> g
    """
    initial_facts = {'a'}
    goal_fact = 'e'
    
    rules = parse_rules(rules_str)
    
    # Tạo và hiển thị đồ thị tương tác
    draggable_graph = DraggableGraph(rules, initial_facts, goal_fact)
    
    # Hiển thị hướng dẫn sử dụng
    print("=" * 60)
    print("HƯỚNG DẪN SỬ DỤNG:")
    print("• Kéo thả các node để sắp xếp lại vị trí")
    print("• Nhấn 'Reset Layout' để trở về bố cục ban đầu")
    print("• Nhấn 'Auto Layout' để tự động sắp xếp lại")
    print("=" * 60)
    
    plt.show()

# --- Chạy chương trình ---
if __name__ == "__main__":
    run_interactive_graph()