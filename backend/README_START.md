# 🚀 快速启动 - 初学者

## 一键启动（最简单）

```bash
# 只需要运行这一个命令
./start.sh
```

**会发生什么**：
1. ✅ 检查 Python 版本
2. ✅ 创建/检查虚拟环境
3. ✅ 安装 Python 依赖
4. ✅ 创建配置文件
5. ✅ 测试数据库连接
6. ✅ 启动应用

**预计时间**：
- 首次：3-5 分钟（需要安装依赖）
- 之后：5-10 秒（直接启动）

---

## 🌐 访问应用

启动成功后，在浏览器中打开：

```
http://localhost:8000/docs
```

你会看到完整的 API 文档！

---

## 📋 步骤说明

如果你想了解每一步在做什么，查看：**[LOCAL_DEPLOYMENT_GUIDE.md](./LOCAL_DEPLOYMENT_GUIDE.md)**

包含：
- 详细的每个步骤说明
- 预期结果示例
- 常见问题解决方案
- 完整的配置选项

---

## ⏸️ 快速命令

```bash
# 启动应用
./start.sh

# 停止应用（在运行窗口按 Ctrl+C）

# 查看日志（终端中会显示）
# 应用运行时，所有日志会直接显示
```

---

## 🎉 启动成功标志

当你看到以下输出，说明启动成功：

```
========================================
   🚀 正在启动应用...
========================================

应用将在以下地址运行：
   🌐 http://localhost:8000
   📖 http://localhost:8000/docs

停止应用：按 Ctrl+C
========================================

INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

---

## ❓ 需要帮助？

### 问题：运行 `./start.sh` 时出错

**检查**：
```bash
# 确保你有执行权限
chmod +x start.sh

# 再次运行
./start.sh
```

### 问题：端口 8000 被占用

**解决**：
```bash
# 查找占用端口的程序
lsof -i :8000

# 结束进程
kill <进程ID>
```

### 问题：虚拟环境问题

**解决**：
```bash
# 删除虚拟环境，脚本会重新创建
rm -rf .venv

# 再次运行
./start.sh
```

### 问题：依赖安装失败

**解决**：
```bash
# 手动安装
pip install fastapi uvicorn sqlalchemy

# 然后再次运行
./start.sh
```

---

## 📚 更多信息

- **详细指南**：[LOCAL_DEPLOYMENT_GUIDE.md](./LOCAL_DEPLOYMENT_GUIDE.md)
- **API 文档**：启动后访问 http://localhost:8000/docs
- **生产部署**：[QUICK_START_PROD.md](./QUICK_START_PROD.md)
- **Docker 部署**：[DEPLOYMENT.md](./DEPLOYMENT.md)

---

**祝你启动顺利！** 🎊
