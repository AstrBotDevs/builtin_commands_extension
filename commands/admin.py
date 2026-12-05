from astrbot.api import star
from astrbot.api.event import AstrMessageEvent, MessageEventResult

from ..i18n import get_locale, translate
from ._compat import get_writable_profile_config, save_config_compat


class AdminCommands:
    def __init__(self, context: star.Context) -> None:
        self.context = context

    async def op(self, event: AstrMessageEvent, admin_id: str = "") -> None:
        """授权管理员。op <admin_id>"""
        umo = event.unified_msg_origin
        locale = await get_locale(self.context, umo)
        admin_id = str(admin_id).strip()
        if not admin_id:
            event.set_result(
                MessageEventResult().message(
                    translate("admin.op_usage", locale),
                ),
            )
            return
        cfg = get_writable_profile_config(self.context, umo)
        admins = cfg.get("admins_id")
        if not isinstance(admins, list):
            admins = []
            cfg["admins_id"] = admins
        if admin_id in admins:
            event.set_result(
                MessageEventResult().message(translate("admin.op_exists", locale))
            )
            return
        admins.append(admin_id)
        await save_config_compat(cfg)
        event.set_result(
            MessageEventResult().message(translate("admin.op_done", locale))
        )

    async def deop(self, event: AstrMessageEvent, admin_id: str = "") -> None:
        """取消授权管理员。deop <admin_id>"""
        umo = event.unified_msg_origin
        locale = await get_locale(self.context, umo)
        admin_id = str(admin_id).strip()
        if not admin_id:
            event.set_result(
                MessageEventResult().message(
                    translate("admin.deop_usage", locale),
                ),
            )
            return
        cfg = get_writable_profile_config(self.context, umo)
        admins = cfg.get("admins_id")
        if not isinstance(admins, list):
            admins = []
        try:
            admins.remove(admin_id)
            await save_config_compat(cfg)
            event.set_result(
                MessageEventResult().message(translate("admin.deop_done", locale))
            )
        except ValueError:
            event.set_result(
                MessageEventResult().message(translate("admin.deop_missing", locale)),
            )
