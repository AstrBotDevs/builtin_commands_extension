import asyncio

from astrbot.api import star
from astrbot.api.event import AstrMessageEvent, MessageEventResult

from ..i18n import get_locale, translate
from ._compat import (
    get_session_overrides,
    get_writable_profile_config,
    has_session_overrides,
    save_config_compat,
    update_session_overrides,
)


class LLMCommands:
    def __init__(self, context: star.Context) -> None:
        self.context = context
        self._toggle_locks: dict[str, asyncio.Lock] = {}

    async def llm(self, event: AstrMessageEvent, mode: str = "") -> None:
        """开启/关闭 LLM"""
        umo = event.unified_msg_origin
        locale = await get_locale(self.context, umo)
        mode = mode.strip()
        if mode not in ("", "--inherit"):
            event.set_result(
                MessageEventResult().message(translate("llm.usage", locale))
            )
            return

        lock = self._toggle_locks.setdefault(umo, asyncio.Lock())
        async with lock:
            if mode == "--inherit":
                if await update_session_overrides(
                    umo, {"provider_settings.enable": None}
                ):
                    event.set_result(
                        MessageEventResult().message(
                            translate("llm.inherit_done", locale)
                        ),
                    )
                else:
                    event.set_result(
                        MessageEventResult().message(
                            translate("llm.inherit_unsupported", locale)
                        ),
                    )
                return

            if umo and has_session_overrides():
                overrides = await get_session_overrides(umo)
                enable = overrides.get("provider_settings.enable")
                if enable is None:
                    profile_cfg = get_writable_profile_config(self.context, umo)
                    settings = profile_cfg.get("provider_settings", {})
                    enable = settings.get("enable", True)
                new_enable = not enable
                await update_session_overrides(
                    umo, {"provider_settings.enable": new_enable}
                )
                reply_key = "llm.session_toggled"
            else:
                profile_cfg = get_writable_profile_config(self.context, umo)
                settings = profile_cfg.setdefault("provider_settings", {})
                new_enable = not settings.get("enable", True)
                settings["enable"] = new_enable
                await save_config_compat(profile_cfg)
                reply_key = "llm.toggled"

            status = translate(
                "llm.status_on" if new_enable else "llm.status_off", locale
            )
            event.set_result(
                MessageEventResult().message(
                    translate(reply_key, locale, status=status)
                )
            )
