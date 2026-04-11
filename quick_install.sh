#!/bin/bash
# 一键依赖安装命令 - 复制粘贴到终端执行

echo "========================================="
echo "  多家族族谱SaaS平台 - 一键依赖安装"
echo "========================================="
echo ""

echo "📋 选择安装方式:"
echo "  1. 系统级安装（推荐，需要sudo密码）"
echo "  2. 用户级安装（无sudo，安装到用户目录）"
echo ""
echo "请选择安装方式（输入1或2）："
read -p "选择: " choice

if [ "$choice" = "1" ]; then
    # 系统级安装
    echo ""
    echo "🚀 开始系统级安装..."
    echo ""
    echo "第1步：更新apt源"
    sudo apt update

    echo "第2步：安装python3-pip"
    sudo apt install -y python3-pip

    echo "第3步：安装所有依赖"
    sudo pip3 install -r /home/wing/familyTree/backend/requirements.txt

    echo "✅ 系统级安装完成！"
    echo ""

elif [ "$choice" = "2" ]; then
    # 用户级安装
    echo ""
    echo "🚀 开始用户级安装..."
    echo ""
    echo "第1步：安装所有依赖到用户目录"
    pip3 install --user -r /home/wing/familyTree/backend/requirements.txt

    echo "第2步：验证安装"
    pip3 show sqlalchemy 2>&1 | head -5

    echo "✅ 用户级安装完成！"
    echo ""

else
    echo "❌ 无效选择，退出"
    exit 1
fi

echo ""
echo "========================================="
echo "  安装完成后验证命令："
echo "========================================="
echo ""
echo "运行以下命令验证安装："
echo ""
echo "python3 verify_env.py"
echo ""
echo "如果所有依赖显示为✅，说明安装成功！"
echo ""
echo "然后可以运行："
echo "  python3 -c 'from backend.src.services.member import MemberService; print(\"✅ MemberService可用\")'"
echo ""
