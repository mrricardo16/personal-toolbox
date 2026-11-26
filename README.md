# personal-toolbox

**个人用便捷小工具汇总仓库（Personal Utility Toolbox）。**

本仓库用于集中收录自己日常学习、工作、娱乐和效率场景中开发或使用的实用小工具。定位是**个人工具集合**，而不是单一产品、统一技术栈的工程项目或专门的 AI 应用仓库。

收录原则：解决具体问题、使用方便、独立维护、能实际运行。每个工具放在独立目录，允许采用单文件 HTML、前后端工程、本地可执行程序或自包含部署包；不为保持形式统一而强制使用某种框架。

## 工具索引

| 工具 | 用途 | 使用方式 |
| --- | --- | --- |
| [TRPG AI 主持助手](trpg-dm-assistant/README.md) | 单人跑团、剧情和状态管理 | 浏览器打开构建后的 HTML |
| [AI 文档助手](ai-document-writer/README.md) | 公文写作、DOCX 参考、年度总结与 Word 导出 | Windows 便携包 / Linux Web 服务；保留旧版单 HTML |
| [工业场景相机可照范围计算器](camera-fov-calculator/index.html) | 相机视野与可覆盖货位估算 | 浏览器打开 HTML |
| [Codex Bridge](codex-bridge/README.md) | ChatGPT 与 Windows 本地 Codex 会话调度 | 私有插件 / Python 启动器 |

> 各工具的依赖、功能、运行方式及测试情况以对应目录的 README 为准；仓库整体不保证所有工具都能直接双击 HTML 运行。

## 当前工具

### TRPG AI 主持助手（最新版 v1.5.3）

路径：[trpg-dm-assistant/outputs/trpg-dm-assistant.html](trpg-dm-assistant/outputs/trpg-dm-assistant.html)

单人使用的浏览器跑团小游戏。页面负责保存角色、剧本节点、线索、状态和骰点，AI 负责主持叙事、NPC 和剧情推进。

主要能力：

- COC 7 天命五选一（.coc5）和 480 点购点（不含幸运）。
- COC HP、SAN、LUCK 派生值和百分骰检定。
- 支持明骰、暗骰、节点进入检定、行动触发检定和强制/非强制检定。
- 强制 SAN Check、侦查等节点检定由页面规则驱动，非强制明骰可以跳过。
- 严格校验 AI 状态变化协议，初始请求失败后可安全重试或返回行动阶段。
- 修复自由行动被脆弱裁决协议阻断的问题：`decision=check` 自动派生 `required`，并兼容协议版本及 `amount` 参数的安全别名。
- 支持请求提示、案件方向回顾和一次性 KP 方向提示。
- 增加场景连续性保护，阻止未经确认的地点跳转和重复门/房间循环。
- 配置页提供模型下拉选择、跑团温度预设、上下文预算说明和推荐配置。
- 修复当前 Schema 存档导出后无法重新导入的问题，并兼容旧威胁时钟字段。
- 增加威胁时钟统一状态、上一轮撤销、API 协议自检、诊断包导出和长聊天分批渲染。
- API Key 按 API 主机隔离，存档不保存 API 传输配置；远程 API 强制 HTTPS。
- 导入存档会净化临时运行态并限制外部数据规模；API 响应设有 200KB 上限，JSON 修复采用本地确定性策略。
- 生产构建移除测试接口，并通过 GitHub Actions 持续校验安全测试、语法、单文件构建和构建一致性。
- AI JSON 解析加入真实脏响应语料回归，常见格式漂移由本地确定性修复处理，非法业务操作仍整体拒绝。
- v1.5.3 修复线索来源与本轮检定误绑定；内置隐藏线索使用显式获取路线，同时继续允许没有线索、状态或进度的自然叙事回合。

- 结局界面改为玩家可读中文，存档页增加槽位大小、本地占用和审计日志清理。
- 内置多个调查悬疑短剧本，支持前情提要和节点确认。
- 支持 TXT / Markdown 剧本本地导入。
- 支持 DeepSeek、OpenAI、通义千问、Moonshot 等 OpenAI 兼容接口。
- 修复存档页面重绘后按钮事件丢失，保存、另存为、导入、导出和槽位操作持续可用。
- 剧情态势侧栏为张力和调查进度显示当前阶段说明，明确张力代表局势升级而非骰点惩罚。
- 支持本地多槽位存档、导入和导出。

使用说明：[trpg-dm-assistant/README.md](trpg-dm-assistant/README.md)

- 玩家行动发送后立即清空输入框；失败回合可重试、编辑或放弃，并恢复请求前完整状态。
- 地点图保持后台不可见，允许无进展探索；地点协议校正不会向玩家暴露真实出口或唯一正确路线。

- v1.5.1 稳定调查主循环：允许无收益行动，加入 NPC 长期连续性和上下文优先级治理，减少长团中的强行推进与遗忘。

