#!/usr/bin/env python3
"""
Python环境验证脚本
用迹：检查Python环境和依赖包状态
"""

import sys
import subprocess

print("=" * 50)
print("  Python环境验证")
print("=" * 50)
print()

# 检查Python版本
print("🐍 Python版本:")
python_version = sys.version
print(f"  {python_version}")
print()

# 检查pip模块
print("📦 检查pip模块:")
try:
    import pip
    pip_version = pip.__version__
    print(f"  ✅ pip模块可用: {pip_version}")
except ImportError:
    print("  ❌ pip模块不可用")

print()

# 检查关键依赖包
print("📦 检查关键依赖包:")
REQUIRED_PACKAGES = [
    "sqlalchemy", "fastapi", "structlog", "reportlab",
    "alembic", "pydantic", "asyncpg", "uvicorn",
    "python-jose", "passlib", "httpx", "pytest"
]

installed_count = 0
missing_count = 0

for package in REQUIRED_PACKAGES:
    try:
        __import__(package)
        print(f"  ✅ {package}")
        installed_count += 1
    except ImportError:
        print(f"  ❌ {package}")
        missing_count += 1
    except Exception as e:
        print(f"  ⚠️  {package}: {e}")

print()
print(f"📊 统计:")
print(f"  已安装: {installed_count}/{len(REQUIRED_PACKAGES)}")
print(f"  缺失: {missing_count}/{len(REQUIRED_PACKAGES)}")
print()

if missing_count == 0:
    print("🎉 所有关键依赖包已安装！")
    print()
    print("🚀 下一步：验证服务导入")
    print()
    print("验证命令：")
    print("  python3 -c 'from backend.src.services.member import MemberService; print(\"✅ MemberService导入成功\")'")
else:
    print("⚠️  发现缺失的依赖包")
    print()
    print("💡 安装命令：")
    print("  sudo apt install -y python3-pip")
    print("  sudo pip3 install -r backend/requirements.txt")
    print()
    print("或者用户级安装：")
    print("  python3 -m pip install --user <package_name>")

print()
print("=" * 50)
print("  验证完成")
print("=" * 50)
