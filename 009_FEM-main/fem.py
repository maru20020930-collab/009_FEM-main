from mesh import Mesh
from element import Element
from node import Node
from matrix_solver import MatrixSolver
# from my_enum.cell_type import CellType  # 削除
# from my_enum.material import Material   # 削除

import numpy as np

class Fem:
    def __init__(self, mesh: Mesh):
        self.mesh = mesh                        # メッシュ情報（節点・要素を保持）
        self.current_density = 3e6              # 電流密度 [A/m^2]
        self.mu = 4.0 * np.pi * 1.0e-7          # 真空の透磁率 μ₀ [H/m]
        self.external_field_strength = 1.0      # 外部磁場の強度 [T]
        self.use_external_field = True          # 外部磁場を使用するかどうか

    def analyse(self):
        """
        FEM解析のメイン関数
        """
        M = self._make_left_hand_side_matrix()         # 剛性行列（左辺）
        
        if self.use_external_field:
            b = np.zeros(len(self.mesh.nodes))        # 外部磁場の場合、右辺は0
            self._apply_external_field_bc(M, b)       # 外部磁場の境界条件を適用
        else:
            b = self._make_right_hand_side_vector()    # 右辺ベクトル（電流源）
            self._apply_boundary_condition(M, b, 0)    # 境界条件を適用（Dirichlet）

        a, info = MatrixSolver.iccg(M, b)              # ICCG法による連立方程式の解法
        print(f"ICCG収束情報: {info}")
        print(f"解の範囲: Min={np.min(a):.6e}, Max={np.max(a):.6e}")

        # 結果のポテンシャルを節点にセット
        for node_id, vector_potential in enumerate(a):
            self.mesh.nodes[node_id].set_vector_potential(vector_potential)

        self._compute_flux_density()                   # 各要素の磁束密度ベクトルを計算

    def _make_left_hand_side_matrix(self):
        """
        FEMの剛性行列を生成
        """
        num_nodes = len(self.mesh.nodes)
        M = np.zeros((num_nodes, num_nodes))
        index = [[1, 2], [2, 0], [0, 1]]  # 順番指定

        for element in self.mesh.elements.values():
            x = [self.mesh.nodes[nid].x for nid in element.node_ids]
            y = [self.mesh.nodes[nid].y for nid in element.node_ids]

            ce = np.zeros(3)
            de = np.zeros(3)
            for i in range(3):
                ce[i] = y[index[i][0]] - y[index[i][1]]
                de[i] = x[index[i][1]] - x[index[i][0]]

            # 要素ごとの局所剛性行列を計算
            M_local = np.zeros((3, 3))
            coef = 1.0 / (self.mu * element.mu_r * 4.0 * element.area)
            for i in range(3):
                for j in range(3):
                    M_local[i][j] = coef * (ce[i] * ce[j] + de[i] * de[j])

            # 全体剛性行列へアセンブリ
            for i in range(3):
                ii = element.node_ids[i]
                for j in range(3):
                    jj = element.node_ids[j]
                    M[ii, jj] += M_local[i][j]

        return M

    def _make_right_hand_side_vector(self):
        """
        電流密度による右辺ベクトル b を作成
        """
        b = np.zeros(len(self.mesh.nodes))
        for element in self.mesh.elements.values():
            if element.material.value == 1:  # Material.COILの値
                if element.cell_type.value == 5:  # CellType.TRIANGLEの値
                    for node_id in element.node_ids:
                        b[node_id] += self.current_density * element.area / 3.0
                else:
                    raise Exception("三角形以外の要素には未対応です")
        return b

    def _apply_boundary_condition(self, A: np.ndarray, b: np.ndarray, val: float):
        """
        Dirichlet境界条件を適用（ポテンシャルを固定）
        """
        essential_node_ids = [
            node.id for node in self.mesh.nodes.values() if node.is_essential_boundary_node
        ]
        n = A.shape[0]

        # 他の節点の式から影響を削除
        for j in range(n):
            for i in essential_node_ids:
                b[j] -= A[j, i] * val
                A[j, i] = 0.0

        # 対象節点に境界値を設定（単位行列）
        for i in essential_node_ids:
            A[i, :] = 0.0
            A[i, i] = 1.0
            b[i] = val

    def _apply_external_field_bc(self, A: np.ndarray, b: np.ndarray):
        """
        外部磁場の境界条件を適用（1/4対称モデル用）
        
        全体モデルの外部磁場: Bx = 0, By = -B0（-y方向に一様）
        ベクトルポテンシャル: Az = B0 * (x - x_center)
        
        1/4対称モデルの境界条件：
        - x=0: 対称境界（Az = -B0/2、ただし基準点をx=0に取るためAz=0）
        - x=1: 外部境界（Az = B0/2、正規化してAz=B0）
        - y=0, y=1: 対称境界（∂Az/∂y = 0、自然境界条件）
        """
        n = A.shape[0]
        B0 = self.external_field_strength
        
        # x=0 の節点とx=1の節点を特定
        x_min_nodes = []
        x_max_nodes = []
        
        x_coords = [node.x for node in self.mesh.nodes.values()]
        x_min = min(x_coords)
        x_max = max(x_coords)
        
        for node in self.mesh.nodes.values():
            # x=0の境界（基準点）
            if abs(node.x - x_min) < 1e-10:
                x_min_nodes.append(node.id)
            # x=1の境界（外部磁場）
            elif abs(node.x - x_max) < 1e-10:
                x_max_nodes.append(node.id)
        
        # x=0 の境界：Az = 0
        for node_id in x_min_nodes:
            val = 0.0
            # 他の節点の式から影響を削除
            for j in range(n):
                b[j] -= A[j, node_id] * val
                A[j, node_id] = 0.0
            
            # 対象節点に境界値を設定
            A[node_id, :] = 0.0
            A[node_id, node_id] = 1.0
            b[node_id] = val
        
        # x=1 の境界：Az = B0
        for node_id in x_max_nodes:
            val = B0
            # 他の節点の式から影響を削除
            for j in range(n):
                b[j] -= A[j, node_id] * val
                A[j, node_id] = 0.0
            
            # 対象節点に境界値を設定
            A[node_id, :] = 0.0
            A[node_id, node_id] = 1.0
            b[node_id] = val

    def _compute_flux_density(self):
        """
        各要素に対して磁束密度ベクトル Bx, By を計算
        """
        index = [[1, 2], [2, 0], [0, 1]]

        for element in self.mesh.elements.values():
            x = [self.mesh.nodes[nid].x for nid in element.node_ids]
            y = [self.mesh.nodes[nid].y for nid in element.node_ids]

            ce = np.zeros(3)
            de = np.zeros(3)

            for i in range(3):
                ce[i] = y[index[i][0]] - y[index[i][1]]
                de[i] = x[index[i][1]] - x[index[i][0]]

            Bx = 0.0
            By = 0.0
            for i in range(3):
                node_id = element.node_ids[i]
                A_i = self.mesh.nodes[node_id].vector_potential
                Bx += -A_i * de[i] / (2.0 * element.area)
                By +=  A_i * ce[i] / (2.0 * element.area)

            element.set_flux_density([Bx, By])