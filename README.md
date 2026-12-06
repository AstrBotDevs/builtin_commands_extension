# Builtin Commands Extension

这是 AstrBot 的内置指令扩展插件，同时兼容 AstrBot `v4.23+` 和 `v4.30+`。

从 AstrBot `builtin_commands` 中迁出的非核心指令会放在这里维护。核心内置指令仍保留在 AstrBot 主程序中，包括：

- `/help`
- `/sid`
- `/name`
- `/reset`
- `/stop`
- `/new`
- `/stats`
- `/provider`
- `/dashboard_update`
- `/set`
- `/unset`

## 提供的指令

本插件提供以下扩展指令：

- `/llm`：切换 LLM 聊天开关。AstrBot `v4.30+` 只修改当前会话；没有会话覆盖时，按绑定配置档的当前值切换。`/llm --inherit` 恢复继承。旧版直接切换绑定配置档的开关。其他参数只显示用法。
- `/plugin`：插件管理（`ls` / `on` / `off` / `get` / `help`）
- `/op`：授权管理员
- `/deop`：取消管理员授权
- `/model`：查看或切换模型
- `/history [页码]`：每页最多显示 6 条对话记录。省略页码或页码小于 1 时显示首页，超过总页数时显示末页记录；没有历史时只提示“无历史记录”。
- `/ls [页码]`：分页查看对话列表。空列表保留会话状态，不显示页码；单页显示页码，多页另附 `/ls 2` 翻页提示。
- `/groupnew <群聊 ID>`：为目标群创建并切换到新对话。如果旧 DeerFlow 线程清理未完成，回复会给出完整的新 CID，可在目标群执行 `/del` 重试清理。
- `/switch`：切换对话
- `/rename`：重命名当前对话
- `/del`：删除当前对话，或重置受支持的第三方运行器会话。如果 DeerFlow 线程清理未完成，可以用 `/del` 重试。
- `/persona`：无参查看当前人格和用法；`/persona view <名称>` 查看人格详情，`/persona <名称>` 切换人格，名称可以包含空格。仅 AstrBot `v4.30+` 支持用 `/persona --inherit` 恢复继承。

## 多语言

插件通过 `.astrbot-plugin/i18n/zh-CN.json` 和 `en-US.json` 提供 WebUI 展示用的 `display_name`、`short_desc`、`desc` 翻译；当前界面语言没有对应文件或字段时，WebUI 回退到 `metadata.yaml`。

指令回复语言跟随会话配置 `platform_settings.locale`（WebUI 的“平台与消息 → 基本 → 系统语言”），支持 `zh-CN` 和 `en-US`，缺失或不支持的值回退到 `zh-CN`。AstrBot `v4.30+` 通过 `context.get_locale()` 读取该值，旧版本直接读取同一配置项。运行时翻译表位于 `i18n.py`。

## 说明

该插件复用 AstrBot 原有内置指令实现，目录结构与原 `astrbot/builtin_stars/builtin_commands` 保持一致：

```text
builtin_commands_extension/
├── main.py
├── metadata.yaml
├── i18n.py
├── .astrbot-plugin/
│   └── i18n/
│       ├── zh-CN.json
│       └── en-US.json
└── commands/
```

如需禁用这些扩展指令，可以在 WebUI 的插件管理中停用 `builtin_commands_extension`。
