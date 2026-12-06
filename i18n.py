"""Runtime translations owned by the built-in commands extension plugin."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from astrbot.api import star

DEFAULT_LOCALE = "zh-CN"

MESSAGES: dict[str, dict[str, str]] = {
    "zh-CN": {
        "none_value": "无",
        "no_provider": "未找到任何 LLM 提供商。请先配置。",
        # /op, /deop
        "admin.op_usage": "使用方法: /op <id> 授权管理员；/deop <id> 取消管理员。可通过 /sid 获取 ID。",
        "admin.op_exists": "此用户 ID 已在管理员名单内。",
        "admin.op_done": "授权成功。",
        "admin.deop_usage": "使用方法: /deop <id> 取消管理员。可通过 /sid 获取 ID。",
        "admin.deop_done": "取消授权成功。",
        "admin.deop_missing": "此用户 ID 不在管理员名单内。",
        # /llm
        "llm.usage": "用法：/llm 或 /llm --inherit",
        "llm.inherit_done": "已恢复继承配置文件的 LLM 开关设置。",
        "llm.inherit_unsupported": "当前 AstrBot 版本不支持会话级配置继承。",
        "llm.status_on": "开启",
        "llm.status_off": "关闭",
        "llm.session_toggled": "已为当前会话{status} LLM 聊天功能。",
        "llm.toggled": "{status} LLM 聊天功能。",
        # /plugin ls, on, off, get, help
        "plugin.loaded_header": "已加载的插件：\n",
        "plugin.entry": "- `{name}` By {author}: {desc}",
        "plugin.inactive_suffix": " (未启用)",
        "plugin.none_loaded": "没有加载任何插件。",
        "plugin.ls_tip": "\n使用 /plugin help <插件名> 查看插件帮助和加载的指令。\n使用 /plugin on/off <插件名> 启用或者禁用插件。",
        "plugin.demo_off": "演示模式下无法禁用插件。",
        "plugin.off_usage": "/plugin off <插件名> 禁用插件。",
        "plugin.manager_unavailable": "插件管理器不可用。",
        "plugin.not_found": "未找到插件 {name}。",
        "plugin.reserved": "插件 {name} 是 AstrBot 内置保留插件，无法通过此指令禁用。",
        "plugin.off_failed": "禁用插件 {name} 失败，请查看日志。",
        "plugin.off_done": "插件 {name} 已禁用。",
        "plugin.demo_on": "演示模式下无法启用插件。",
        "plugin.on_usage": "/plugin on <插件名> 启用插件。",
        "plugin.on_failed": "启用插件 {name} 失败，请查看日志。",
        "plugin.on_done": "插件 {name} 已启用。",
        "plugin.demo_get": "演示模式下无法安装插件。",
        "plugin.get_usage": "/plugin get <插件仓库地址> 安装插件",
        "plugin.get_failed": "安装插件失败，请查看日志。",
        "plugin.get_done": "安装插件成功。",
        "plugin.disabled_suffix": " (已禁用)",
        "plugin.help_usage": "/plugin help <插件名> 查看插件信息。",
        "plugin.help_not_found": "未找到此插件。",
        "plugin.help_meta": "\n\n✨ 作者: {author}\n✨ 版本: {version}",
        "plugin.help_commands_header": "\n\n🔧 指令列表：\n",
        "plugin.help_tip": "\nTip: 指令的触发需要添加唤醒前缀，默认为 /。\n",
        "plugin.help_title": "🧩 插件 {name} 帮助信息：\n",
        "plugin.help_readme": "更多帮助信息请查看插件仓库 README。",
        # /history, /ls, /groupnew, /switch, /rename, /del
        "conv.history_header": "当前对话历史记录：",
        "conv.no_history": "无历史记录",
        "conv.page": "第 {page} 页 | 共 {total} 页",
        "conv.history_tip": "*输入 /history 2 跳转到第 2 页",
        "conv.list_unsupported": "{runners} 对话列表功能暂不支持。",
        "conv.list_header": "对话列表：\n---\n",
        "conv.new_title": "新对话",
        "conv.list_empty": "暂无对话。\n",
        "conv.list_item": "{index}. {title}({cid})\n  人格情景: {persona}\n  上次更新: {updated}\n",
        "conv.list_separator": "---\n",
        "conv.current": "\n当前对话: {title}({cid})",
        "conv.current_none": "\n当前对话: 无",
        "conv.current_session_persona": "\n当前会话人格情景: {name}",
        "conv.isolation_personal": "\n会话隔离粒度: 个人",
        "conv.isolation_group": "\n会话隔离粒度: 群聊",
        "conv.list_tip": "\n*输入 /ls 2 跳转到第 2 页",
        "conv.groupnew_usage": "请输入群聊 ID。/groupnew 群聊ID。",
        "conv.groupnew_done": "群聊 {session} 已切换到新对话: {title}({cid})。",
        "conv.groupnew_cleanup_incomplete": "旧 DeerFlow 线程清理未完成，请在目标群执行 /del 重试清理。",
        "conv.switch_usage": "请输入对话序号。/switch 对话序号。/ls 查看对话 /new 新建对话",
        "conv.switch_type_error": "类型错误，请输入数字对话序号。",
        "conv.switch_index_error": "对话序号错误，请使用 /ls 查看",
        "conv.switch_done": "切换到对话: {title}({cid})。",
        "conv.rename_usage": "请输入新的对话名称。",
        "conv.no_active": "当前未处于对话状态，请 /switch 序号 切换或 /new 创建。",
        "conv.rename_done": "重命名对话成功。",
        "conv.del_denied": "会话处于群聊，并且未开启独立会话，并且您 (ID {sender}) 不是管理员，因此没有权限删除当前对话。",
        "conv.del_reset_done": "重置对话成功。",
        "conv.del_cleanup_incomplete": "DeerFlow 线程清理未完成，请用 /del 重试。",
        "conv.del_done": "删除当前对话成功。不再处于对话状态，使用 /switch 序号 切换到其他对话或 /new 创建。",
        # /persona
        "persona.help": "[Persona]\n\n- 人格情景列表: `/persona list`\n- 设置人格情景: `/persona 人格`\n- 人格情景详细信息: `/persona view 人格`\n- 取消人格: `/persona unset`{inherit_line}\n\n默认人格情景: {default_persona}\n{current_label}\n\n配置人格情景请前往管理面板-扩展功能-人格\n",
        "persona.inherit_line": "\n- 恢复继承默认人格: `/persona --inherit`",
        "persona.current_session": "当前会话的人格情景: {name}",
        "persona.current_conversation": "当前对话 {title} 的人格情景: {name}",
        "persona.conversation_missing": "当前对话不存在，请先使用 /new 新建一个对话。",
        "persona.name_custom": "{name} (自定义规则)",
        "persona.name_override": "{name} (会话覆盖)",
        "persona.list_header": "📂 人格列表：\n",
        "persona.list_count": "\n共 {count} 个人格",
        "persona.list_tip_set": "\n*使用 `/persona <人格名>` 设置人格",
        "persona.list_tip_view": "*使用 `/persona view <人格名>` 查看详细信息",
        "persona.view_usage": "请输入人格情景名",
        "persona.view_detail": "人格{name}的详细信息：\n{prompt}\n",
        "persona.view_missing": "人格{name}不存在",
        "persona.unset_no_conversation": "当前没有对话，无法取消人格。",
        "persona.unset_done": "取消人格成功。",
        "persona.inherit_unsupported": "当前 AstrBot 版本不支持会话级人格继承。",
        "persona.inherit_done": "已恢复继承配置文件的默认人格。",
        "persona.set_no_conversation": "当前没有对话，请先开始对话或使用 /new 创建一个对话。",
        "persona.set_done": "设置成功。如果您正在切换到不同的人格，请注意使用 /reset 来清空上下文，防止原人格对话影响现人格。{force_warn}",
        "persona.force_warn": "提醒：由于自定义规则，您现在切换的人格将不会生效。",
        "persona.not_found": "不存在该人格情景。使用 /persona list 查看所有。",
        # /model
        "model.switched": "切换模型成功。当前提供商: [{provider}] 当前模型: [{model}]",
        "model.get_current_failed": "获取当前提供商模型列表失败，请查看日志。",
        "model.get_list_failed": "获取模型列表失败，请查看日志。",
        "model.switch_failed": "切换模型失败，请查看日志。",
        "model.cross_switch_failed": "跨提供商切换并设置模型失败，请查看日志。",
        "model.name_empty": "模型名不能为空。",
        "model.not_found": "模型 [{name}] 未在任何已配置的提供商中找到，或所有提供商模型列表获取失败，请检查配置或网络后重试。",
        "model.cross_switched": "检测到模型 [{model}] 属于提供商 [{provider}]，已自动切换提供商并设置模型。",
        "model.index_error": "模型序号错误。",
        "model.list_header": "下面列出了此模型提供商可用模型:",
        "model.current": "\n当前模型: [{model}]",
        "model.list_tip": "\nTips: 使用 /model <模型名/编号> 切换模型。输入模型名时可自动跨提供商查找并切换。",
        # Handler descriptions shown by /plugin help, keyed by handler method name.
        "command.llm": "开启/关闭 LLM",
        "command.plugin": "插件管理",
        "command.plugin_ls": "获取已经安装的插件列表。",
        "command.plugin_off": "禁用插件",
        "command.plugin_on": "启用插件",
        "command.plugin_get": "安装插件",
        "command.plugin_help": "获取插件帮助",
        "command.op": "授权管理员。op <admin_id>",
        "command.deop": "取消授权管理员。deop <admin_id>",
        "command.model_ls": "查看或者切换模型",
        "command.his": "查看对话记录",
        "command.convs": "查看对话列表",
        "command.groupnew_conv": "创建新群聊对话",
        "command.switch_conv": "通过 /ls 前面的序号切换对话",
        "command.rename_conv": "重命名对话",
        "command.del_conv": "删除当前对话",
        "command.persona": "查看或者切换 Persona",
    },
    "en-US": {
        "none_value": "None",
        "no_provider": "No LLM provider found. Please configure one first.",
        "admin.op_usage": "Usage: /op <id> to grant admin; /deop <id> to revoke. Use /sid to get the ID.",
        "admin.op_exists": "This user ID is already in the admin list.",
        "admin.op_done": "Admin granted.",
        "admin.deop_usage": "Usage: /deop <id> to revoke admin. Use /sid to get the ID.",
        "admin.deop_done": "Admin revoked.",
        "admin.deop_missing": "This user ID is not in the admin list.",
        "llm.usage": "Usage: /llm or /llm --inherit",
        "llm.inherit_done": "The LLM switch now follows the profile setting again.",
        "llm.inherit_unsupported": "This AstrBot version does not support session-level config inheritance.",
        "llm.status_on": "enabled",
        "llm.status_off": "disabled",
        "llm.session_toggled": "LLM chat is now {status} for the current session.",
        "llm.toggled": "LLM chat is now {status}.",
        "plugin.loaded_header": "Loaded plugins:\n",
        "plugin.entry": "- `{name}` By {author}: {desc}",
        "plugin.inactive_suffix": " (inactive)",
        "plugin.none_loaded": "No plugins are loaded.",
        "plugin.ls_tip": "\nUse /plugin help <plugin> to view a plugin's help and loaded commands.\nUse /plugin on/off <plugin> to enable or disable a plugin.",
        "plugin.demo_off": "Plugins cannot be disabled in demo mode.",
        "plugin.off_usage": "/plugin off <plugin> disables a plugin.",
        "plugin.manager_unavailable": "Plugin manager is unavailable.",
        "plugin.not_found": "Plugin {name} not found.",
        "plugin.reserved": "Plugin {name} is a reserved AstrBot built-in plugin and cannot be disabled by this command.",
        "plugin.off_failed": "Failed to disable plugin {name}. Check the logs for details.",
        "plugin.off_done": "Plugin {name} has been disabled.",
        "plugin.demo_on": "Plugins cannot be enabled in demo mode.",
        "plugin.on_usage": "/plugin on <plugin> enables a plugin.",
        "plugin.on_failed": "Failed to enable plugin {name}. Check the logs for details.",
        "plugin.on_done": "Plugin {name} has been enabled.",
        "plugin.demo_get": "Plugins cannot be installed in demo mode.",
        "plugin.get_usage": "/plugin get <repo> installs a plugin",
        "plugin.get_failed": "Failed to install the plugin. Check the logs for details.",
        "plugin.get_done": "Plugin installed.",
        "plugin.disabled_suffix": " (disabled)",
        "plugin.help_usage": "/plugin help <plugin> shows plugin information.",
        "plugin.help_not_found": "Plugin not found.",
        "plugin.help_meta": "\n\n✨ Author: {author}\n✨ Version: {version}",
        "plugin.help_commands_header": "\n\n🔧 Commands:\n",
        "plugin.help_tip": "\nTip: Commands need the wake prefix, which is / by default.\n",
        "plugin.help_title": "🧩 Plugin {name} help:\n",
        "plugin.help_readme": "See the plugin repository README for more help.",
        "conv.history_header": "Current conversation history:",
        "conv.no_history": "No history",
        "conv.page": "Page {page} of {total}",
        "conv.history_tip": "*Enter /history 2 to jump to page 2",
        "conv.list_unsupported": "The conversation list is not supported for {runners}.",
        "conv.list_header": "Conversations:\n---\n",
        "conv.new_title": "New conversation",
        "conv.list_empty": "No conversations.\n",
        "conv.list_item": "{index}. {title}({cid})\n  Persona: {persona}\n  Last updated: {updated}\n",
        "conv.list_separator": "---\n",
        "conv.current": "\nCurrent conversation: {title}({cid})",
        "conv.current_none": "\nCurrent conversation: none",
        "conv.current_session_persona": "\nCurrent session persona: {name}",
        "conv.isolation_personal": "\nSession isolation: per user",
        "conv.isolation_group": "\nSession isolation: per group",
        "conv.list_tip": "\n*Enter /ls 2 to jump to page 2",
        "conv.groupnew_usage": "Please enter the group ID. Usage: /groupnew <group ID>.",
        "conv.groupnew_done": "Group {session} has switched to a new conversation: {title}({cid}).",
        "conv.groupnew_cleanup_incomplete": "Cleanup of old DeerFlow threads is incomplete. Run /del in the target group to retry cleanup.",
        "conv.switch_usage": "Please enter the conversation index. /switch <index>. /ls lists conversations and /new creates one",
        "conv.switch_type_error": "Invalid type. Please enter a numeric conversation index.",
        "conv.switch_index_error": "Invalid conversation index. Use /ls to list conversations",
        "conv.switch_done": "Switched to conversation: {title}({cid}).",
        "conv.rename_usage": "Please enter the new conversation name.",
        "conv.no_active": "You are not in a conversation. Use /switch <index> to switch or /new to create one.",
        "conv.rename_done": "Conversation renamed.",
        "conv.del_denied": "This is a group chat without session isolation, and you (ID {sender}) are not an admin, so you cannot delete the current conversation.",
        "conv.del_reset_done": "Conversation reset.",
        "conv.del_cleanup_incomplete": "DeerFlow thread cleanup is incomplete. Run /del to retry.",
        "conv.del_done": "The current conversation has been deleted. You are no longer in a conversation; use /switch <index> to switch to another one or /new to create one.",
        "persona.help": "[Persona]\n\n- List personas: `/persona list`\n- Set persona: `/persona <persona>`\n- Persona details: `/persona view <persona>`\n- Clear persona: `/persona unset`{inherit_line}\n\nDefault persona: {default_persona}\n{current_label}\n\nManage personas in the WebUI under Extension -> Persona\n",
        "persona.inherit_line": "\n- Inherit the default persona: `/persona --inherit`",
        "persona.current_session": "Current session persona: {name}",
        "persona.current_conversation": "Persona of conversation {title}: {name}",
        "persona.conversation_missing": "The current conversation does not exist. Use /new to create one first.",
        "persona.name_custom": "{name} (custom rules)",
        "persona.name_override": "{name} (session override)",
        "persona.list_header": "📂 Personas:\n",
        "persona.list_count": "\n{count} personas in total",
        "persona.list_tip_set": "\n*Use `/persona <persona>` to set a persona",
        "persona.list_tip_view": "*Use `/persona view <persona>` to view details",
        "persona.view_usage": "Please enter a persona name",
        "persona.view_detail": "Details of persona {name}:\n{prompt}\n",
        "persona.view_missing": "Persona {name} does not exist",
        "persona.unset_no_conversation": "There is no conversation, so the persona cannot be cleared.",
        "persona.unset_done": "Persona cleared.",
        "persona.inherit_unsupported": "This AstrBot version does not support session-level persona inheritance.",
        "persona.inherit_done": "The persona now follows the profile default again.",
        "persona.set_no_conversation": "There is no conversation. Start a conversation first or use /new to create one.",
        "persona.set_done": "Persona set. If you switched to a different persona, use /reset to clear the context so the previous persona does not affect the new one.{force_warn}",
        "persona.force_warn": " Note: because of custom rules, the persona you just selected will not take effect.",
        "persona.not_found": "That persona does not exist. Use /persona list to see all personas.",
        "model.switched": "Model switched. Current provider: [{provider}] Current model: [{model}]",
        "model.get_current_failed": "Failed to get the current provider's model list. Check the logs for details.",
        "model.get_list_failed": "Failed to get the model list. Check the logs for details.",
        "model.switch_failed": "Failed to switch the model. Check the logs for details.",
        "model.cross_switch_failed": "Failed to switch provider and set the model. Check the logs for details.",
        "model.name_empty": "Model name cannot be empty.",
        "model.not_found": "Model [{name}] was not found in any configured provider, or every provider failed to return its model list. Check the configuration or network and try again.",
        "model.cross_switched": "Model [{model}] belongs to provider [{provider}]; the provider has been switched and the model set.",
        "model.index_error": "Invalid model index.",
        "model.list_header": "Available models of this provider:",
        "model.current": "\nCurrent model: [{model}]",
        "model.list_tip": "\nTips: Use /model <name or index> to switch models. A model name is looked up across providers and switched automatically.",
        "command.llm": "Enable or disable LLM chat",
        "command.plugin": "Plugin management",
        "command.plugin_ls": "List installed plugins.",
        "command.plugin_off": "Disable a plugin",
        "command.plugin_on": "Enable a plugin",
        "command.plugin_get": "Install a plugin",
        "command.plugin_help": "Show plugin help",
        "command.op": "Grant admin. op <admin_id>",
        "command.deop": "Revoke admin. deop <admin_id>",
        "command.model_ls": "View or switch models",
        "command.his": "View conversation history",
        "command.convs": "List conversations",
        "command.groupnew_conv": "Create a new group conversation",
        "command.switch_conv": "Switch conversation by the index shown by /ls",
        "command.rename_conv": "Rename the conversation",
        "command.del_conv": "Delete the current conversation",
        "command.persona": "View or switch Persona",
    },
}


async def get_locale(context: star.Context, umo: str | None) -> str:
    """Resolve the bot reply language of a session across AstrBot versions.

    AstrBot v4.30+ exposes ``Context.get_locale``. Older versions have no such
    API, so the same ``platform_settings.locale`` key is read from the session
    configuration and validated the way the core does.
    """
    core_get_locale = getattr(context, "get_locale", None)
    if callable(core_get_locale):
        return await core_get_locale(umo)
    locale = (
        context.get_config(umo=umo)
        .get("platform_settings", {})
        .get("locale", DEFAULT_LOCALE)
    )
    return _supported_locale(locale)


def _supported_locale(locale: Any) -> str:
    return locale if isinstance(locale, str) and locale in MESSAGES else DEFAULT_LOCALE


def translate(key: str, locale: str, **params: object) -> str:
    """Format a plugin reply in the session's system language.

    Raises:
        KeyError: The message key or a required interpolation parameter is missing.
    """
    return MESSAGES.get(locale, MESSAGES[DEFAULT_LOCALE])[key].format(**params)


def command_desc(handler_name: str, locale: str, default: str) -> str:
    """Return this plugin's localized description of a command handler.

    Handlers are keyed by their method name, which stays stable when a command
    is renamed. Handlers without a translation keep ``default``.
    """
    key = f"command.{handler_name}"
    if key not in MESSAGES[DEFAULT_LOCALE]:
        return default
    return translate(key, locale)


def metadata_text(metadata: Any, attr: str, locale: str, fallback: str) -> str:
    """Read a localized plugin metadata field from ``StarMetadata.i18n``.

    AstrBot loads ``.astrbot-plugin/i18n/<locale>.json`` into ``i18n`` as
    ``{locale: {...}}``. Older versions without the attribute, a missing
    locale file or a missing field keep ``fallback``.
    """
    i18n = getattr(metadata, "i18n", None)
    if not isinstance(i18n, dict):
        return fallback
    value = i18n.get(locale, {}).get("metadata", {}).get(attr)
    return value.strip() if isinstance(value, str) and value.strip() else fallback
