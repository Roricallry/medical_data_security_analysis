"""
@FileName：run.py
@Description：
@Author：Hekunming
@Time：2025/12/22 20:28
@python-version: 
"""
from app import app
import sys

def main():
    """启动应用"""
    print("=" * 50)
    print("MedSecureStats - 医疗数据安全分析系统（数据库版本）")
    print("数据量：200条以内（小课设）")
    print("=" * 50)

    try:
        # 启动Flask应用
        print("启动Web服务器...")
        print("请访问: http://localhost:5000")
        print("按 Ctrl+C 停止服务器")
        print("-" * 50)

        app.run(debug=True, host='0.0.0.0', port=5000)

    except Exception as e:
        print(f"启动失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()