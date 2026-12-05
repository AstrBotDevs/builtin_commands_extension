from astrbot.api import star
from astrbot.api.event import AstrMessageEvent, MessageEventResult
from astrbot.core import DEMO_MODE, logger
from astrbot.core.star.filter.command import CommandFilter
from astrbot.core.star.filter.command_group import CommandGroupFilter
from astrbot.core.star.star_handler import StarHandlerMetadata, star_handlers_registry
from astrbot.core.star.star_manager import PluginManager
from astrbot.core.utils.error_redaction import safe_error

from ..i18n import command_desc, get_locale, metadata_text, translate

try:
    from astrbot.core.star import command_management as _command_management
except ImportError:
    _command_management = None


class PluginCommands:
    def __init__(self, context: star.Context, module_path: str) -> None:
        self.context = context
        self.module_path = module_path

    async def plugin_ls(self, event: AstrMessageEvent) -> None:
        """获取已经安装的插件列表。"""
        locale = await get_locale(self.context, event.unified_msg_origin)
        parts = [translate("plugin.loaded_header", locale)]
        for plugin in self.context.get_all_stars():
            # A plugin's own i18n file wins over its static metadata fields.
            name = metadata_text(plugin, "display_name", locale, plugin.name)
            desc = metadata_text(plugin, "desc", locale, plugin.desc)
            desc = metadata_text(plugin, "short_desc", locale, desc)
            line = translate(
                "plugin.entry",
                locale,
                name=name,
                author=plugin.author,
                desc=desc,
            )
            if not plugin.activated:
                line += translate("plugin.inactive_suffix", locale)
            parts.append(line + "\n")

        if len(parts) == 1:
            plugin_list_info = translate("plugin.none_loaded", locale)
        else:
            plugin_list_info = "".join(parts)

        plugin_list_info += translate("plugin.ls_tip", locale)
        event.set_result(
            MessageEventResult().message(f"{plugin_list_info}").use_t2i(False),
        )

    async def plugin_off(self, event: AstrMessageEvent, plugin_name: str = "") -> None:
        """禁用插件"""
        locale = await get_locale(self.context, event.unified_msg_origin)
        if DEMO_MODE:
            event.set_result(
                MessageEventResult().message(translate("plugin.demo_off", locale))
            )
            return
        plugin_name = plugin_name.strip()
        if not plugin_name:
            event.set_result(
                MessageEventResult().message(translate("plugin.off_usage", locale)),
            )
            return
        star_mgr = self.context._star_manager
        if not star_mgr:
            event.set_result(
                MessageEventResult().message(
                    translate("plugin.manager_unavailable", locale)
                )
            )
            return
        plugin = self.context.get_registered_star(plugin_name)
        if plugin is None:
            event.set_result(
                MessageEventResult().message(
                    translate("plugin.not_found", locale, name=plugin_name)
                )
            )
            return
        if getattr(plugin, "reserved", False):
            event.set_result(
                MessageEventResult().message(
                    translate("plugin.reserved", locale, name=plugin_name),
                ),
            )
            return
        try:
            await star_mgr.turn_off_plugin(plugin_name)
            event.set_result(
                MessageEventResult().message(
                    translate("plugin.off_done", locale, name=plugin_name)
                )
            )
        except Exception as e:
            logger.error(
                "禁用插件 %s 失败: %s",
                plugin_name,
                safe_error("", e),
            )
            event.set_result(
                MessageEventResult().message(
                    safe_error(
                        translate("plugin.off_failed_prefix", locale, name=plugin_name),
                        e,
                    )
                ),
            )

    async def plugin_on(self, event: AstrMessageEvent, plugin_name: str = "") -> None:
        """启用插件"""
        locale = await get_locale(self.context, event.unified_msg_origin)
        if DEMO_MODE:
            event.set_result(
                MessageEventResult().message(translate("plugin.demo_on", locale))
            )
            return
        plugin_name = plugin_name.strip()
        if not plugin_name:
            event.set_result(
                MessageEventResult().message(translate("plugin.on_usage", locale)),
            )
            return
        star_mgr = self.context._star_manager
        if not star_mgr:
            event.set_result(
                MessageEventResult().message(
                    translate("plugin.manager_unavailable", locale)
                )
            )
            return
        plugin = self.context.get_registered_star(plugin_name)
        if plugin is None:
            event.set_result(
                MessageEventResult().message(
                    translate("plugin.not_found", locale, name=plugin_name)
                )
            )
            return
        try:
            await star_mgr.turn_on_plugin(plugin_name)
            event.set_result(
                MessageEventResult().message(
                    translate("plugin.on_done", locale, name=plugin_name)
                )
            )
        except Exception as e:
            logger.error(
                "启用插件 %s 失败: %s",
                plugin_name,
                safe_error("", e),
            )
            event.set_result(
                MessageEventResult().message(
                    safe_error(
                        translate("plugin.on_failed_prefix", locale, name=plugin_name),
                        e,
                    )
                ),
            )

    async def plugin_get(self, event: AstrMessageEvent, plugin_repo: str = "") -> None:
        """安装插件"""
        locale = await get_locale(self.context, event.unified_msg_origin)
        if DEMO_MODE:
            event.set_result(
                MessageEventResult().message(translate("plugin.demo_get", locale))
            )
            return
        plugin_repo = plugin_repo.strip()
        if not plugin_repo:
            event.set_result(
                MessageEventResult().message(translate("plugin.get_usage", locale)),
            )
            return
        logger.info(f"准备从 {plugin_repo} 安装插件。")
        if self.context._star_manager:
            star_mgr: PluginManager = self.context._star_manager
            try:
                await star_mgr.install_plugin(plugin_repo)
                event.set_result(
                    MessageEventResult().message(translate("plugin.get_done", locale))
                )
            except Exception as e:
                logger.error("安装插件失败: %s", safe_error("", e))
                event.set_result(
                    MessageEventResult().message(
                        safe_error(translate("plugin.get_failed_prefix", locale), e)
                    ),
                )
        else:
            event.set_result(
                MessageEventResult().message(
                    translate("plugin.manager_unavailable", locale)
                )
            )

    def _command_description(
        self, module_path: str, handler_name: str, default: str, locale: str
    ) -> str:
        """Localize a handler description for this plugin's own handlers only."""
        if module_path != self.module_path:
            return default
        return command_desc(handler_name, locale, default)

    async def _build_command_lines_from_management(
        self, module_path: str, locale: str
    ) -> list[str] | None:
        if _command_management is None or not hasattr(
            _command_management, "list_commands"
        ):
            return None
        try:
            commands = await _command_management.list_commands()
        except Exception:
            return None

        lines: list[str] = []

        def walk(items: list[dict], indent: int = 0) -> None:
            for item in items:
                if item.get("module_path") != module_path:
                    continue
                if indent == 0 and (
                    item.get("type") == "sub_command" or item.get("parent_signature")
                ):
                    continue
                effective = (
                    item.get("effective_command")
                    or item.get("original_command")
                    or item.get("handler_name")
                )
                if not effective:
                    continue
                prefix = "  " * indent
                line = f"{prefix}- {effective}"
                if item.get("enabled") is False:
                    line += translate("plugin.disabled_suffix", locale)
                description = self._command_description(
                    module_path,
                    item.get("handler_name"),
                    item.get("description"),
                    locale,
                )
                if description:
                    line += f": {description}"
                lines.append(line + "\n")
                sub_commands = item.get("sub_commands") or []
                if sub_commands:
                    walk(sub_commands, indent + 1)

        walk(commands)
        return lines

    def _build_command_lines_from_registry(
        self, module_path: str, locale: str
    ) -> list[str]:
        lines: list[str] = []
        for handler in star_handlers_registry:
            assert isinstance(handler, StarHandlerMetadata)
            if handler.handler_module_path != module_path:
                continue
            desc = self._command_description(
                module_path, handler.handler_name, handler.desc, locale
            )
            for filter_ in handler.event_filters:
                if isinstance(filter_, CommandFilter):
                    complete_names = (
                        filter_.get_complete_command_names()
                        if hasattr(filter_, "get_complete_command_names")
                        else []
                    )
                    cmd_name = (
                        complete_names[0] if complete_names else filter_.command_name
                    )
                    line = f"- {cmd_name}"
                    if desc:
                        line += f": {desc}"
                    lines.append(line + "\n")
                    break
                if isinstance(filter_, CommandGroupFilter):
                    line = f"- {filter_.group_name}"
                    if desc:
                        line += f": {desc}"
                    lines.append(line + "\n")
                    break
        return lines

    async def plugin_help(self, event: AstrMessageEvent, plugin_name: str = "") -> None:
        """获取插件帮助"""
        locale = await get_locale(self.context, event.unified_msg_origin)
        plugin_name = plugin_name.strip()
        if not plugin_name:
            event.set_result(
                MessageEventResult().message(translate("plugin.help_usage", locale)),
            )
            return
        plugin = self.context.get_registered_star(plugin_name)
        if plugin is None:
            event.set_result(
                MessageEventResult().message(translate("plugin.help_not_found", locale))
            )
            return
        help_msg = translate(
            "plugin.help_meta", locale, author=plugin.author, version=plugin.version
        )

        command_lines = await self._build_command_lines_from_management(
            plugin.module_path,
            locale,
        )
        if command_lines is None:
            command_lines = self._build_command_lines_from_registry(
                plugin.module_path, locale
            )

        if command_lines:
            help_msg += translate("plugin.help_commands_header", locale)
            help_msg += "".join(command_lines)
            help_msg += translate("plugin.help_tip", locale)
        else:
            help_msg += "\n\n"

        ret = translate("plugin.help_title", locale, name=plugin_name) + help_msg
        ret += translate("plugin.help_readme", locale)
        event.set_result(MessageEventResult().message(ret).use_t2i(False))
