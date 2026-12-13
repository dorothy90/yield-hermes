"""Invariants for the env -> GatewayConfig bridge that platform plugins declare on their
``PlatformEntry`` (``env_overrides`` / ``env_enable_credentials``, applied by
``gateway.config_env._apply_env_overrides``)."""

from gateway.config import Platform
from gateway.platform_registry import platform_registry

# Core-only platforms keep their env rows in gateway/config_env.py.
_CORE_ONLY = {"local", "api_server", "webhook", "msgraph_webhook", "relay"}
# Messenger adapters whose bundled plugins were removed from this tree (static members stay in the enum).
_REMOVED_PLUGIN_PLATFORMS = frozenset({
    "bluebubbles", "dingtalk", "discord", "email", "feishu", "matrix", "mattermost", "qqbot", "signal",
    "slack", "sms", "telegram", "wecom", "wecom_callback", "weixin", "whatsapp", "whatsapp_cloud", "yuanbao",
})


def _entries():
    from hermes_cli.plugins import discover_plugins
    discover_plugins()
    return platform_registry.all_entries()


def test_every_static_plugin_platform_declares_its_env_bridge():
    """A static ``Platform`` member served by a bundled plugin must carry its env rows: without them
    its env-only setup (``TELEGRAM_BOT_TOKEN`` in .env) would silently stop enabling the platform."""
    _entries()
    missing = []
    for member in Platform:
        if member.value in _CORE_ONLY or member.value in _REMOVED_PLUGIN_PLATFORMS:
            continue
        entry = platform_registry.get(member.value)
        if entry is None or not entry.env_overrides or not entry.env_enable_credentials:
            missing.append(member.value)
    assert missing == []


