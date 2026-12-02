"""Show what the original Hermes loader does with the Yield plugin in $HERMES_HOME (offline).

Run from the repository root with HERMES_HOME set:  python yield_addons/check_discovery.py
"""
import json
import os
import sys

sys.path.insert(0, os.getcwd())

from hermes_cli.config import load_config
from hermes_cli.plugins import discover_plugins, get_plugin_manager, render_system_prompt_sections
from hermes_cli.tools_config import _get_platform_tools
from hermes_constants import get_hermes_home
from model_tools import get_tool_definitions
from tools.registry import registry

discover_plugins()
plugin = next((p for p in get_plugin_manager().list_plugins() if p["name"] == "yield"), None)
toolsets = sorted(_get_platform_tools(load_config(), "cli"))
model_tools = sorted(d["function"]["name"] for d in get_tool_definitions(enabled_toolsets=toolsets, quiet_mode=True))
report = {
    "hermes_home": str(get_hermes_home()),
    "plugin": plugin,
    "yield_toolset_tools": sorted(registry.get_tool_names_for_toolset("yield")),
    "cli_toolsets_include_yield": "yield" in toolsets,
    "yield_tools_sent_to_model": [name for name in model_tools if registry.get_toolset_for_tool(name) == "yield"],
    "system_prompt_sections": [s.id for s in render_system_prompt_sections({})],
}
print(json.dumps(report, ensure_ascii=False, indent=2))
