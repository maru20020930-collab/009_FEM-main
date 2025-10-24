from element import Element
from my_enum.cell_type import CellType
from node import Node

class Mesh:
    def __init__(self):
        self.nodes: dict[int, Node] = {}        # ノードIDをキーにした辞書
        self.elements: dict[int, Element] = {}  # 要素IDをキーにした辞書

    def add_node(self, node: Node):
        self.nodes[node.id] = node

    def add_element(self, element: Element):
        self.elements[element.id] = element
        
    
    def __repr__(self):
        return f"Mesh(\n  Nodes: {list(self.nodes.values())}\n  Elements: {list(self.elements.values())}\n)"