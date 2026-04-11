# 本地部署指南 - 初学者版

## 📋 目录

1. [检查环境](#1-检查环境)
2. [安装依赖](#2-安装依赖)
3. [配置环境](#3-配置环境)
4. [启动应用](#4-启动应用)
5. [验证部署](#5-验证部署)
6. [常用操作](#6-常用操作)
7. [常见问题](#7-常见问题)

---

## 1. 检查环境

### 1.1 检查 Python 版本

```bash
# 打开终端，输入以下命令：
python3 --version
```

**预期结果**：
```
Python 3.12.3
```

✅ 如果看到 `Python 3.x.x`（x 是数字），继续
❌ 如果看到 `command not found` 或版本 < 3.10，需要安装 Python 3.12+

**如何安装 Python 3.12**：
- **Windows**: 访问 https://www.python.org/downloads/ 下载安装
- **Mac**: `brew install python@3.12`
- **Linux**: `sudo apt install python3.12`

### 1.2 检查当前目录

```bash
# 确保你在正确的目录
pwd
```

**预期结果**：
```
/home/wing/familyTree/backend
```

✅ 如果看到上面的路径，继续
❌ 如果不是，需要进入正确目录：
```bash
cd /home/wing/familyTree/backend
```

### 1.3 检查已有文件

```bash
# 查看项目文件
ls -la
```

**应该看到**：
- `src/` - 源代码目录
- `requirements.txt` - Python 依赖列表
- `.env` - 环境变量文件（如果存在）

---

## 2. 安装依赖

### 2.1 创建虚拟环境（推荐）

```bash
# 创建虚拟环境
python3 -m venv .venv

# 激活虚拟环境
source .venv/bin/activate
```

**如何知道虚拟环境已激活**：
- 提示符前会看到 `(.venv)`，像这样：
```
(.venv) username@computer:~/familyTree/backend$
```

**如果不想用虚拟环境**（简单但可能有问题）：
```bash
# 直接安装到系统（不推荐，但最简单）
pip3 install --break-system-packages -r requirements.txt
```

### 2.2 安装 Python 依赖

```bash
# 确保虚拟环境已激活
source .venv/bin/activate

# 安装所有依赖（这会花几分钟）
pip install -r requirements.txt
```

**预期结果**：
```
Collecting fastapi...
Installing collected packages...
Successfully installed fastapi-0.109.0
... (会看到很多包被安装)
```

✅ 如果看到 `Successfully installed`，继续
❌ 如果看到错误，检查网络连接或重试

### 2.3 验证安装

```bash
# 检查关键包是否安装
pip list | grep -E "fastapi|uvicorn|sqlalchemy"
```

**预期结果**：
```
fastapi         0.109.0
uvicorn         0.27.0
sqlalchemy      2.0.25
```

✅ 如果看到这些包，继续

---

## 3. 配置环境

### 3.1 创建环境变量文件

```bash
# 创建 .env 文件
cat > .env << 'EOF'
# 本地开发环境配置
DATABASE_URL=sqlite:///./familytree.db
REDIS_URL=redis://localhost:6379/0
ENVIRONMENT=development
DEBUG=true
JWT_SECRET_KEY=development-secret-key-for-local-use-only
CORS_ORIGINS=["http://localhost:5173", "http://localhost:3000"]
EOF
```

**这做了什么**：
- 创建了一个配置文件
- 设置使用 SQLite 数据库（无需额外安装）
- Redis 是可选的（如果没有 Redis 会警告但不影响使用）
- 设置为开发模式
- 允许本地前端访问

### 3.2 检查 .env 文件

```bash
# 查看创建的配置
cat .env
```

**预期结果**：
```
DATABASE_URL=sqlite:///./familytree.db
REDIS_URL=redis://localhost:6379/0
ENVIRONMENT=development
DEBUG=true
JWT_SECRET_KEY=development-secret-key-for-local-use-only
...
```

✅ 如果看到这些内容，继续

### 3.3（可选）测试数据库连接

```bash
# 测试 SQLite 是否能工作
python3 << 'PYEOF'
import sqlite3
try:
    conn = sqlite3.connect('familytree.db')
    print("✅ 数据库连接成功！")
    conn.close()
except Exception as e:
    print(f"❌ 数据库连接失败: {e}")
PYEOF
```

**预期结果**：
```
✅ 数据库连接成功！
```

---

## 4. 启动应用

### 4.1 启动方式 A：简单启动（推荐）

```bash
# 确保虚拟环境已激活
source .venv/bin/activate

# 启动应用
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

**这做了什么**：
- `uvicorn` - Python web 服务器
- `src.main:app` - 应用入口点
- `--host 0.0.0.0` - 监听所有网络接口
- `--port 8000` - 使用 8000 端口
- `--reload` - 代码修改后自动重启

**预期结果**：
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

**如何知道应用正在运行**：
- 终端不会返回到提示符
- 你会看到类似上面的输出
- 可以打开新终端输入命令

### 4.2 启动方式 B：后台启动

如果你想在启动后继续使用终端：

```bash
# 后台启动（输出到日志文件）
uvicorn src.main:app --host 0.0.0.0 --port 8000 \
  > logs/uvicorn.log 2>&1 &

# 保存进程 ID
echo $! > logs/uvicorn.pid

# 查看日志
tail -f logs/uvicorn.log
```

**预期结果**：
```
[1] 12345
# 返回一个数字，这是进程 ID
```

### 4.3 停止应用

```bash
# 如果是前台运行，按 Ctrl+C

# 如果是后台运行：
kill $(cat logs/uvicorn.pid)
```

---

## 5. 验证部署

### 5.1 检查健康端点

打开**新终端**（保持应用运行的终端），输入：

```bash
# 测试健康检查
curl http://localhost:8000/health
```

**预期结果**：
```json
{
  "status": "healthy",
  "timestamp": "2026-04-11T03:00:00.000000"
}
```

✅ 如果看到上面的 JSON，应用正常工作！

### 5.2 访问 API 文档

**在浏览器中打开**：
```
http://localhost:8000/docs
```

**你会看到**：
- FastAPI 自动生成的交互式 API 文档
- 可以点击"Try it out"按钮测试每个 API
- 看到所有可用的端点

### 5.3 测试根端点

```bash
# 测试根端点
curl http://localhost:8000/
```

**预期结果**：
```json
{
  "name": "Family Tree API",
  "version": "1.0.0",
  "status": "running",
  "docs": "/docs",
  "health": "/health"
}
```

### 5.4 查看所有可用端点

在浏览器中访问 `http://localhost:8000/docs`，你会看到：

- **Auth** - 认证相关（登录、注册等）
- **Family Trees** - 族谱管理
- **Members** - 成员管理
- **Relationships** - 关系管理
- **History** - 家族历史
- **Visualizations** - 可视化图表
- **Export** - 导出功能
- **Permissions** - 权限管理
- **Join Requests** - 加入请求
- **Health** - 健康检查

---

## 6. 常用操作

### 6.1 开发时重新启动

当你修改代码后，如果使用了 `--reload` 参数，应用会自动重启。

**如果需要手动重启**：

```bash
# 停止应用（在运行终端按 Ctrl+C）

# 重新启动
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

### 6.2 查看日志

**应用运行的终端**：
- 直接在终端查看

**后台运行的应用**：
```bash
# 实时查看日志
tail -f logs/uvicorn.log

# 查看最近 100 行
tail -100 logs/uvicorn.log

# 搜索错误
grep "ERROR" logs/uvicorn.log
```

### 6.3 测试 API

**使用 curl（命令行）**：
```bash
# 获取健康状态
curl http://localhost:8000/health

# 获取根信息
curl http://localhost:8000/

# 查看响应详情（格式化 JSON）
curl http://localhost:8000/health | python3 -m json.tool
```

**使用浏览器**：
- 访问 `http://localhost:8000/docs`
- 点击任何端点
- 点击"Try it out"
- 点击"Execute"

### 6.4 修改配置

如果你想修改配置：

```bash
# 编辑 .env 文件
nano .env

# 或者使用其他编辑器
vim .env
# 或者
code .env
```

**修改后需要重启应用**。

### 6.5 清理数据

如果你想重新开始：

```bash
# 停止应用（按 Ctrl+C）

# 删除数据库
rm familytree.db

# 重新启动应用
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 7. 常见问题

### 问题 1：端口 8000 已被占用

**错误信息**：
```
OSError: [Errno 98] Address already in use
```

**解决方案**：
```bash
# 找出占用 8000 端口的进程
lsof -i :8000

# 或者
netstat -tulnp | grep :8000

# 结束进程（把 PID 替换为实际进程 ID）
kill <PID>

# 重新启动应用
```

### 问题 2：模块未找到

**错误信息**：
```
ModuleNotFoundError: No module named 'fastapi'
```

**解决方案**：
```bash
# 确保虚拟环境已激活
source .venv/bin/activate

# 重新安装依赖
pip install -r requirements.txt

# 重新启动
uvicorn src.main:app --host 0.0.0.0 --port 8000
```

### 问题 3：权限错误

**错误信息**：
```
PermissionError: [Errno 13] Permission denied: 'familytree.db'
```

**解决方案**：
```bash
# 删除现有数据库
rm familytree.db

# 重新启动（会创建新的数据库）
uvicorn src.main:app --host 0.0.0.0 --port 8000
```

### 问题 4：导入错误

**错误信息**：
```
ImportError: cannot import name '...' from '...'
```

**解决方案**：
```bash
# 确保在正确的目录
pwd
# 应该看到：/home/wing/familyTree/backend

# 如果不是，进入正确目录
cd /home/wing/familyTree/backend
```

### 问题 5：应用不响应

**现象**：
- 应用启动了，但访问时超时或连接被拒绝

**检查步骤**：
```bash
# 1. 检查应用是否真的在运行
ps aux | grep uvicorn

# 2. 检查端口
netstat -tulnp | grep :8000

# 3. 尝试本地连接
curl http://127.0.0.1:8000/health

# 4. 如果都不行，停止并重启
# 按 Ctrl+C，然后重新运行启动命令
```

### 问题 6：虚拟环境问题

**现象**：
- 运行 `source .venv/bin/activate` 时出错
- 或者安装包到了系统而不是虚拟环境

**解决方案**：
```bash
# 1. 删除旧的虚拟环境
rm -rf .venv

# 2. 创建新的虚拟环境
python3 -m venv .venv

# 3. 激活虚拟环境
source .venv/bin/activate

# 4. 验证虚拟环境已激活
which python
# 应该显示：/home/wing/familyTree/backend/.venv/bin/python

# 5. 重新安装依赖
pip install -r requirements.txt
```

### 问题 7：依赖安装失败

**错误信息**：
```
ERROR: Could not find a version that satisfies the requirement
```

**解决方案**：
```bash
# 1. 更新 pip
pip install --upgrade pip

# 2. 清理 pip 缓存
pip cache purge

# 3. 重新安装
pip install -r requirements.txt

# 4. 如果还是失败，尝试逐个安装
pip install fastapi
pip install uvicorn
# ... （逐个安装 requirements.txt 中的包）
```

---

## 8. 一键启动脚本

如果你想要更简单的方式，创建一个启动脚本：

```bash
# 创建启动脚本
cat > start.sh << 'EOF'
#!/bin/bash

# 激活虚拟环境
source .venv/bin/activate

# 检查数据库是否存在
if [ ! -f familytree.db ]; then
    echo "首次启动，将创建新数据库..."
fi

# 创建日志目录
mkdir -p logs

# 启动应用
echo "正在启动应用..."
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
EOF

# 添加执行权限
chmod +x start.sh

# 使用脚本启动
./start.sh
```

---

## 9. 快速检查清单

部署后，运行这些命令验证一切正常：

```bash
# ✅ 检查 1：Python 版本
python3 --version

# ✅ 检查 2：虚拟环境激活
which python

# ✅ 检查 3：依赖已安装
pip list | grep fastapi

# ✅ 检查 4：配置文件存在
cat .env

# ✅ 检查 5：应用运行中
curl http://localhost:8000/health

# ✅ 检查 6：API 文档可访问
# 浏览器打开：http://localhost:8000/docs
```

---

## 10. 下一步

部署成功后，你可以：

### 学习 API
- 访问 `http://localhost:8000/docs`
- 尝试不同的端点
- 查看请求和响应格式

### 运行测试
```bash
# 运行测试套件
pytest tests/

# 查看测试结果
# 会显示：✅ 通过，❌ 失败
```

### 开发功能
- 使用代码编辑器修改 `src/` 中的文件
- 由于 `--reload` 参数，修改会自动生效
- 在浏览器中测试更改

### 查看 API 文档
- 每个端点都有详细说明
- 包含请求示例
- 可以直接测试

---

## 🎉 恭喜！

如果你到了这里，说明你已经成功部署了应用！

**现在可以**：
1. ✅ 访问 API：http://localhost:8000/docs
2. ✅ 测试不同的端点
3. ✅ 查看源代码并开始学习
4. ✅ 修改代码并看到变化

**需要帮助**？
- 查看上面的"常见问题"部分
- 查看 API 文档了解每个端点的用途
- 运行 `pytest` 查看测试示例

**祝你学习愉快！** 🚀
