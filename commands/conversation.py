import datetime

from astrbot.api import star
from astrbot.api.event import AstrMessageEvent, MessageEventResult
from astrbot.core.platform.astr_message_event import MessageSession
from astrbot.core.platform.message_type import MessageType
from astrbot.core.utils.active_event_registry import active_event_registry

from ..i18n import get_locale, translate
from ._compat import (
    THIRD_PARTY_AGENT_RUNNER_KEY,
    THIRD_PARTY_AGENT_RUNNER_STR,
    clear_third_party_agent_runner_state,
    get_agent_runtime,
    get_using_provider_compat,
    is_event_admin,
    is_unique_session_enabled,
    mark_clean_group_context,
    resolve_selected_persona_compat,
    update_conversation_title_compat,
    uses_session_override_persona,
)


def _format_persona_name(
    persona_id: str | None,
    force_applied_persona_id: str | None,
    locale: str,
) -> str:
    if persona_id == "[%None]" or not persona_id:
        persona_name = translate("none_value", locale)
    else:
        persona_name = persona_id

    if force_applied_persona_id:
        persona_name = translate("persona.name_custom", locale, name=persona_name)
    return persona_name


class ConversationCommands:
    def __init__(self, context: star.Context) -> None:
        self.context = context

    async def _get_current_persona_id(self, session_id):
        curr = await self.context.conversation_manager.get_curr_conversation_id(
            session_id,
        )
        if not curr:
            return None
        conv = await self.context.conversation_manager.get_conversation(
            session_id,
            curr,
        )
        if not conv:
            return None
        return conv.persona_id

    async def _resolve_session_persona_name(
        self,
        umo: str,
        platform_name: str,
        provider_settings: dict,
        locale: str,
    ) -> str | None:
        if not uses_session_override_persona(self.context):
            return None
        (
            session_persona_id,
            _,
            _,
            _,
            _,
        ) = await resolve_selected_persona_compat(
            self.context,
            umo=umo,
            conversation_persona_id=None,
            platform_name=platform_name,
            provider_settings=provider_settings,
        )
        return _format_persona_name(session_persona_id, None, locale)

    async def his(self, message: AstrMessageEvent, page: int = 1) -> None:
        """查看对话记录"""
        locale = await get_locale(self.context, message.unified_msg_origin)
        if not await get_using_provider_compat(
            self.context, message.unified_msg_origin
        ):
            message.set_result(
                MessageEventResult().message(translate("no_provider", locale)),
            )
            return

        size_per_page = 6
        page = max(1, page)

        conv_mgr = self.context.conversation_manager
        umo = message.unified_msg_origin
        session_curr_cid = await conv_mgr.get_curr_conversation_id(umo)

        if not session_curr_cid:
            session_curr_cid = await conv_mgr.new_conversation(
                umo,
                message.get_platform_id(),
            )

        while True:
            contexts, total_pages = await conv_mgr.get_human_readable_context(
                umo, session_curr_cid, page, size_per_page
            )
            if total_pages == 0:
                text = translate("conv.no_history", locale)
                message.set_result(MessageEventResult().message(text).use_t2i(False))
                return
            if page <= total_pages:
                break
            page = total_pages

        parts = []
        for context in contexts:
            if len(context) > 150:
                context = context[:150] + "..."
            parts.append(f"{context}\n")

        history = "".join(parts)
        ret = (
            translate("conv.history_header", locale)
            + f"{history}\n\n"
            + translate("conv.page", locale, page=page, total=total_pages)
        )
        if total_pages > 1:
            ret += "\n" + translate("conv.history_tip", locale)

        message.set_result(MessageEventResult().message(ret).use_t2i(False))

    async def convs(self, message: AstrMessageEvent, page: int = 1) -> None:
        """查看对话列表"""
        umo = message.unified_msg_origin
        locale = await get_locale(self.context, umo)
        cfg = self.context.get_config(umo=umo)
        agent_runner_type = get_agent_runtime(cfg)
        if agent_runner_type in THIRD_PARTY_AGENT_RUNNER_KEY:
            message.set_result(
                MessageEventResult().message(
                    translate(
                        "conv.list_unsupported",
                        locale,
                        runners=THIRD_PARTY_AGENT_RUNNER_STR,
                    ),
                ),
            )
            return

        size_per_page = 6
        conversations_all = await self.context.conversation_manager.get_conversations(
            umo,
        )
        total_pages = (len(conversations_all) + size_per_page - 1) // size_per_page
        page = max(1, min(page, total_pages)) if total_pages > 0 else 1
        start_idx = (page - 1) * size_per_page
        end_idx = start_idx + size_per_page
        conversations_paged = conversations_all[start_idx:end_idx]

        parts = [translate("conv.list_header", locale)]
        global_index = start_idx + 1

        _titles = {}
        for conv in conversations_all:
            title = conv.title if conv.title else translate("conv.new_title", locale)
            _titles[conv.cid] = title

        provider_settings = cfg.get("provider_settings", {})
        platform_name = message.get_platform_name()
        session_persona_name = await self._resolve_session_persona_name(
            umo=umo,
            platform_name=platform_name,
            provider_settings=provider_settings,
            locale=locale,
        )

        if not conversations_paged:
            parts.append(translate("conv.list_empty", locale))
        else:
            for conv in conversations_paged:
                if session_persona_name is not None:
                    persona_name = session_persona_name
                else:
                    (
                        persona_id,
                        _,
                        force_applied_persona_id,
                        _,
                        _,
                    ) = await resolve_selected_persona_compat(
                        self.context,
                        umo=umo,
                        conversation_persona_id=conv.persona_id,
                        platform_name=platform_name,
                        provider_settings=provider_settings,
                    )
                    persona_name = _format_persona_name(
                        persona_id,
                        force_applied_persona_id,
                        locale,
                    )

                title = _titles.get(conv.cid, translate("conv.new_title", locale))
                updated_at = datetime.datetime.fromtimestamp(conv.updated_at).strftime(
                    "%m-%d %H:%M"
                )
                parts.append(
                    translate(
                        "conv.list_item",
                        locale,
                        index=global_index,
                        title=title,
                        cid=conv.cid[:4],
                        persona=persona_name,
                        updated=updated_at,
                    )
                )
                global_index += 1

        parts.append(translate("conv.list_separator", locale))
        ret = "".join(parts)
        curr_cid = await self.context.conversation_manager.get_curr_conversation_id(umo)
        if curr_cid:
            title = _titles.get(curr_cid, translate("conv.new_title", locale))
            ret += translate("conv.current", locale, title=title, cid=curr_cid[:4])
        else:
            ret += translate("conv.current_none", locale)

        if session_persona_name is not None:
            ret += translate(
                "conv.current_session_persona",
                locale,
                name=session_persona_name,
            )

        if is_unique_session_enabled(self.context, message):
            ret += translate("conv.isolation_personal", locale)
        else:
            ret += translate("conv.isolation_group", locale)

        if total_pages > 0:
            ret += "\n" + translate("conv.page", locale, page=page, total=total_pages)
        if total_pages > 1:
            ret += translate("conv.list_tip", locale)

        message.set_result(MessageEventResult().message(ret).use_t2i(False))

    async def groupnew_conv(self, message: AstrMessageEvent, sid: str = "") -> None:
        """创建新群聊对话"""
        locale = await get_locale(self.context, message.unified_msg_origin)
        sid = sid.strip()
        if not sid:
            message.set_result(
                MessageEventResult().message(translate("conv.groupnew_usage", locale)),
            )
            return

        session = str(
            MessageSession(
                platform_name=message.platform_meta.id,
                message_type=MessageType("GroupMessage"),
                session_id=sid,
            ),
        )

        session_cfg = self.context.get_config(umo=session)
        agent_runner_type = get_agent_runtime(session_cfg)
        active_event_registry.stop_all(session, exclude=message)

        cpersona = await self._get_current_persona_id(session)
        cid = await self.context.conversation_manager.new_conversation(
            session,
            message.get_platform_id(),
            persona_id=cpersona,
        )
        cleanup_complete = True
        if agent_runner_type in THIRD_PARTY_AGENT_RUNNER_KEY:
            cleanup_complete = await clear_third_party_agent_runner_state(
                self.context,
                session,
                agent_runner_type,
            )
        if session == message.unified_msg_origin:
            mark_clean_group_context(message)

        reply = translate(
            "conv.groupnew_done",
            locale,
            session=session,
            title=translate("conv.new_title", locale),
            cid=cid[:4] if cleanup_complete else cid,
        )
        if not cleanup_complete:
            reply += "\n" + translate("conv.groupnew_cleanup_incomplete", locale)
        message.set_result(MessageEventResult().message(reply))

    async def switch_conv(
        self,
        message: AstrMessageEvent,
        index: int | None = None,
    ) -> None:
        """通过 /ls 前面的序号切换对话"""
        locale = await get_locale(self.context, message.unified_msg_origin)
        if index is None:
            message.set_result(
                MessageEventResult().message(translate("conv.switch_usage", locale)),
            )
            return

        if isinstance(index, bool) or not isinstance(index, int):
            message.set_result(
                MessageEventResult().message(
                    translate("conv.switch_type_error", locale)
                ),
            )
            return

        conversations = await self.context.conversation_manager.get_conversations(
            message.unified_msg_origin,
        )
        if index > len(conversations) or index < 1:
            message.set_result(
                MessageEventResult().message(
                    translate("conv.switch_index_error", locale)
                ),
            )
        else:
            conversation = conversations[index - 1]
            title = conversation.title or translate("conv.new_title", locale)
            active_event_registry.stop_all(message.unified_msg_origin, exclude=message)
            await self.context.conversation_manager.switch_conversation(
                message.unified_msg_origin,
                conversation.cid,
            )
            message.set_result(
                MessageEventResult().message(
                    translate(
                        "conv.switch_done",
                        locale,
                        title=title,
                        cid=conversation.cid[:4],
                    )
                ),
            )

    async def rename_conv(self, message: AstrMessageEvent, new_name: str = "") -> None:
        """重命名对话"""
        locale = await get_locale(self.context, message.unified_msg_origin)
        new_name = new_name.strip()
        if not new_name:
            message.set_result(
                MessageEventResult().message(translate("conv.rename_usage", locale))
            )
            return
        updated = await update_conversation_title_compat(
            self.context,
            message.unified_msg_origin,
            new_name,
        )
        if not updated:
            message.set_result(
                MessageEventResult().message(
                    translate("conv.no_active", locale),
                ),
            )
            return
        message.set_result(
            MessageEventResult().message(translate("conv.rename_done", locale))
        )

    async def del_conv(self, message: AstrMessageEvent) -> None:
        """删除当前对话"""
        umo = message.unified_msg_origin
        locale = await get_locale(self.context, umo)
        is_isolated = is_unique_session_enabled(self.context, message)
        if message.get_group_id() and not is_isolated and not is_event_admin(message):
            # 群聊，没开独立会话（或平台不支持隔离），且发送人不是管理员
            message.set_result(
                MessageEventResult().message(
                    translate(
                        "conv.del_denied", locale, sender=message.get_sender_id()
                    ),
                ),
            )
            return

        cfg = self.context.get_config(umo=umo)
        agent_runner_type = get_agent_runtime(cfg)
        if agent_runner_type in THIRD_PARTY_AGENT_RUNNER_KEY:
            active_event_registry.stop_all(umo, exclude=message)
            if not await clear_third_party_agent_runner_state(
                self.context,
                umo,
                agent_runner_type,
            ):
                message.set_result(
                    MessageEventResult().message(
                        translate("conv.del_cleanup_incomplete", locale)
                    )
                )
                return
            mark_clean_group_context(message)
            message.set_result(
                MessageEventResult().message(translate("conv.del_reset_done", locale))
            )
            return

        session_curr_cid = (
            await self.context.conversation_manager.get_curr_conversation_id(umo)
        )

        if not session_curr_cid:
            message.set_result(
                MessageEventResult().message(
                    translate("conv.no_active", locale),
                ),
            )
            return

        active_event_registry.stop_all(umo, exclude=message)

        await self.context.conversation_manager.delete_conversation(
            umo,
            session_curr_cid,
        )

        ret = translate("conv.del_done", locale)
        mark_clean_group_context(message)
        message.set_result(MessageEventResult().message(ret))
