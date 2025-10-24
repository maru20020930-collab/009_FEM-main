class Node:
    def __init__(self, id: int, x: float, y: float):
        self.id = id # ノードの識別番号（ID）
        self.x = x   # ノードのx座標
        self.y = y   # ノードのy座標
        self.vector_potential = 0 # ベクトルポテンシャル（例：電磁場におけるA）
        self.flux_density = 0     # 磁束密度
        self.is_essential_boundary_node = False # 基本境界条件が設定されるかどうか
        
        
    def set_vector_potential(self, vector_potential: float):
        """
        ノードのベクトルポテンシャルを設定する。
        """
        self.vector_potential = vector_potential
    
    def set_flux_density(self, flux_density: float):
        """
        ノードの磁束密度を設定する。
        """
        self.flux_density = flux_density
    
    def set_essential_boundary_condition(self, is_essential_boundary_node: bool):
        """
        基本境界条件（ディリクレ条件）が適用されたノードかどうかを設定する。
        """
        self.is_essential_boundary_node = is_essential_boundary_node
    
    def __repr__(self):
        """
        デバッグ用：ノードの情報を文字列として返す。
        """
        return f"Node(id={self.id}, x={self.x}, y={self.y}, vector_potential={self.vector_potential}, flux_density={self.flux_density})"
