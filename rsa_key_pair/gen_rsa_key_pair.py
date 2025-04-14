import base64
import os
from cryptography.hazmat.primitives.asymmetric import rsa, padding as rsa_padding
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.serialization import load_pem_private_key, load_der_public_key, \
    Encoding, PrivateFormat, PublicFormat, NoEncryption
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend
from base64 import b64decode, b64encode
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey



class CryptoUtils:
    """
    加密解密工具类
    """

    @staticmethod
    def generate_aes_key(length: int = 32) -> str:
        """
        生成 AES 密钥

        :param length: 密钥长度（16, 24, 32 字节）
        :return: Base64 编码的 AES 密钥
        """
        key = os.urandom(length)
        return b64encode(key).decode()

    @staticmethod
    def generate_rsa_key_pair_pkcs8(key_size: int = 2048) -> tuple[str, str]:
        """
        生成 RSA 密钥对 PKCS#8 格式，并返回去除头尾标识和换行符的 Base64 编码内容

        :param key_size: 密钥大小（默认 2048 位）
        :return: 去除头尾标识和换行符的 Base64 编码 RSA 私钥和公钥
        """
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=key_size,
            backend=default_backend()
        )
        public_key = private_key.public_key()

        private_key_pem = private_key.private_bytes(
            encoding=Encoding.PEM,
            format=PrivateFormat.PKCS8,
            encryption_algorithm=NoEncryption()
        )
        public_key_pem = public_key.public_bytes(
            encoding=Encoding.PEM,
            format=PublicFormat.SubjectPublicKeyInfo
        )

        # 内联去除头尾标识和换行符
        def strip_pem_format(pem_key: str) -> str:
            lines = pem_key.strip().splitlines()
            base64_lines = lines[1:-1]  # 去掉头尾标识
            return ''.join(base64_lines)  # 合并为单行 Base64

        private_key_stripped = strip_pem_format(private_key_pem.decode())
        public_key_stripped = strip_pem_format(public_key_pem.decode())

        return private_key_stripped, public_key_stripped

    @staticmethod
    def aes_encrypt(key: str, content: str) -> str:
        """
        使用 AES 加密数据，并将 IV 嵌入密文

        :param key: AES 密钥
        :param content: 明文
        :return: 返回含 IV + 完整密文（前16位IV）
        """
        iv = os.urandom(16)  # 生成随机 IV
        cipher = Cipher(algorithms.AES(b64decode(key)), modes.CBC(iv), backend=default_backend())
        encryptor = cipher.encryptor()

        # 填充明文
        padder = padding.PKCS7(algorithms.AES.block_size).padder()
        padded_data = padder.update(content.encode()) + padder.finalize()
        # 加密
        ciphertext = encryptor.update(padded_data) + encryptor.finalize()
        return b64encode(iv + ciphertext).decode()

    @staticmethod
    def aes_decrypt(key: str, content: str) -> str:
        """
        使用 AES 解密数据，从密文中提取 IV

        :param key: AES 密钥
        :param content: 含 IV + 完整密文（前16位IV）
        :return: 解密后的明文
        """
        content = b64decode(content)
        iv = content[:16]  # 提取前 16 字节的 IV
        ciphertext = content[16:]  # 剩余部分是密文

        cipher = Cipher(algorithms.AES(b64decode(key)), modes.CBC(iv), backend=default_backend())
        decrypted = cipher.decryptor()

        # 解密数据
        padded_data = decrypted.update(ciphertext) + decrypted.finalize()
        # 去除填充
        unpadder = padding.PKCS7(algorithms.AES.block_size).unpadder()
        plaintext = unpadder.update(padded_data) + unpadder.finalize()
        return plaintext.decode()

    @staticmethod
    def rsa_encrypt(public_key: str, content: str) -> str:
        """
        使用 RSA 公钥加密内容

        :param public_key: Base64 编码的 RSA 公钥字符串（无头无尾）
        :param content: 要加密的内容
        :return: 加密后的内容
        """
        public_key = load_der_public_key(b64decode(public_key), backend=default_backend())
        encrypted_key = public_key.encrypt(
            content.encode(),
            rsa_padding.OAEP(
                mgf=rsa_padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return b64encode(encrypted_key).decode()

    @staticmethod
    def rsa_decrypt(private_key: str, content: str, password: str = None) -> str:
        """
        使用 RSA 私钥解密 AES 密钥

        :param private_key: Base64 编码的 RSA 私钥字符串（无头无尾）
        :param content: 要解密的内容
        :param password: 私钥密码
        :return: 解密后的内容
        """
        # 将 Base64 字符串重新构建为 PEM 格式
        pem_private_key = (
            f"-----BEGIN PRIVATE KEY-----\n"
            f"{private_key}\n"
            f"-----END PRIVATE KEY-----"
        )
        # 加载 PEM 格式的私钥
        private_key = load_pem_private_key(
            pem_private_key.encode(),
            password=password.encode() if password else None,  # 确保私钥无密码
            backend=default_backend()
        )
        # 解密内容
        decrypted_key = private_key.decrypt(
            b64decode(content),
            rsa_padding.OAEP(
                mgf=rsa_padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return decrypted_key.decode()

