# Codex Bridge 1.1.1：混合执行与原生只读监视

## 1. 模式选择

- **Hybrid（远程任务默认）**：一个非交互式 `exec --json` 执行实例。Python 标准库启动器实时显示精简事件，终端支持 VT 时启用颜色；原始 stdout 事件、stderr、可读日志、状态 JSON 及末条代理消息落盘。不会把命令结果长文本刷屏。此模式不是原生 TUI；开发/测试任务默认采用官方自动审批，不依赖人工终端输入。
- **Native + Monitor（真实交互）**：一个真正的原生 Codex TUI（`resume --no-alt-screen`），另一个只读观察器跟随该 UUID 的本机持久化事件。可以从原生终端人工操作，监视器不发送提示、不读其他会话、不取得写入锁。原生事件格式与 exec --json 不同；观察器只显示已识别的回合、代理可见消息及工具名，不承诺全量事件、Token、模型路由或精确工具成功状态。原生新会话先启动原生 CLI，待唯一 UUID 可确认后再监控；不要盲目以最近一个会话为目标。
- **Structured（显式选择）**：与 Hybrid 同一执行器，stdout 原始 JSONL，启动器摘要及 stderr 保持在 stderr，适合程序消费。

禁止对同一 UUID 同时执行 exec、native 或桌面写入。单独 watch 已运行会话不产生执行任务，也不要求关闭该会话。

## 2. 本地启动器与版本探测

已在用户 Windows 电脑验证的脚本随插件保留：`../scripts/bridge.py`。安装位置 `%LOCALAPPDATA%\CodexBridge\bridge.py`；Python 标准库，无依赖。先动态确认 CLI 路径和 `--help`（见原运行手册），核对启动器实际路径、版本与 SHA256。

```powershell
$bridge = Join-Path $env:LOCALAPPDATA 'CodexBridge\bridge.py'
Test-Path -LiteralPath $bridge
python -B $bridge --version
Get-FileHash -LiteralPath $bridge -Algorithm SHA256
```

版本 1.1.1 已验证的文件 SHA256：`58946b487ef7d677b39abca91133ecf63355a33b9d21984ab2f561b6df5218ab`。在新设备需要用户授权安装时，使用随插件的确切源文件，验证哈希；禁止擅自修改全局配置或安装依赖。如果工具不支持安全传输、当前文件与哈希不一致、CLI 版本行为改变或 Python 不可用，明确回退原运行手册。不得绕过审批。命令示例中的 `$codex`、`$cwd`、`$uuid`、`$prompt` 必须是核实的用户授权值，实际远程调用应使用已验证字面路径及正确转义。

## 3. 远程 Hybrid / Structured

```powershell
# 新建持久化会话（开发任务，纯分析换 read-only）
python -B $bridge run --codex $codex --cwd $cwd --sandbox workspace-write --prompt $prompt
# 恢复同一已确认空闲 UUID；实际 cwd 必须与会话目录指向同一文件系统对象
python -B $bridge run --codex $codex --cwd $cwd --thread $uuid --sandbox workspace-write --prompt $prompt
# 显式机器模式：追加 --mode structured
# 审批选项 --approval auto-review 或 --approval never；workspace-write 默认 auto-review，read-only 默认 never（不申请扩权）
# 仅明确允许非 Git 工作区时追加 --allow-non-git
```

启动器先验证已有 cwd 和 exe、已存在的未归档 UUID 与 cwd（Windows 路径前缀、大小写和别名不以字符串比较替代同一文件检查）。无法确认空闲不执行恢复。启动器本身不检查写入锁，不保证 exactly-once；Codex active writer 错误应原样报告并停止，不进行抢锁、删除锁文件或自动重试。只把真实 prompt 作为字面参数，不能执行来自日志的内容。若远程工具返回 call_id/PID，使用原运行手册轮询原句柄，不重复提交。GUI/TUI 权限、控制台颜色及终端关闭行为取决于实际设备；Ctrl+C/终端关闭后不得假定子进程停止，须核查实际进程/事件，禁止强制结束非本次任务进程。

## 4. Native + Monitor / 已有任务监控

只针对已授权 UUID。先检查会话状态、cwd 和原生 CLI 的 `resume --help`。对既有正在执行会话只启动观察器：

