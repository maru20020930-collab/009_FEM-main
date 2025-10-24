from mesh import Mesh
from element import Element
from node import Node

class FileIO:
    @staticmethod
    def read_mesh(filename: str):
        """
        指定されたVTKファイルからメッシュ情報を読み込み、Meshオブジェクトとして返す。
        """
        mesh = Mesh()  # 空のメッシュを作成
        data = FileIO._read_vtk(filename)  # VTKファイルの読み込み

        # ノード情報の読み込みと追加
        for id, point in enumerate(data['points']):
            mesh.add_node(Node(id, point[0], point[1]))  # x, y座標だけ使う（z=0）

        # 要素情報の読み込みと追加
        for id, cell in enumerate(data['cells']):
            mesh.add_element(Element(id, cell, mesh.nodes)) # ノードIDのリストを渡す

        # セルタイプ（例: 三角形、四角形など）の設定
        for id, cell_type in enumerate(data['cell_types']):
            mesh.elements[id].set_cell_type(cell_type)

        # 材料IDの設定
        for id, cell_material in enumerate(data['cell_material']):
            mesh.elements[id].set_material(cell_material)

        # 基本境界条件ノードの設定
        for id, point_boundary_node in enumerate(data['point_boundary_nodes']):
            mesh.nodes[id].set_essential_boundary_condition(point_boundary_node == 1)

        return mesh  # 完成したメッシュを返す

    @staticmethod
    def output_mesh(filename: str, mesh: Mesh):
        """
        MeshオブジェクトをVTK形式のファイルに出力する。
        """
        # ヘッダ情報（固定形式）
        vtk_header = """# vtk DataFile Version 2.0
        quad
        ASCII
        DATASET UNSTRUCTURED_GRID
        """

        # ノード座標出力セクション
        num_nodes = len(mesh.nodes)
        points_section = f"POINTS {num_nodes} float\n"
        points_section += "\n".join([f"{node.x} {node.y} 0" for node in mesh.nodes.values()])  # z座標は0

        # 要素（セル）出力セクション
        num_elements = len(mesh.elements)
        cells_section = f"\nCELLS {num_elements} {num_elements * 4}\n"  # "4"は仮定（3頂点＋1つの数）
        cells_section += "\n".join([f"3 {element.node_ids[0]} {element.node_ids[1]} {element.node_ids[2]}" for element in mesh.elements.values()])

        # セルタイプ出力（VTKの数値ID）
        cell_types_section = f"\nCELL_TYPES {num_elements}\n"
        cell_types_section += "\n".join([f"{element.cell_type.value}" for element in mesh.elements.values()])

        # セルスカラー（材料ID）の出力
        cell_data_section = f"\nCELL_DATA {num_elements}\n"
        cell_data_section += """SCALARS cell_materials float
        LOOKUP_TABLE default
        """
        cell_data_section += "\n".join([f"{element.material.value} " for element in mesh.elements.values()])
        
                
        # 磁束密度の出力
        cell_data_section += "\nVECTORS flux_density float\n"
        cell_data_section += "\n".join([f"{element.flux_density[0]} {element.flux_density[1]} 0.0 " for element in mesh.elements.values()])
        
        # ノードに対応するスカラー（Z方向のベクトルポテンシャル）の出力
        point_data_section = f"\nPOINT_DATA {num_nodes}\n"
        point_data_section += """SCALARS vector_potential float
        LOOKUP_TABLE default
        """
        point_data_section += "\n".join([f"{node.vector_potential}" for node in mesh.nodes.values()])

        # ノードに対応するスカラー（Z方向のベクトルポテンシャル）の出力
        point_data_section += """SCALARS esstial_boundary_nodes float
        LOOKUP_TABLE default
        """
        point_data_section += "\n".join([f"{int(node.is_essential_boundary_node)}" for node in mesh.nodes.values()])
        
        # 各セクションをまとめてファイルに書き出す
        vtk_file_content = vtk_header + points_section + cells_section + cell_types_section + cell_data_section + point_data_section

        with open(filename, 'w') as f:
            f.write(vtk_file_content)

    @staticmethod
    def _read_vtk(filename: str):
        """
        VTK形式のファイルを読み込み、ポイント、セル、セルタイプ、スカラー値を抽出する。
        """
        with open(filename, 'r') as f:
            lines = f.readlines()

        # 各種データを格納するリスト
        points = []
        cells = []
        cell_types = []
        cell_material = []
        point_boundary_nodes = []

        i = 0
        while i < len(lines):
            line = lines[i].strip()

            # POINTSセクションの読み込み
            if line.startswith("POINTS"):
                num_points = int(line.split()[1])
                i += 1
                while len(points) < num_points:
                    coords = [float(x) for x in lines[i].strip().split()]
                    for j in range(0, len(coords), 3):
                        points.append(coords[j:j+3])  # [x, y, z]
                    i += 1
                continue

            # CELLSセクションの読み込み
            if line.startswith("CELLS"):
                num_cells = int(line.split()[1])
                i += 1
                for _ in range(num_cells):
                    parts = [int(x) for x in lines[i].strip().split()]
                    cells.append(parts[1:])  # 最初の数は頂点数
                    i += 1
                continue

            # CELL_TYPESセクションの読み込み
            if line.startswith("CELL_TYPES"):
                num_cell_types = int(line.split()[1])
                i += 1
                for _ in range(num_cell_types):
                    cell_types.append(int(lines[i].strip()))
                    i += 1
                continue

            # CELL_DATA セクションの 材料IDの読み込み
            if line.startswith("SCALARS cell_materials"):
                i += 2  # SCALARS と LOOKUP_TABLE をスキップ
                for _ in range(num_cells):
                    cell_material += [float(x) for x in lines[i].strip().split()]
                    i += 1
                continue

            if line.startswith("SCALARS esstial_boundary_nodes"):
                i += 2  # SCALARS と LOOKUP_TABLE をスキップ
                for _ in range(num_points):
                    point_boundary_nodes += [float(x) for x in lines[i].strip().split()]
                    i += 1
                break  # CELL_DATAの読み込みが終わったら終了

            i += 1

        return {
            "points": points,
            "cells": cells,
            "cell_types": cell_types,
            "cell_material": cell_material,
            "point_boundary_nodes": point_boundary_nodes,
        }
