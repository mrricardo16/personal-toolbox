# Codex Bridge

ChatGPT 与 Windows 本地 Codex 的会话协作工具。通过已连接并获授权的 Desktop Commander Remote 调度 Codex 官方 CLI，管理会话、任务、监视和执行结果。

- 插件版本：**1.1.2**
- 本地 Python 启动器版本：**1.1.1**（本次仅调整任务路由）
- 适用：Windows、已安装并登录的 Codex、Python 3、需要 ChatGPT 调度时已连接的 Desktop Commander Remote。
- 不包含独立 MCP 服务，不安装 Codex，不提供账号凭据，不自动扩大权限。

## 安装本地启动器

在本目录打开 PowerShell：

```powershell
.\scripts\install.ps1
python -B "$env:LOCALAPPDATA\CodexBridge\bridge.py" --version
```

脚本仅安装随仓库提供的本地启动器并校验 SHA-256。已有不同版本时默认拒绝覆盖；明确使用 `-Replace` 才备份并替换。无需管理员权限或第三方 Python 包。

卸载本地启动器：

```powershell
.\scripts\uninstall.ps1
```

卸载只移除与本仓库源文件哈希一致的启动器，保留日志、备份及 Codex 会话。ChatGPT 插件通过平台正常安装/更新流程单独管理；克隆本仓库不会自动创建或授权插件。

## 使用

| 指令 | 功能 |
| --- | --- |
| CB-状态 / CB-列表 | 查询环境、列出会话 |
| CB-新建 / CB-继续 | 在明确工作区开始或恢复普通开发任务 |
| CB-发送 / CB-打开 | 向会话投递任务、打开官方会话深度链接 |
| CB-桌面 | 通过正常交互式授权执行桌面测试 |
| CB-原生 / CB-监控 | 原生终端和只读日志监视 |
| CB-结果 / CB-审查 / CB-协作 | 回收结果、审查和协作 |

完整规则见 [Skill](skills/codex-bridge/SKILL.md)、[运行手册](skills/codex-bridge/references/runbook.md) 和 [Hybrid 使用说明](skills/codex-bridge/references/hybrid.md)。

## 权限与限制

普通开发使用 workspace-write 和官方自动审批；只读检查不申请扩权；桌面操作走正常授权的交互式会话。不将入队视为完成，不并发写入同一会话，不绕过审批。FlaUI/UIA 能否访问真实应用取决于目标环境，仍需实际验证。

运行日志默认保存在本机 `%LOCALAPPDATA%\CodexBridge\runs`，不要将其、登录凭据、业务资料或私有会话上传到 GitHub。

[更新记录](CHANGELOG.md)
