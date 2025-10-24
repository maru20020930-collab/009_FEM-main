from node import Node
from my_enum.cell_type import CellType
from my_enum.material import Material

class Element:
    def __init__(self, id: int, node_ids: list[int], nodes):
        self.id = id                # 要素番号
        self.node_ids = node_ids    # つながっているノードのID（例: [1, 2, 3]）
        self.cell_type = CellType.TRIANGLE
        self.material = Material.AIR
        self.mu_r = 1 # relative permeability
        self.area = self._compute_area(nodes)
        self.flux_density = [0, 0]
                
    def set_cell_type(self, int_cell_type: int):
        self.cell_type = CellType(int_cell_type)
        
    def set_material(self, int_material: int):
        self.material = Material(int_material)
        
        if(self.material == Material.COIL):
            self.mu_r = 1
        elif(self.material == Material.IRON):
            self.mu_r = 1000.0
        elif(self.material == Material.AIR):
            self.mu_r = 1
        else:
            raise Exception(f"Class: Element, Method: set_material, {self.material}は対応していない材料です")
    
    def set_flux_density(self, flux_density: list[float]):
        if(len(flux_density)!=2):
            raise Exception(f"Class: Element, Method: set_flux_density, 2次元のデータのみ対応しています {flux_density}")
        self.flux_density = flux_density
    
    def _compute_area(self, nodes):
        element_nodes = []
        for node_id in self.node_ids:
            element_nodes.append(nodes[node_id])
        
        # 3角形の面積を求める
        area = 0
        if (self.cell_type == CellType.TRIANGLE):
            x1, y1 = element_nodes[0].x, element_nodes[0].y
            x2, y2 = element_nodes[1].x, element_nodes[1].y
            x3, y3 = element_nodes[2].x, element_nodes[2].y
            area = 0.5 * abs((x2 - x1)*(y3 - y1) - (x3 - x1)*(y2 - y1))
        else:
            raise Exception("Class: Mesh, Method: culculate_element_area, 3角形以外は対応していません")
        
        return area
        
    def __repr__(self):
        return f"Element(id={self.id}, node_ids={self.node_ids}, cell_type={self.cell_type}, material={self.material})"
        