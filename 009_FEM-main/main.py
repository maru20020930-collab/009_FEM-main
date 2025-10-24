# main.py

from file_io import FileIO
from fem import Fem
import os

class Main:
    def run_fem(self):
        print("** Start FEM ")
        
        # 新しいモデルファイル名を使用
        input_filename = "input_model_iron_air.vtk"
        print(f"**** Start Reading Mesh {input_filename}")
        fem = Fem(FileIO.read_mesh(input_filename))
        print(f"**** End Reading Mesh")
        
        # デバッグ：解析前の材料分布を確認
        iron_before = sum(1 for e in fem.mesh.elements.values() if e.material.value == 2)
        air_before = sum(1 for e in fem.mesh.elements.values() if e.material.value == 3)
        print(f"解析前の材料分布: 鉄={iron_before}, 空気={air_before}")
        
        # 外部磁場の設定
        fem.use_external_field = True
        fem.external_field_strength = 1.0  # 1.0 T の外部磁場
        
        print(f"**** Start Analyzing FEM")
        fem.analyse()
        print(f"**** End Analyzing FEM")
        
        # デバッグ：ベクトルポテンシャルを確認
        import numpy as np
        potentials = [node.vector_potential for node in fem.mesh.nodes.values()]
        print(f"解析後のベクトルポテンシャル: Min={np.min(potentials):.6f}, Max={np.max(potentials):.6f}")
        
        # デバッグ：磁束密度を確認
        flux_mags = [np.sqrt(e.flux_density[0]**2 + e.flux_density[1]**2) for e in fem.mesh.elements.values()]
        print(f"解析後の磁束密度: Min={np.min(flux_mags):.6f}, Max={np.max(flux_mags):.6f}")
        
        # デバッグ：解析後の材料分布を確認
        iron_after = sum(1 for e in fem.mesh.elements.values() if e.material.value == 2)
        air_after = sum(1 for e in fem.mesh.elements.values() if e.material.value == 3)
        print(f"解析後の材料分布: 鉄={iron_after}, 空気={air_after}")
        
        output_filename = "output_model_iron_air.vtk"
        print(f"**** Start Outputing Result {output_filename}")
        FileIO.output_mesh(output_filename, fem.mesh)
        print(f"**** End Outputing Result")
        
        
        print("** End FEM ")
        
        

if __name__ == "__main__":
    main = Main()
    main.run_fem()
