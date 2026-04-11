# 依赖安装详细指南

**目标**: 安装Python 3.12的所有依赖包，使多家族族谱SaaS平台可运行

---

## 📋 安装步骤

### 第1步：安装python3-pip包管理器

```bash
# 在终端中运行（需要sudo密码）
sudo apt install -y python3-pip
```

**预期结果**:
- python3-pip将被安装到系统
- 可以使用pip3命令安装Python包

---

### 第2步：验证python3-pip安装成功

```bash
# 验证安装
pip3 --version
```

**预期输出**:
```
pip 23.0 from ...
```

---

### 第3步：安装所有依赖包

```bash
# 进入项目目录
cd /home/wing/familyTree

# 安装所有依赖（包括可选依赖）
pip3 install --user -r backend/requirements.txt

# 或者只安装关键依赖
pip3 install --user sqlalchemy fastapi uvicorn structlog
```

**预期输出**:
```
Successfully installed sqlalchemy-2.0.25
Successfully installed fastapi-0.109.0
...
```

---

### 第4步：验证依赖安装

```bash
# 验证关键包
python3 -c "import sqlalchemy; print('✅ SQLAlchemy可用')"
python3 -c "import fastapi; print('✅ FastAPI可用')"
python3 -c "import structlog; print('✅ structlog可用')"
python3 -c "import reportlab; print('✅ ReportLab可用')"
```

**预期输出**:
```
✅ SQLAlchemy可用
✅ FastAPI可用
✅ structlog可用
✅ ReportLab可用
```

---

### 第5步：运行环境验证脚本

```bash
cd /home/wing/familyTree
python3 verify_env.py
```

**预期输出**:
```
==================================================
  Python环境验证
==================================================

📦 检查关键依赖包:
  ✅ sqlalchemy
  ✅ fastapi
  ✅ structlog
  ...

📊 统计:
  已安装: 12/12
  缺失: 0/12

🎉 所有关键依赖包已安装！
```

---

## 🔍 故障排除

### 问题1: sudo密码提示
**解决方案**: 正常输入密码继续安装

### 问题2: pip3安装失败
**可能原因**:
- 网络连接问题
- Python版本不兼容
- 依赖包版本冲突

**解决方案**:
```bash
# 检查网络
ping -c 4 pypi.org

# 更新pip
pip3 install --upgrade pip

# 单独安装问题包
pip3 install --user sqlalchemy
```

### 问题3: 包安装成功但导入失败
**解决方案**:
```bash
# 检查Python路径
which python3
python3 -c "import sys; print(sys.path)"

# 清理缓存
pip3 cache purge
```

---

## 🎯 安装完成后的下一步

### 1. 验证服务导入（1分钟）
```bash
python3 -c "from backend.src.services.member import MemberService; print('✅ MemberService可用')"
python3 -c "from backend.src.services.export import PDFExportService; print('✅ ExportService可用')"
```

### 2. 运行基础测试（2分钟）
```bash
cd /home/wing/familyTree/backend
pytest tests/unit/test_models.py -v
```

### 3. 启动后端服务（1分钟）
```bash
cd /home/wing/familyTree/backend
python3 -m uvicorn src.main:app --host 0.0.0 --port 8000 --reload
```

### 4. 访问API文档
打开浏览器访问：http://localhost:8000/docs

---

## 📊 安装成功验证清单

完成以下所有项目后，说明安装成功：

- [ ] python3-pip安装成功
- [ ] 所有依赖包安装成功
- [ ] 可以导入sqlalchemy
- [ ] 可以导入fastapi
- [ ] 可以导入structlog
- [ ] 可以导入reportlab
- [ ] MemberService导入成功
- [ ] ExportService导入成功
- [ ] VisualizationService导入成功
- [ ] PermissionService导入成功
- [ ] 后端服务可以启动

---

## 📞 需要帮助？

如果遇到问题，请提供以下信息：

1. 错误信息的完整输出
2. 当前执行的具体命令
3. Python版本：`python3 --version`
4. 操作系统：`lsb_release -a`

**常见错误和解决方案**：

错误：`ModuleNotFoundError: No module named 'sqlalchemy'`
- 原因：依赖未正确安装
- 解决：重新运行pip3 install命令

错误：`ImportError: cannot import name 'structlog'`
- 原因：包名错误或版本问题
- 解决：检查requirements.txt中的包名，尝试pip3 show structlog

错误：`permission denied`
- 原因：sudo权限不足
- 解决：联系系统管理员获取sudo权限

---

**预计安装时间**: 10-20分钟（取决于网络速度）
**难度**: 简单 - 只需执行几个命令

开始安装后，请告诉我每一步的执行结果，我可以提供实时帮助！
