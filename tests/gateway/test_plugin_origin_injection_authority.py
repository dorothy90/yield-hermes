"""``inject_message(origin=...)`` under the session authority answers ``False`` up front for a chat
the FIFO cannot admit it into (no human message admitted there yet), instead of ``True`` for a
message the dispatch then drops (PLG-6). Real GatewayRunner, DiscordAdapter and SessionAuthority.
"""
import asyncio

import hermes_yaml as yaml

from hermes_cli.plugins import PluginContext, PluginManager, PluginManifest

PLUGIN = "desk"


def _context(home) -> tuple[PluginContext, PluginManager]:
    (home / "config.yaml").write_text(yaml.safe_dump({
        "plugins": {"entries": {PLUGIN: {"allow_gateway_injection": True}}},
    }), encoding="utf-8")
    manager = PluginManager(scope_key=str(home))
    return PluginContext(PluginManifest(name=PLUGIN, key=PLUGIN, source="user"), manager), manager


def _publish(runner, manager) -> None:
    runner._gateway_loop = asyncio.get_running_loop()
    runner._running = True
    manager.set_gateway_message_injector(runner, runner._schedule_plugin_message_injection)


def _plugin_rows(authority, session_id, text):
    from hermes_state_runtime import list_session_admissions
    return [row for row in list_session_admissions(authority.db, session_id=session_id, pending_only=False)
            if row["payload"].get("text") == text]


