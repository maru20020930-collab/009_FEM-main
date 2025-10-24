"""
鉄と空気のモデル生成スクリプト（1/4対称モデル）
四角形の鉄が空気中の中央にあるモデル
"""
import numpy as np

def create_quarter_model():
    """
    1/4対称モデルを作成
    全体モデル: 0 <= x <= 2, 0 <= y <= 2, 鉄: 0.5 <= x <= 1.5, 0.5 <= y <= 1.5
    1/4モデル: 0 <= x <= 1, 0 <= y <= 1, 鉄: 0.5 <= x <= 1, 0.5 <= y <= 1
    - 対称境界: x=0 と y=0（対称面）
    - 外部境界: x=1 と y=1（外部磁場の境界）
    """
    
    # メッシュパラメータ
    nx = 40  # x方向の分割数
    ny = 40  # y方向の分割数
    
    # 節点生成
    nodes = []
    node_id = 0
    
    x = np.linspace(0, 1, nx + 1)
    y = np.linspace(0, 1, ny + 1)
    
    for j in range(ny + 1):
        for i in range(nx + 1):
            nodes.append({
                'id': node_id,
                'x': x[i],
                'y': y[j],
                'z': 0.0
            })
            node_id += 1
    
    # 三角形要素生成
    elements = []
    element_id = 0
    
    for j in range(ny):
        for i in range(nx):
            # 各正方形を2つの三角形に分割
            n0 = j * (nx + 1) + i
            n1 = j * (nx + 1) + i + 1
            n2 = (j + 1) * (nx + 1) + i
            n3 = (j + 1) * (nx + 1) + i + 1
            
            # 三角形1
            elements.append({
                'id': element_id,
                'nodes': [n0, n1, n2],
                'x_center': (x[i] + x[i+1] + x[i]) / 3,
                'y_center': (y[j] + y[j] + y[j+1]) / 3
            })
            element_id += 1
            
            # 三角形2
            elements.append({
                'id': element_id,
                'nodes': [n1, n3, n2],
                'x_center': (x[i+1] + x[i+1] + x[i]) / 3,
                'y_center': (y[j] + y[j+1] + y[j+1]) / 3
            })
            element_id += 1
    
    # 材料設定
    # IRON領域: 0.5 <= x <= 1, 0.5 <= y <= 1（1/4モデルの鉄領域）
    # 要素の全ての節点が鉄領域内にあるかチェック
    for elem in elements:
        node_coords = [(nodes[nid]['x'], nodes[nid]['y']) for nid in elem['nodes']]
        
        # 全ての節点が鉄領域内にあるかチェック
        all_in_iron = all(0.5 <= x <= 1.0 and 0.5 <= y <= 1.0 for x, y in node_coords)
        
        if all_in_iron:
            elem['material'] = 2  # IRON
        else:
            elem['material'] = 3  # AIR
    
    # 境界条件設定
    # 外部磁場用の境界条件
    # x=0 と x=1 の境界で境界条件を適用
    # y=0 と y=1 は自然境界条件（何も設定しない）
    
    boundary_nodes = []
    # 境界条件は外部磁場適用時にコード内で設定するため、
    # ここでは境界節点としてマークしない（is_essential_boundary_node=False）
    
    return nodes, elements, boundary_nodes


def write_vtk(filename, nodes, elements, boundary_nodes):
    """VTKファイルに書き出し"""
    
    with open(filename, 'w') as f:
        # ヘッダ
        f.write("# vtk DataFile Version 2.0\n")
        f.write("Iron-Air Quarter Model\n")
        f.write("ASCII\n")
        f.write("DATASET UNSTRUCTURED_GRID\n")
        
        # 節点座標
        f.write(f"POINTS {len(nodes)} float\n")
        for node in nodes:
            f.write(f"{node['x']} {node['y']} {node['z']}\n")
        
        # 要素
        f.write(f"\nCELLS {len(elements)} {len(elements) * 4}\n")
        for elem in elements:
            f.write(f"3 {elem['nodes'][0]} {elem['nodes'][1]} {elem['nodes'][2]}\n")
        
        # セルタイプ
        f.write(f"\nCELL_TYPES {len(elements)}\n")
        for _ in elements:
            f.write("5\n")  # VTK_TRIANGLE
        
        # セルデータ（材料）
        f.write(f"\nCELL_DATA {len(elements)}\n")
        f.write("SCALARS cell_materials float\n")
        f.write("LOOKUP_TABLE default\n")
        for elem in elements:
            f.write(f"{elem['material']} \n")
        
        # ポイントデータ（境界条件）
        f.write(f"\nPOINT_DATA {len(nodes)}\n")
        f.write("SCALARS esstial_boundary_nodes float\n")
        f.write("LOOKUP_TABLE default\n")
        for node in nodes:
            if node['id'] in boundary_nodes:
                f.write("1\n")
            else:
                f.write("0\n")


if __name__ == "__main__":
    print("鉄-空気1/4対称モデルを生成中...")
    nodes, elements, boundary_nodes = create_quarter_model()
    
    print(f"節点数: {len(nodes)}")
    print(f"要素数: {len(elements)}")
    print(f"境界節点数: {len(boundary_nodes)}")
    
    # 材料統計
    iron_count = sum(1 for e in elements if e['material'] == 2)
    air_count = sum(1 for e in elements if e['material'] == 3)
    print(f"鉄要素数: {iron_count}")
    print(f"空気要素数: {air_count}")
    
    write_vtk("input_model_iron_air.vtk", nodes, elements, boundary_nodes)
    print("モデルを input_model_iron_air.vtk に保存しました")