版本记录：

- v1.5.3：修复线索来源误绑定，显式化内置线索路线，保持无收益行动与严格线索保护并存。
- v1.5.2：强化长团世界连续性、重复叙事治理、时间意识与真实 API 压力验收。
- v1.5.1：稳定调查主循环，允许无收益行动，加入 NPC 连续性与上下文优先级治理。
- v1.5.0：重构输入失败恢复、回合回滚和 AI 主持式地点响应。
- v1.4.6：增加检定难度与通过线展示、等值边界校验、分层线索质量、大失败前进代价、剧情态势阶段说明，以及 AI JSON 脏响应确定性修复。
- v1.4.5：修复存档页面重绘后按钮失效，并新增存档交互回归测试。
- v1.4.4：隔离 API 密钥与存档配置，强化外部存档净化、响应上限、本地 JSON 修复、真实协议测试、生产构建安全和永久 CI。
- v1.4.3：修复自由行动被裁决协议阻断的问题，自动派生检定 `required`，兼容协议版本格式及 `by` / `delta` 数值别名。
- v1.4.2：修复 Schema 8 存档导入、统一威胁时钟、加入回合撤销、协议自检、诊断包和长聊天优化。
- v1.4.1：加入请求提示、场景连续性保护、导航历史、模型/温度预设和 Schema 7 存档迁移。
- v1.3.2：加入明骰/暗骰与节点检定触发，强化 SAN Check，修复非法 stateChanges 导致的卡死，并增加安全重试。
- v1.2：完成 COC 创角、预设剧本、浏览器骰点、节点确认和本地存档闭环。

本仓库始终只保留一个 TRPG 产品入口：[trpg-dm-assistant/outputs/trpg-dm-assistant.html](trpg-dm-assistant/outputs/trpg-dm-assistant.html)。它由模块化源码稳定构建，始终指向最新版。

### AI 文档助手（V2.2 协作改稿，发行包 0.3.0）

路径：[新版项目目录](ai-document-writer/) · [原版单文件](ai-document-writer/index.html)

新版是 Vue3 + ASP.NET Core (.NET 10) 工程，提供常规写作、DOCX 多文件参考、年度/多月工作总结、跨月归并和冲突核验、Word 模板 DOCX 导出，以及 JSON/页面 API Key 配置。V0.3.0 新增经审核的中文写作 Skill、AI 定向改稿、版本对比及 A/B 测试入口。

- Windows x64：自包含 ZIP，解压后双击 EXE 自动打开本机网页，无需另装 .NET 或 Node.js。
- Linux x64：自包含服务器 ZIP，可在部署 HTTPS 和认证后通过网页使用。
- 已通过模拟 6 篇 DOCX 的 HTTP 端到端测试和双平台 CI 构建；真实模型内容质量与 Word/WPS 模板视觉验收尚未完成。
- 原版 `index.html` 保持不变，仍然可以直接用浏览器打开。

说明：[项目 README](ai-document-writer/README.md) · [交付状态](ai-document-writer/docs/STATUS.md) · [部署指南](ai-document-writer/docs/DEPLOYMENT.md) · [验收清单](ai-document-writer/docs/ACCEPTANCE.md)。

### 工业场景相机可照范围计算器

路径：[`camera-fov-calculator/index.html`](camera-fov-calculator/index.html)

用于计算工业场景下相机的可照范围，以及考虑货位尺寸、间隔和每边误差余量后可照货位数量，并绘制货位布局示意图。

使用说明见 [camera-fov-calculator/README.md](camera-fov-calculator/README.md)。

### Codex Bridge（v1.1.2）

路径：[codex-bridge/](codex-bridge/) · [使用说明](codex-bridge/README.md)

通过 Desktop Commander 和官方 Codex CLI 管理会话、任务投递、日志监视和结果审查。支持分场景权限路由；本地启动器为 1.1.1。公开源码不含私有插件实例、凭据或运行日志。

## 后续收录方向

优先收录能解决自己实际问题的小型工具，例如 JSON/SQL/Markdown 处理、图片与文件处理、开发调试、办公效率和 AI 辅助。是否新增以实际使用价值为准，不追求工具数量。

新增工具遵循以下约定：

- **独立目录**：代码、资源及使用说明按工具分别维护，尽量避免互相耦合。
- **入口明确**：提供 `README.md`，说明用途、启动方式、依赖和已知限制；入口可以是 `index.html`、可执行程序或构建命令。
- **易于交付**：能单文件运行的尽量保持简单；需要运行环境的提供构建脚本、便携包或安装步骤。

## 安全与使用边界

- 不要把个人 API Key 上传到仓库。
- 不要把涉密资料或不允许发送至外部服务的材料输入工具。
- API 费用由使用者自行承担。
