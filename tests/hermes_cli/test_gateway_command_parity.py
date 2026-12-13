"""The gateway command parity table is generated from the code and must be regenerated with it."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _generator():
    spec = importlib.util.spec_from_file_location("gen_gateway_command_parity",
                                                  ROOT / "scripts" / "gen_gateway_command_parity.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_acp_column_is_the_table_acp_dispatch_reads(monkeypatch):
    """ACP's routes have one source (``acp_adapter.gateway_commands.ROUTES``): a route it changes
    changes the documented cell, and a command it drops falls back to the owner's ``slash.exec``."""
    from acp_adapter import gateway_commands
    gen = _generator()
    assert gen.acp_cell('undo', 'refused') == gateway_commands.ROUTES['undo'][0]
    monkeypatch.setitem(gateway_commands.ROUTES, 'undo', ('moved route', gateway_commands.ROUTES['undo'][1]))
    assert gen.acp_cell('undo', 'refused') == 'moved route'
    monkeypatch.delitem(gateway_commands.ROUTES, 'undo')
    assert gen.acp_cell('undo', 'refused') == 'slash.exec: refused'
