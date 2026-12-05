import asyncio

from astrbot.api import star
from astrbot.api.event import AstrMessageEvent, MessageEventResult

from ..i18n import get_locale, translate
from ._compat import (
    get_writable_profile_config,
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
        lock = self._toggle_locks.setdefault(umo, asyncio.Lock())
        async with lock:
            if mode.strip() == "--inherit":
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

            cfg = self.context.get_config(umo=umo)
            enable = bool(cfg.get("provider_settings", {}).get("enable", True))
            new_enable = not enable
            status = translate(
                "llm.status_on" if new_enable else "llm.status_off", locale
            )

            if await update_session_overrides(
                umo, {"provider_settings.enable": new_enable}
            ):
                event.set_result(
                    MessageEventResult().message(
                        translate("llm.session_toggled", locale, status=status)
                    ),
                )
                return

            profile_cfg = get_writable_profile_config(self.context, umo)
            profile_cfg.setdefault("provider_settings", {})["enable"] = new_enable
            await save_config_compat(profile_cfg)
            event.set_result(
                MessageEventResult().message(
                    translate("llm.toggled", locale, status=status)
                )
            )
