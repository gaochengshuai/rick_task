# Harbor Run 本地测试指南

## 📋 概述

由于系统中安装的 `harbor` CLI 工具是用于管理 Harbor 镜像仓库的工具（而非 Hippo-Harbor 任务框架），我们创建了一个 Python 脚本来模拟完整的 `harbor run -p <path> -a oracle` 流程。

## 🚀 使用方法

### 方式 1：使用 Python 脚本（推荐）

```powershell
cd d:\softCode\rick_task
python harbor-run-sim.py .
```

这个脚本会：
1. ✅ 构建 Docker 镜像
2. ✅ 执行 solve.sh（Agent）
3. ✅ 运行 test.sh（Verifier）
4. ✅ 生成 jobs/ 目录结构
5. ✅ 写入 reward.txt
6. ✅ 生成 result.json

### 方式 2：直接使用 Docker 命令

如果您只想快速验证，可以使用以下命令：

```powershell
# 构建镜像
docker build -t rick_task_env environment/

# 执行完整流程
docker run --rm -v ${PWD}\solution:/solution:ro -v ${PWD}\tests:/tests:ro rick_task_env bash -c "bash /solution/solve.sh && echo SOLVE_DONE && test -f /app/output.json && echo OUTPUT_EXISTS && bash /tests/test.sh"
```

## 📁 输出文件结构

运行后会在当前目录生成 `jobs/` 文件夹：

```
jobs/
└── <timestamp>/
    ├── <task>__<id>/
    │   ├── agent/
    │   │   ├── oracle.txt        # Agent 执行输出
    │   │   └── exit-code.txt     # 退出码
    │   └── verifier/
    │       ├── test-stdout.txt   # 测试输出
    │       └── reward.txt        # 奖励值 (1.0 或 0.0)
    └── result.json               # 运行汇总
```

## ✅ 成功标志

当看到以下输出时，表示测试通过：

```
🎉 Congratulations! All tests passed!

Status: ✅ SUCCESS
Reward: 1.0
```

检查 `reward.txt` 应为 `1.0`：

```powershell
Get-Content "jobs\<timestamp>\<task>__<id>\verifier\reward.txt"
# 输出: 1.0
```

## 🔍 调试技巧

如果测试失败，可以检查以下文件：

1. **Agent 输出**：`jobs/<...>/agent/oracle.txt`
2. **测试输出**：`jobs/<...>/verifier/test-stdout.txt`
3. **运行日志**：查看控制台输出中的错误信息

## ⚠️ 注意事项

1. **不要修改业务文件**：
   - `environment/app/analyze.py`（SHA 校验）
   - `environment/data/access.log`（SHA 校验）

2. **路径契约必须满足**：
   - `/app/analyze.py` - 业务代码
   - `/app/access.log` - 输入数据
   - `/app/output.json` - 输出结果
   - `/logs/verifier/reward.txt` - 奖励值

3. **Dockerfile 规范**：
   - 使用 LTS 版本的 Python（如 3.12-slim）
   - 明确 COPY app/ 和 data/，避免 COPY .
   - 创建 /logs/verifier 目录

## 📊 评分标准

- **Step 1**（Oracle 校验）：0.6 分
  - reward = 1.0 → 通过
  - reward = 0.0 → 失败（总分 0）

- **Step 2**（Image 框架合规）：0.0-0.4 分
  - 静态检查 image 内的文件结构
  - 验证路径契约

- **总分**：≥ 0.80 视为通过

## 🎯 当前状态

✅ **所有测试已通过**
- Reward: 1.0
- 5/5 测试用例通过
- Image 结构符合 Harbor 规范
