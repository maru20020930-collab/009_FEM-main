"""
解析結果を確認するスクリプト
磁束密度の分布を確認し、想定通りの挙動かチェックする
"""
import numpy as np
from file_io import FileIO

def check_results():
    print("=" * 60)
    print("FEM解析結果の確認")
    print("=" * 60)
    
    # 結果ファイルを読み込み
    mesh = FileIO.read_mesh("output_model_iron_air.vtk")
    
    # 統計情報
    print(f"\n節点数: {len(mesh.nodes)}")
    print(f"要素数: {len(mesh.elements)}")
    
    # 材料別の要素数
    iron_elements = [e for e in mesh.elements.values() if e.material.value == 2]
    air_elements = [e for e in mesh.elements.values() if e.material.value == 3]
    
    print(f"\n鉄要素数: {len(iron_elements)}")
    print(f"空気要素数: {len(air_elements)}")
    
    # 磁束密度の統計
    flux_magnitudes = []
    iron_flux_magnitudes = []
    air_flux_magnitudes = []
    
    for elem in mesh.elements.values():
        Bx, By = elem.flux_density
        B_mag = np.sqrt(Bx**2 + By**2)
        flux_magnitudes.append(B_mag)
        
        if elem.material.value == 2:  # 鉄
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
    
    # 角部分の磁束密度を確認
    print("\n" + "=" * 60)
    print("角部分の磁束密度（想定: 高い値）")
    print("=" * 60)
    
    # 鉄の角に近い要素を探す
    corner_elements = []
    for elem in iron_elements:
        # 要素の中心座標を取得
        nodes = [mesh.nodes[nid] for nid in elem.node_ids]
        xc = np.mean([n.x for n in nodes])
        yc = np.mean([n.y for n in nodes])
        
        # 4つの角付近をチェック
        corners = [(0.3, 0.3), (0.7, 0.3), (0.3, 0.7), (0.7, 0.7)]
        for cx, cy in corners:
            if abs(xc - cx) < 0.05 and abs(yc - cy) < 0.05:
                Bx, By = elem.flux_density
                B_mag = np.sqrt(Bx**2 + By**2)
                corner_elements.append((cx, cy, B_mag))
                break
    
    if corner_elements:
        print("\n角部分の磁束密度:")
        for cx, cy, B_mag in sorted(corner_elements, key=lambda x: x[2], reverse=True):
            print(f"  位置 ({cx:.1f}, {cy:.1f}): {B_mag:.6f} T")
    
    # 辺の中央部分の磁束密度を確認
    print("\n" + "=" * 60)
    print("辺の中央部分の磁束密度（想定: 角より低い値）")
    print("=" * 60)
    
    edge_elements = []
    for elem in iron_elements:
        nodes = [mesh.nodes[nid] for nid in elem.node_ids]
        xc = np.mean([n.x for n in nodes])
        yc = np.mean([n.y for n in nodes])
        
        # 各辺の中央付近をチェック
        edges = [
            (0.5, 0.3),  # 下辺中央
            (0.5, 0.7),  # 上辺中央
            (0.3, 0.5),  # 左辺中央
            (0.7, 0.5),  # 右辺中央
        ]
        for ex, ey in edges:
            if abs(xc - ex) < 0.05 and abs(yc - ey) < 0.05:
                Bx, By = elem.flux_density
                B_mag = np.sqrt(Bx**2 + By**2)
                edge_elements.append((ex, ey, B_mag))
                break
    
    if edge_elements:
        print("\n辺の中央部分の磁束密度:")
        for ex, ey, B_mag in sorted(edge_elements, key=lambda x: x[2], reverse=True):
            print(f"  位置 ({ex:.1f}, {ey:.1f}): {B_mag:.6f} T")
    
    # 検証結果
    print("\n" + "=" * 60)
    print("検証結果")
    print("=" * 60)
    
    if corner_elements and edge_elements:
        max_corner_flux = max([b for _, _, b in corner_elements])
        max_edge_flux = max([b for _, _, b in edge_elements])
        
        if max_corner_flux > max_edge_flux:
            print("\n[OK] 想定通り: 角部分の磁束密度が辺の中央部分より高い")
            print(f"  角の最大値: {max_corner_flux:.6f} T")
            print(f"  辺の最大値: {max_edge_flux:.6f} T")
            print(f"  比率: {max_corner_flux/max_edge_flux:.2f}倍")
        else:
            print("\n[NG] 想定外: 角部分の磁束密度が辺の中央部分より低い")
    
    print("\n" + "=" * 60)
    print("ParaViewでの可視化推奨:")
    print("  1. output_model_iron_air.vtk を開く")
    print("  2. Cell Data から flux_density を選択")
    print("  3. Magnitude で磁束密度の大きさを表示")
    print("  4. カラーマップで分布を確認")
    print("=" * 60)

if __name__ == "__main__":
    check_results()

