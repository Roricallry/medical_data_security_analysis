"""
@FileName：key_manager.py.py
@Description：
@Author：Hekunming
@Time：2025/12/23 11:04
@python-version: 
"""
# key_manager.py
import os
import pickle
import json
from pathlib import Path


class KeyManager:
    """密钥管理器：负责公私钥的保存和加载"""

    KEY_DIR = "keys"
    PUBLIC_KEY_FILE = "public_key.pkl"
    PRIVATE_KEY_FILE = "private_key.pkl"
    KEY_INFO_FILE = "key_info.json"

    def __init__(self):
        """初始化密钥管理器"""
        # 确保密钥目录存在
        self.key_dir = Path(self.KEY_DIR)
        self.key_dir.mkdir(exist_ok=True)

    def save_keys(self, public_key, private_key, key_size=512):
        """保存公钥和私钥到文件"""
        try:
            # 保存公钥
            public_key_path = self.key_dir / self.PUBLIC_KEY_FILE
            with open(public_key_path, 'wb') as f:
                pickle.dump(public_key, f)

            # 保存私钥
            private_key_path = self.key_dir / self.PRIVATE_KEY_FILE
            with open(private_key_path, 'wb') as f:
                pickle.dump(private_key, f)

            # 保存密钥信息
            key_info = {
                'key_size': key_size,
                'key_algorithm': 'Paillier',
                'created_at': self._get_current_time(),
                'public_key_path': str(public_key_path),
                'private_key_path': str(private_key_path)
            }

            key_info_path = self.key_dir / self.KEY_INFO_FILE
            with open(key_info_path, 'w') as f:
                json.dump(key_info, f, indent=2)

            print(f"✅ 密钥已保存到目录: {self.key_dir}")
            return True

        except Exception as e:
            print(f"❌ 保存密钥失败: {e}")
            return False

    def load_keys(self):
        """从文件加载公钥和私钥"""
        try:
            public_key_path = self.key_dir / self.PUBLIC_KEY_FILE
            private_key_path = self.key_dir / self.PRIVATE_KEY_FILE

            if not public_key_path.exists() or not private_key_path.exists():
                print("⚠️  密钥文件不存在")
                return None, None

            # 加载公钥
            with open(public_key_path, 'rb') as f:
                public_key = pickle.load(f)

            # 加载私钥
            with open(private_key_path, 'rb') as f:
                private_key = pickle.load(f)

            print("✅ 密钥已从文件加载")
            return public_key, private_key

        except Exception as e:
            print(f"❌ 加载密钥失败: {e}")
            return None, None

    def key_exists(self):
        """检查密钥文件是否存在"""
        public_key_path = self.key_dir / self.PUBLIC_KEY_FILE
        private_key_path = self.key_dir / self.PRIVATE_KEY_FILE
        return public_key_path.exists() and private_key_path.exists()

    def get_key_info(self):
        """获取密钥信息"""
        try:
            key_info_path = self.key_dir / self.KEY_INFO_FILE
            if key_info_path.exists():
                with open(key_info_path, 'r') as f:
                    return json.load(f)
        except:
            pass
        return {}

    def backup_keys(self, backup_name=None):
        """备份密钥"""
        if not backup_name:
            backup_name = f"backup_{self._get_current_time()}"

        backup_dir = self.key_dir / "backups" / backup_name
        backup_dir.mkdir(parents=True, exist_ok=True)

        # 复制密钥文件
        import shutil
        files_to_copy = [self.PUBLIC_KEY_FILE, self.PRIVATE_KEY_FILE, self.KEY_INFO_FILE]

        for file_name in files_to_copy:
            src = self.key_dir / file_name
            dst = backup_dir / file_name
            if src.exists():
                shutil.copy2(src, dst)

        print(f"✅ 密钥已备份到: {backup_dir}")
        return str(backup_dir)

    def delete_keys(self):
        """删除密钥文件（谨慎使用）"""
        try:
            public_key_path = self.key_dir / self.PUBLIC_KEY_FILE
            private_key_path = self.key_dir / self.PRIVATE_KEY_FILE
            key_info_path = self.key_dir / self.KEY_INFO_FILE

            for path in [public_key_path, private_key_path, key_info_path]:
                if path.exists():
                    path.unlink()

            print("✅ 密钥文件已删除")
            return True
        except Exception as e:
            print(f"❌ 删除密钥失败: {e}")
            return False

    def _get_current_time(self):
        """获取当前时间字符串"""
        from datetime import datetime
        return datetime.now().strftime("%Y%m%d_%H%M%S")