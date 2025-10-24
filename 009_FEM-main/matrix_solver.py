import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import cg, spilu, LinearOperator

class MatrixSolver:

    @staticmethod
    def iccg(A, b, tol=1e-8):
        """
        ICCG法（不完全共役勾配法）を実行する静的メソッド。
        
        :param A: 疎行列（csr_matrix）
        :param b: ベクトル
        :param tol: 収束条件の許容誤差
        :return: 解 x と収束情報 info
        """
        
        # 1. ILU分解（不完全LU分解）を使う
        ilu = spilu(A)

        # 2. ILU分解を線形演算子に変換
        def ilu_apply(x):
            return ilu.solve(x)

        M = LinearOperator(A.shape, matvec=ilu_apply)

        # 3. 共役勾配法の実行
        x, info = cg(A, b, M=M, rtol=tol)

        return x, info