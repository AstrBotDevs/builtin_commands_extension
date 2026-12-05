from collections.abc import Mapping
from typing import Any
from astrbot.api import star
from astrbot.api.event import AstrMessageEvent, MessageEventResult

from ..i18n import get_locale, translate
from ._compat import (
    get_profile_default_persona_name,
    get_session_overrides,
    has_session_overrides,
    lookup_persona_v3,
    resolve_selected_persona_compat,
    update_conversation_persona_compat,
)


class PersonaCommands:
    def __init__(self, context: star.Context) -> None:
        self.context = context

    @staticmethod
    def _persona_id(persona: Any) -> str | None:
        if isinstance(persona, Mapping):
            value = persona.get("name", persona.get("persona_id"))
        else:
            value = getattr(persona, "persona_id", None)
        return str(value) if value is not None else None

    @classmethod
    def _persona_folder_id(
        cls,
        persona: Any,
        legacy_folder_ids: Mapping[str, str | None],
    ) -> str | None:
        if isinstance(persona, Mapping):
            if "folder_id" in persona:
                return persona["folder_id"]
            persona_id = cls._persona_id(persona)
            return legacy_folder_ids.get(persona_id) if persona_id else None
        return getattr(persona, "folder_id", None)

    def _build_tree_output(
        self,
        folder_tree: list[dict],
        all_personas: list[Any],
        legacy_folder_ids: Mapping[str, str | None] | None = None,
        depth: int = 0,
    ) -> list[str]:
        """递归构建树状输出，使用短线条表示层级"""
        lines: list[str] = []
        folder_ids = legacy_folder_ids or {}
        prefix = "│ " * depth

        for folder in folder_tree:
            lines.append(f"{prefix}├ 📁 {folder['name']}/")
            folder_personas = [
                persona
                for persona in all_personas
                if self._persona_folder_id(persona, folder_ids) == folder["folder_id"]
            ]
            child_prefix = "│ " * (depth + 1)
            for persona in folder_personas:
                persona_id = self._persona_id(persona)
                if persona_id is not None:
                    lines.append(f"{child_prefix}├ 👤 {persona_id}")

            children = folder.get("children", [])
            if children:
                lines.extend(
                    self._build_tree_output(
                        children,
                        all_personas,
                        folder_ids,
                        depth + 1,
                    )
                )

        return lines

    @staticmethod
    def _extract_raw_args(message: AstrMessageEvent, args: str | None) -> str:
        if args is not None:
            return args.strip()
        parts = message.message_str.strip().split(maxsplit=1)
        return parts[1].strip() if len(parts) > 1 else ""

    async def persona(
        self,
        message: AstrMessageEvent,
        args: str | None = None,
    ) -> None:
        raw_args = self._extract_raw_args(message, args)
        umo = message.unified_msg_origin
        locale = await get_locale(self.context, umo)

        curr_persona_name = translate("none_value", locale)
        cid = await self.context.conversation_manager.get_curr_conversation_id(umo)
        default_persona_name = await get_profile_default_persona_name(
            self.context,
            umo=umo,
        )
        # _compat.get_profile_default_persona_name returns this sentinel when no
        # default persona is configured.
        if default_persona_name == "无":
            default_persona_name = translate("none_value", locale)
        force_applied_persona_id = None
        provider_settings = self.context.get_config(umo=umo).get(
            "provider_settings",
            {},
        )
        platform_name = message.get_platform_name()
        session_override_supported = has_session_overrides()

        curr_cid_title = translate("none_value", locale)
        conv_persona_id: str | None = None
        if cid:
            conv = await self.context.conversation_manager.get_conversation(
                unified_msg_origin=umo,
                conversation_id=cid,
                create_if_not_exists=True,
            )
            if conv is None:
                if not session_override_supported:
                    message.set_result(
                        MessageEventResult().message(
                            translate("persona.conversation_missing", locale),
                        ),
                    )
                    return
                cid = None
            else:
                conv_persona_id = conv.persona_id
                curr_cid_title = (
                    conv.title if conv.title else translate("conv.new_title", locale)
                )
                curr_cid_title += f"({cid[:4]})"

        if cid or session_override_supported:
            (
                persona_id,
                _,
                force_applied_persona_id,
                _,
                is_session_override_model,
            ) = await resolve_selected_persona_compat(
                self.context,
                umo=umo,
                conversation_persona_id=conv_persona_id,
                platform_name=platform_name,
                provider_settings=provider_settings,
            )

            if persona_id == "[%None]":
                curr_persona_name = translate("none_value", locale)
            elif persona_id:
                curr_persona_name = persona_id

            if force_applied_persona_id:
                curr_persona_name = translate(
                    "persona.name_custom", locale, name=curr_persona_name
                )
            elif is_session_override_model:
                overrides = await get_session_overrides(umo)
                if (
                    "agent.config.persona.persona_id" in overrides
                    or "agent.config.persona_id" in overrides
                ):
                    curr_persona_name = translate(
                        "persona.name_override", locale, name=curr_persona_name
                    )
        else:
            is_session_override_model = False

        if not raw_args:
            inherit_line = (
                translate("persona.inherit_line", locale)
                if session_override_supported
                else ""
            )
            current_label = (
                translate("persona.current_session", locale, name=curr_persona_name)
                if is_session_override_model
                else translate(
                    "persona.current_conversation",
                    locale,
                    title=curr_cid_title,
                    name=curr_persona_name,
                )
            )
            message.set_result(
                MessageEventResult()
                .message(
                    translate(
                        "persona.help",
                        locale,
                        inherit_line=inherit_line,
                        default_persona=default_persona_name,
                        current_label=current_label,
                    ),
                )
                .use_t2i(False),
            )
            return

        subcmd, _, rest = raw_args.partition(" ")
        rest = rest.strip()

        if raw_args == "list":
            persona_manager = self.context.persona_manager
            folder_tree = await persona_manager.get_folder_tree()
            legacy_personas = list(getattr(persona_manager, "personas", []) or [])
            personas_v3 = getattr(persona_manager, "personas_v3", None)
            if isinstance(personas_v3, list) and personas_v3:
                all_personas = list(personas_v3)
                legacy_folder_ids = {
                    persona_id: getattr(persona, "folder_id", None)
                    for persona in legacy_personas
                    if (persona_id := self._persona_id(persona)) is not None
                }
            else:
                all_personas = legacy_personas
                legacy_folder_ids = {}

            lines = [translate("persona.list_header", locale)]

            tree_lines = self._build_tree_output(
                folder_tree,
                all_personas,
                legacy_folder_ids,
            )
            lines.extend(tree_lines)

            root_personas = [
                persona
                for persona in all_personas
                if self._persona_folder_id(persona, legacy_folder_ids) is None
            ]
            if root_personas:
                if tree_lines:
                    lines.append("")
                for persona in root_personas:
                    persona_id = self._persona_id(persona)
                    if persona_id is not None:
                        lines.append(f"👤 {persona_id}")

            total_count = len(all_personas)
            lines.append(translate("persona.list_count", locale, count=total_count))
            lines.append(translate("persona.list_tip_set", locale))
            lines.append(translate("persona.list_tip_view", locale))
            msg = "\n".join(lines)
            message.set_result(MessageEventResult().message(msg).use_t2i(False))
        elif subcmd == "view":
            if not rest:
                message.set_result(
                    MessageEventResult().message(
                        translate("persona.view_usage", locale)
                    )
                )
                return
            persona = lookup_persona_v3(self.context, rest)
            if persona:
                msg = translate(
                    "persona.view_detail", locale, name=rest, prompt=persona["prompt"]
                )
            else:
                msg = translate("persona.view_missing", locale, name=rest)
            message.set_result(MessageEventResult().message(msg))
        elif raw_args == "unset":
            if not cid and not session_override_supported:
                message.set_result(
                    MessageEventResult().message(
                        translate("persona.unset_no_conversation", locale)
                    ),
                )
                return
            await update_conversation_persona_compat(
                self.context,
                umo,
                "[%None]",
                conversation_id=cid,
            )
            message.set_result(
                MessageEventResult().message(translate("persona.unset_done", locale))
            )
        elif raw_args == "--inherit":
            if not session_override_supported:
                message.set_result(
                    MessageEventResult().message(
                        translate("persona.inherit_unsupported", locale)
                    ),
                )
                return
            await update_conversation_persona_compat(
                self.context,
                umo,
                None,
                conversation_id=cid,
            )
            message.set_result(
                MessageEventResult().message(translate("persona.inherit_done", locale)),
            )
        else:
            ps = raw_args
            if not cid and not session_override_supported:
                message.set_result(
                    MessageEventResult().message(
                        translate("persona.set_no_conversation", locale),
                    ),
                )
                return
            if lookup_persona_v3(self.context, ps):
                await update_conversation_persona_compat(
                    self.context,
                    umo,
                    ps,
                    conversation_id=cid,
                )
                force_warn_msg = ""
                if force_applied_persona_id:
                    force_warn_msg = translate("persona.force_warn", locale)

                message.set_result(
                    MessageEventResult().message(
                        translate(
                            "persona.set_done", locale, force_warn=force_warn_msg
                        ),
                    ),
                )
            else:
                message.set_result(
                    MessageEventResult().message(
                        translate("persona.not_found", locale),
                    ),
                )
