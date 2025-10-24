"""
VTKファイルから直接磁束密度を読み込んで結果を確認するスクリプト
"""
import numpy as np
import re

def read_vtk_with_flux_density(filename):
    """VTKファイルを読み込み、磁束密度も取得"""
    with open(filename, 'r') as f:
        lines = f.readlines()
    
    # 要素数を取得
    for line in lines:
        if line.startswith('CELLS'):
            num_elements = int(line.split()[1])
            break
    
    # 磁束密度を読み込み
    flux_densities = []
    flux_start = next(i for i, line in enumerate(lines) if 'VECTORS flux_density' in line)
    
    for i in range(flux_start + 1, flux_start + 1 + num_elements):
        parts = lines[i].strip().split()
        Bx = float(parts[0])
        By = float(parts[1])
        flux_densities.append((Bx, By))
    
    # 材料を読み込み
    materials = []
    mat_start = next(i for i, line in enumerate(lines) if 'SCALARS cell_materials' in line)
    
    for i in range(mat_start + 2, mat_start + 2 + num_elements):
        mat = int(float(lines[i].strip()))
        materials.append(mat)
    
    # 節点座標を読み込み
    points_start = next(i for i, line in enumerate(lines) if 'POINTS' in line)
    num_points = int(lines[points_start].split()[1])
    
    nodes = []
    for i in range(points_start + 1, points_start + 1 + num_points):
        parts = lines[i].strip().split()
        x, y = float(parts[0]), float(parts[1])
        nodes.append((x, y))
    
    # 要素の節点接続を読み込み
    cells_start = next(i for i, line in enumerate(lines) if 'CELLS' in line and not 'CELL_TYPES' in line and not 'CELL_DATA' in line)
    
    elements = []
    for i in range(cells_start + 1, cells_start + 1 + num_elements):
        parts = lines[i].strip().split()
        node_ids = [int(parts[j]) for j in range(1, 4)]  # 3節点三角形
        elements.append(node_ids)
    
    return nodes, elements, flux_densities, materials


def check_results():
    print("=" * 60)
    print("FEM解析結果の確認（VTK直接読み込み）")
    print("=" * 60)
    
    nodes, elements, flux_densities, materials = read_vtk_with_flux_density("output_model_iron_air.vtk")
    
    print(f"\n節点数: {len(nodes)}")
    print(f"要素数: {len(elements)}")
    
    # 材料別の要素数
    iron_count = sum(1 for m in materials if m == 2)
    air_count = sum(1 for m in materials if m == 3)
    
    print(f"\n鉄要素数: {iron_count}")
    print(f"空気要素数: {air_count}")
    
    # 磁束密度の統計
    flux_magnitudes = []
    iron_flux_magnitudes = []
    air_flux_magnitudes = []
    
    for i, (Bx, By) in enumerate(flux_densities):
        B_mag = np.sqrt(Bx**2 + By**2)
        flux_magnitudes.append(B_mag)
        
        if materials[i] == 2:  # 鉄
            iron_flux_magnitudes.append(B_mag)
        else:  # 空気
            air_flux_magnitudes.append(B_mag)
    
    print("\n" + "=" * 60)
    print("磁束密度の統計")
    print("=" * 60)
    
    print(f"\n全体:")
    print(f"  最大値: {np.max(flux_magnitudes):.6f} T")
    print(f"  最小値: {np.min(flux_magnitudes):.6f} T")
    print(f"  平均値: {np.mean(flux_magnitudes):.6f} T")
    print(f"  標準偏差: {np.std(flux_magnitudes):.6f} T")
    
    print(f"\n鉄領域:")
    print(f"  最大値: {np.max(iron_flux_magnitudes):.6f} T")
    print(f"  最小値: {np.min(iron_flux_magnitudes):.6f} T")
    print(f"  平均値: {np.mean(iron_flux_magnitudes):.6f} T")
    
    print(f"\n空気領域:")
    print(f"  最大値: {np.max(air_flux_magnitudes):.6f} T")
    print(f"  最小値: {np.min(air_flux_magnitudes):.6f} T")
    print(f"  平均値: {np.mean(air_flux_magnitudes):.6f} T")
    
    # 角部分と辺の中央部分の磁束密度を確認
    print("\n" + "=" * 60)
    print("鉄領域内の磁束密度分布")
    print("=" * 60)
    
    iron_elements = [(i, elements[i], flux_densities[i]) for i in range(len(elements)) if materials[i] == 2]
    
    # 要素中心を計算
    iron_data = []
    for i, elem_nodes, (Bx, By) in iron_elements:
        xc = np.mean([nodes[nid][0] for nid in elem_nodes])
        yc = np.mean([nodes[nid][1] for nid in elem_nodes])
        B_mag = np.sqrt(Bx**2 + By**2)
        iron_data.append((xc, yc, B_mag))
    
    # 角部分（1/4モデルの鉄領域の4つの角）
    corner_flux = []
    corners = [(0.5, 0.5), (1.0, 0.5), (0.5, 1.0), (1.0, 1.0)]
    for cx, cy in corners:
        nearby = [B for xc, yc, B in iron_data if abs(xc - cx) < 0.05 and abs(yc - cy) < 0.05]
        if nearby:
            corner_flux.append((cx, cy, max(nearby)))
    
    print("\n角部分の磁束密度:")
    for cx, cy, B in sorted(corner_flux, key=lambda x: x[2], reverse=True):
        print(f"  位置 ({cx:.1f}, {cy:.1f}): {B:.6f} T")
    
    # 辺の中央部分（1/4モデルの鉄領域の辺の中央）
    edge_flux = []
    edges = [(0.75, 0.5), (0.5, 0.75), (0.75, 1.0), (1.0, 0.75)]  # 4つの辺の中央
    for ex, ey in edges:
        nearby = [B for xc, yc, B in iron_data if abs(xc - ex) < 0.05 and abs(yc - ey) < 0.05]
        if nearby:
            edge_flux.append((ex, ey, max(nearby)))
    
    print("\n辺の中央部分の磁束密度:")
    for ex, ey, B in sorted(edge_flux, key=lambda x: x[2], reverse=True):
        print(f"  位置 ({ex:.1f}, {ey:.1f}): {B:.6f} T")
    
    # 検証
    print("\n" + "=" * 60)
    print("検証結果")
    print("=" * 60)
    
    if corner_flux and edge_flux:
        max_corner = max([B for _, _, B in corner_flux])
        max_edge = max([B for _, _, B in edge_flux])
        
        if max_corner > max_edge:
            print("\n[OK] 想定通り: 角部分の磁束密度が辺の中央部分より高い")
            print(f"  角の最大値: {max_corner:.6f} T")
            print(f"  辺の最大値: {max_edge:.6f} T")
            print(f"  比率: {max_corner/max_edge:.2f}倍")
        else:
            print("\n[NG] 想定外: 角部分の磁束密度が辺の中央部分より低い")
            print(f"  角の最大値: {max_corner:.6f} T")
            print(f"  辺の最大値: {max_edge:.6f} T")
    
    print("\n" + "=" * 60)
    print("ParaViewでの可視化推奨:")
    print("  1. output_model_iron_air.vtk を開く")
    print("  2. Cell Data から flux_density を選択")
    print("  3. Calculator で Magnitude を計算: mag(flux_density)")
    print("  4. カラーマップで分布を確認")
    print("=" * 60)

if __name__ == "__main__":
    check_results()

