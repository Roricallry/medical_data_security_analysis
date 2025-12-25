"""
@FileName：paillier_engine.py
@Description：
@Author：Hekunming
@Time：2025/12/22 20:58
@python-version: 
"""

import random
import math
from typing import Tuple, List
import gmpy2
from gmpy2 import mpz


class PaillierEncryption:
    """
    Paillier同态加密系统实现
    支持加法同态：E(m1) * E(m2) = E(m1 + m2)
    """

    def __init__(self, key_size: int = 1024):
        self.key_size = key_size
        self.public_key = None
        self.private_key = None

    def generate_keys(self) -> Tuple[dict, dict]:
        """
        生成Paillier公钥和私钥
        返回: (public_key, private_key)
        """
        # 1. 选择两个大素数 p, q
        p = self._generate_prime(self.key_size // 2)
        q = self._generate_prime(self.key_size // 2)

        # 确保 p 和 q 长度相近
        while abs(p.bit_length() - q.bit_length()) > 2:
            q = self._generate_prime(self.key_size // 2)

        n = p * q
        n_squared = n * n

        # 2. 计算 λ = lcm(p-1, q-1)
        lambda_val = self._lcm(p - 1, q - 1)

        # 3. 选择生成元 g，通常使用 n+1
        g = n + 1

        # 4. 计算 μ = (L(g^λ mod n^2))^{-1} mod n
        # 其中 L(x) = (x-1)/n
        g_lambda = pow(g, lambda_val, n_squared)
        L_val = (g_lambda - 1) // n
        mu = gmpy2.invert(L_val, n)

        self.public_key = {
            'n': n,
            'n_squared': n_squared,
            'g': g
        }

        self.private_key = {
            'lambda_val': lambda_val,
            'mu': mu,
            'p': p,
            'q': q
        }

        return self.public_key, self.private_key

    def encrypt(self, plaintext: int, public_key: dict = None) -> int:
        """
        加密明文整数
        """
        if public_key is None:
            public_key = self.public_key

        n = public_key['n']
        n_squared = public_key['n_squared']
        g = public_key['g']

        # 确保明文在有效范围内
        if plaintext < 0 or plaintext >= n:
            raise ValueError(f"明文 {plaintext} 超出范围 [0, {n - 1}]")

        # 选择随机数 r ∈ Z_n*
        r = self._get_random_coprime(n)

        # 计算密文: c = g^m * r^n mod n^2
        g_m = pow(g, plaintext, n_squared)
        r_n = pow(r, n, n_squared)
        ciphertext = (g_m * r_n) % n_squared

        return ciphertext

    def decrypt(self, ciphertext: int, private_key: dict = None) -> int:
        """
        解密密文到明文整数
        """
        if private_key is None:
            private_key = self.private_key

        n = self.public_key['n'] if self.public_key else private_key['p'] * private_key['q']
        n_squared = n * n
        lambda_val = private_key['lambda_val']
        mu = private_key['mu']

        # 计算明文: m = L(c^λ mod n^2) * μ mod n
        c_lambda = pow(ciphertext, lambda_val, n_squared)
        L_val = (c_lambda - 1) // n
        plaintext = (L_val * mu) % n

        return plaintext

    def homomorphic_add(self, ciphertext1: int, ciphertext2: int, public_key: dict = None) -> int:
        """
        同态加法：E(m1) * E(m2) = E(m1 + m2)
        """
        if public_key is None:
            public_key = self.public_key

        n_squared = public_key['n_squared']

        # 同态加法：c1 * c2 mod n^2
        result = (ciphertext1 * ciphertext2) % n_squared
        return result

    def homomorphic_add_plain(self, ciphertext: int, plaintext: int, public_key: dict = None) -> int:
        """
        密文与明文相加：E(m1) * g^m2 = E(m1 + m2)
        """
        if public_key is None:
            public_key = self.public_key

        n_squared = public_key['n_squared']
        g = public_key['g']

        g_m2 = pow(g, plaintext, n_squared)
        result = (ciphertext * g_m2) % n_squared
        return result

    def _generate_prime(self, bits: int) -> int:
        """生成指定位数的大素数"""
        return gmpy2.next_prime(random.getrandbits(bits))

    def _lcm(self, a: int, b: int) -> int:
        """计算最小公倍数"""
        return abs(a * b) // math.gcd(a, b)

    def _get_random_coprime(self, n: int) -> int:
        """获取与n互质的随机数"""
        while True:
            r = random.randint(1, n - 1)
            if math.gcd(r, n) == 1:
                return r