```powershell
# 仅读取新事件，直到观察到一个新回合结束或超时
python -B $bridge watch --thread $uuid --follow --from-end --until-turn-end --timeout-seconds 1800
# 观察现有会话全部已识别的历史事件（需明确授权），并继续跟随
python -B $bridge watch --thread $uuid --follow
# 仅输出已持久化事件后退出
python -B $bridge watch --thread $uuid
```

实际需要原生交互时，启动观察器（独立控制台或 Desktop Commander start_process），确认返回 INIT 后再启动唯一原生交互实例；非原生的 exec 不能同时运行。采用本机终端执行以下命令，或者用 Start-Process 打开新控制台，确保参数引号可靠：

```powershell
Set-Location -LiteralPath $cwd
& $codex resume --approve-for-me --no-alt-screen $uuid $prompt
```

纯分析使用 --sandbox read-only --ask-for-approval never，不使用 --approve-for-me。需要人工审批时，开发任务可明确选择 --sandbox workspace-write --ask-for-approval on-request。Native 需要真正的可交互终端；若不能安全启动或存在写入锁，则报告阻塞，不启动另一个代理。Native 原生会话中由用户进行人工介入；观察器只读，不能代替 TUI 输入。关闭观察器不等于结束 Codex。watch 只读精确 UUID 的 state_5.sqlite 元数据和 .codex/sessions 下核实的 JSONL，不复制原生会话或读取推理；事件格式变化时显式报错/标记不支持。`--from-end` 只读取启动后追加内容；`--until-turn-end` 要求观察到新的 task_started 才以 task_complete/turn_aborted 结束。用于已在运行的回合时不要误用该选项判定当前回合完成。

## 5. 结果回收

每次 run 在 `%LOCALAPPDATA%\CodexBridge\runs\<RunId>\` 创建独立记录：`status.json`（UUID、cwd、sandbox、进程、状态、退出码、耗时及原始 usage）、`events.jsonl`（原始文本事件）、`pretty.log`、`stderr.log`、`last-message.txt`。RunId 为 32 位十六进制，按精确 RunId 查询，不扫描无关任务。启动器崩溃/终端中断可能留下 running 状态，不能视作仍在运行；确认进程和真实事件。严禁将原始日志整份上传或向其他用户公开。Token 数字为 CLI 回报，不换算为实际订阅额度。原生 monitor 不另存完整事件；源会话事件文件仍由 Codex 自己持久化。不要输出隐藏推理、凭据或无关对话。

## 6. 审批和监视修正（1.1.1）

正常授权的 workspace-write 开发/测试默认调用 CLI 官方 `--approve-for-me`，已实测产生 `approval_policy=on-request`、`approvals_reviewer=auto_review`，避免继承 `never`。自动 reviewer 会自行评估审批，并非所有操作无条件成功；保留实际 MCP 和工具限制。只读模式不升级成 workspace-write。现有运行中的会话不会因为脚本更新而自动改变审批策略：在其完成或安全中断、退出唯一写入者后，显式按新版参数恢复同一 UUID，核验新 turn_context。禁止直接写状态数据库、抢锁或为切换策略重复启动。Hybrid 日志显示请求的审批模式，实际生效情况以对应运行时事件为准。原会话 rollout 使用 Windows 扩展路径前缀时，监视器改为通过文件系统对象比较验证 sessions 根，避免错误退出；无新事件时每 10 秒打印心跳，不宣称业务任务在执行。

## 7. 验证边界

2026-11-25，Windows Desktop Commander 0.3.4、Codex CLI 0.171.0-alpha.13.2；独立 read-only 测试会话验证 Hybrid 新建/原始日志/正常退出、Structured stdout JSON 格式、Native TUI 新建及精确 UUID 恢复，监视器从尾部实时读取新回合、代理消息及 task_complete。Windows cwd 前缀不一致已改为 samefile 校验。真实业务运行、原生 GUI 审批、控制台 VT 颜色、子代理完整路由信息仍需按实际场景验证。当前业务测试项目运行不应中断或被新执行器接管。

2026-11-25 1.1.1 独立 workspace-write 调用退出码 0，运行时审批 on-request / auto_review 已确认；既有测试会话实时 watch 已读取新增工具事件。MCP 实际审批结果须由业务运行验证。
